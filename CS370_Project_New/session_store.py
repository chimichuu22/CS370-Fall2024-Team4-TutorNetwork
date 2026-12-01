
import datetime
import streamlit as st
import psycopg2
import psycopg2.extras

from database import get_connection
from auth import require_role



def slots():
    role = st.session_state.get("role")

    if role == "student":
        require_role("student")
        condition = ""
        params = ()

    elif role == "tutor":
        tutor_id = require_role("tutor")
        condition = "AND a.tutor_id = %s"
        params = (tutor_id,)

    else:
        st.error("Access denied.")
        st.stop()

    conn = get_connection()

    try:
        with conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cur:

            cur.execute(f"""
                SELECT
                    a.availability_id AS id,
                    a.tutor_id,
                    a.course_id,
                    a.available_date AS "Date",
                    a.start_time AS time,
                    a.end_time,
                    u.full_name AS name,
                    t.description,
                    t.qualifications,
                    c.course_code AS course,
                    c.course_name AS subject

                FROM availability a

                JOIN tutor t
                    ON a.tutor_id = t.user_id

                JOIN users u
                    ON t.user_id = u.user_id

                JOIN course c
                    ON a.course_id = c.course_id

                WHERE u.role = 'tutor'
                {condition}

                ORDER BY a.available_date, a.start_time
            """, params)

            results = [dict(row) for row in cur.fetchall()]

            for slot in results:
                slot["rating"] = "New tutor"

            return results

    finally:
        conn.close()


# GET USER-SPECIFIC REQUESTS
def requests():
    role = st.session_state.get("role")

    if role == "student":
        user_id = require_role("student")
        condition = "sr.student_id = %s"

    elif role == "tutor":
        user_id = require_role("tutor")
        condition = "a.tutor_id = %s"

    else:
        st.error("Access denied.")
        st.stop()

    conn = get_connection()

    try:
        with conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cur:

            cur.execute(f"""
                SELECT
                    sr.request_id AS id,
                    sr.availability_id AS slot_id,
                    sr.student_id,
                    a.tutor_id,
                    sr.status,
                    sr.requested_at,
                    sr.message,
                    su.full_name AS student,
                    tu.full_name AS tutor,
                    c.course_code AS course,
                    a.available_date AS "Date",
                    a.start_time AS time

                FROM session_request sr

                JOIN student s
                    ON sr.student_id = s.user_id

                JOIN users su
                    ON s.user_id = su.user_id

                JOIN availability a
                    ON sr.availability_id = a.availability_id

                JOIN tutor t
                    ON a.tutor_id = t.user_id

                JOIN users tu
                    ON t.user_id = tu.user_id

                JOIN course c
                    ON a.course_id = c.course_id

                WHERE {condition}

                ORDER BY sr.requested_at DESC
            """, (user_id,))

            results = [dict(row) for row in cur.fetchall()]

            for request in results:
                request["when"] = datetime.datetime.combine(
                    request["Date"],
                    request["time"]
                )

            return results

    finally:
        conn.close()



# PUBLISH COURSES AND AVAILABILITY

def publish(name, course, date, time, description):
    tutor_id = require_role("tutor")

    course = course.strip().upper()

    if not course:
        return False, "Course is required."

    if len(course) > 20:
        return False, "Course code cannot exceed 20 characters."

    start_datetime = datetime.datetime.combine(date, time)

    if start_datetime <= datetime.datetime.now():
        return False, "Choose a future date and time."

    end_datetime = start_datetime + datetime.timedelta(hours=1)

    if end_datetime.date() != date:
        return False, "Session cannot extend past midnight."

    start_time = time
    end_time = end_datetime.time()

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # Verify authenticated tutor
            cur.execute("""
                SELECT user_id
                FROM tutor
                WHERE user_id = %s
            """, (tutor_id,))

            if cur.fetchone() is None:
                return False, "Tutor profile was not found."

            # Check whether the course already exists
            cur.execute("""
                SELECT course_id
                FROM course
                WHERE REPLACE(UPPER(course_code), ' ', '') =
                      REPLACE(UPPER(%s), ' ', '')
            """, (course,))

            course_result = cur.fetchone()

            # Automatically create a new course
            if course_result is None:

                cur.execute("""
                    INSERT INTO course (
                        course_code,
                        course_name,
                        description
                    )
                    VALUES (%s, %s, %s)
                    ON CONFLICT (course_code)
                    DO UPDATE SET
                        course_code = EXCLUDED.course_code
                    RETURNING course_id
                """, (
                    course,
                    course,
                    description
                ))

                course_id = cur.fetchone()[0]

            else:
                course_id = course_result[0]

            # Check for duplicate availability
            cur.execute("""
                SELECT availability_id
                FROM availability
                WHERE tutor_id = %s
                  AND course_id = %s
                  AND available_date = %s
                  AND start_time = %s
            """, (
                tutor_id,
                course_id,
                date,
                start_time
            ))

            if cur.fetchone():
                return False, "This course and time are already published."

            # Associate course with authenticated tutor
            cur.execute("""
                INSERT INTO tutor_course (
                    tutor_id,
                    course_id
                )
                VALUES (%s, %s)
                ON CONFLICT (tutor_id, course_id)
                DO NOTHING
            """, (
                tutor_id,
                course_id
            ))

            # Publish tutor availability
            cur.execute("""
                INSERT INTO availability (
                    tutor_id,
                    course_id,
                    available_date,
                    start_time,
                    end_time
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                tutor_id,
                course_id,
                date,
                start_time,
                end_time
            ))

        conn.commit()

        return True, "Course and availability published successfully!"

    except Exception as error:
        conn.rollback()
        print("Publish error:", error)

        return False, "Unable to publish availability."

    finally:
        conn.close()


# SUBMIT STUDENT REQUEST

def submit(slot, student_name=None):
    student_id = require_role("student")

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # Verify authenticated student
            cur.execute("""
                SELECT user_id
                FROM student
                WHERE user_id = %s
            """, (student_id,))

            if cur.fetchone() is None:
                return False, "Student profile was not found."

            # Verify availability exists
            cur.execute("""
                SELECT available_date, start_time
                FROM availability
                WHERE availability_id = %s
            """, (slot["id"],))

            availability = cur.fetchone()

            if availability is None:
                return False, "This availability no longer exists."

            session_datetime = datetime.datetime.combine(
                availability[0],
                availability[1]
            )

            if session_datetime <= datetime.datetime.now():
                return False, "This availability has expired."

            # Check for duplicate active requests
            cur.execute("""
                SELECT request_id
                FROM session_request
                WHERE availability_id = %s
                  AND student_id = %s
                  AND status IN ('Pending', 'Accepted')
            """, (
                slot["id"],
                student_id
            ))

            if cur.fetchone():
                return False, "This slot already has an active request."

            # Submit request using authenticated student ID
            cur.execute("""
                INSERT INTO session_request (
                    student_id,
                    availability_id,
                    status,
                    requested_at
                )
                VALUES (%s, %s, %s, CURRENT_TIMESTAMP)
            """, (
                student_id,
                slot["id"],
                "Pending"
            ))

        conn.commit()

        return True, "Request submitted with Pending status."

    except Exception as error:
        conn.rollback()
        print("Submit error:", error)

        return False, "Unable to submit request."

    finally:
        conn.close()



# ACCEPT OR DECLINE STUDENT REQUEST

def decide(request_id, status):
    tutor_id = require_role("tutor")

    if status not in ("Accepted", "Declined"):
        return False

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # Tutor can only modify their own requests
            cur.execute("""
                UPDATE session_request AS sr
                SET status = %s

                FROM availability AS a

                WHERE sr.availability_id = a.availability_id
                  AND sr.request_id = %s
                  AND a.tutor_id = %s
                  AND sr.status = 'Pending'
            """, (
                status,
                request_id,
                tutor_id
            ))

            updated = cur.rowcount

        conn.commit()

        return updated > 0

    except Exception as error:
        conn.rollback()
        print("Decision error:", error)

        return False

    finally:
        conn.close()



# to help get accepted session for calendar hehe

def accepted_sessions():
    role = st.session_state.get("role")

    if role == "student":
        user_id = require_role("student")
        condition = "sr.student_id = %s"

    elif role == "tutor":
        user_id = require_role("tutor")
        condition = "a.tutor_id = %s"

    else:
        st.error("Access denied.")
        st.stop()

    conn = get_connection()

    try:
        with conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cur:

            cur.execute(f"""
                SELECT
                    sr.request_id AS id,
                    sr.student_id,
                    a.tutor_id,
                    c.course_code AS course,
                    c.course_name AS subject,
                    su.full_name AS student,
                    tu.full_name AS tutor,
                    a.available_date AS session_date,
                    a.start_time,
                    a.end_time,
                    sr.status

                FROM session_request sr

                JOIN availability a
                    ON sr.availability_id = a.availability_id

                JOIN users su
                    ON sr.student_id = su.user_id

                JOIN users tu
                    ON a.tutor_id = tu.user_id

                JOIN course c
                    ON a.course_id = c.course_id

                WHERE sr.status = 'Accepted'
                AND {condition}

                ORDER BY a.available_date, a.start_time
            """, (user_id,))

            return [dict(row) for row in cur.fetchall()]

    finally:
        conn.close()
