
import datetime
import streamlit as st
import psycopg2
import psycopg2.extras

from auth import require_role
from database import get_connection, release_connection


#this will get the available tutor slots. 

@st.cache_data(ttl=30)
def _cached_slots(role, tutor_id=None):
    conn = get_connection()

    try:
        with conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cur:

            condition = ""

            if role == "tutor":
                condition = "AND a.tutor_id = %s"
                params = (tutor_id,)
            else:
                params = ()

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
                AND (
                    a.available_date > CURRENT_DATE
                    OR (
                        a.available_date = CURRENT_DATE
                        AND a.start_time > CURRENT_TIME
                    )
                )
                {condition}

                ORDER BY a.available_date, a.start_time
            """, params)

            results = [dict(row) for row in cur.fetchall()]

            for slot in results:
                slot["rating"] = "New tutor"

            return results

    finally:
        release_connection(conn)


def slots():
    role = st.session_state.get("role")

    if role == "student":
        require_role("student")
        return _cached_slots("student")

    elif role == "tutor":
        tutor_id = require_role("tutor")
        return _cached_slots("tutor", tutor_id)

    else:
        st.error("Access denied.")
        st.stop()


# --------------------------------------------------
# GET USER-SPECIFIC REQUESTS
# --------------------------------------------------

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
                    a.start_time AS time,
                    a.end_time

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
                request["when_end"] = datetime.datetime.combine(
                    request["Date"],
                    request["end_time"]
                )

            return results

    finally:
        release_connection(conn)


# --------------------------------------------------
# PUBLISH COURSES AND AVAILABILITY
# --------------------------------------------------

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

        _cached_slots.clear()

        return True, "Course and availability published successfully!"

    except Exception as error:
        conn.rollback()
        print("Publish error:", error)

        return False, "Unable to publish availability."

    finally:
        release_connection(conn)


# --------------------------------------------------
# SUBMIT STUDENT REQUEST
# --------------------------------------------------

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
        release_connection(conn)


# --------------------------------------------------
# ACCEPT OR DECLINE STUDENT REQUEST
# --------------------------------------------------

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
        release_connection(conn)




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
        release_connection(conn)


# --------------------------------------------------
# MARK TUTORING SESSION AS COMPLETED
# --------------------------------------------------



def complete_session(request_id):
    tutor_id = require_role("tutor")

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # Verify that this request belongs to the tutor
            cur.execute("""
                SELECT
                    sr.status,
                    a.available_date,
                    a.end_time

                FROM session_request sr

                JOIN availability a
                    ON sr.availability_id = a.availability_id

                WHERE sr.request_id = %s
                  AND a.tutor_id = %s

                FOR UPDATE OF sr
            """, (
                request_id,
                tutor_id
            ))

            session = cur.fetchone()

            if session is None:
                return False, "Session not found."

            status, session_date, end_time = session

            if status != "Accepted":
                return False, "Only accepted sessions can be completed."

            session_end = datetime.datetime.combine(
                session_date,
                end_time
            )

            if session_end > datetime.datetime.now():
                return False, "You cannot complete a session before it ends."

            cur.execute("""
                UPDATE session_request
                SET status = 'Completed'
                WHERE request_id = %s
            """, (request_id,))

        conn.commit()

        return True, "Session marked as completed!"

    except Exception as error:
        conn.rollback()
        print("Complete session error:", error)

        return False, "Unable to complete session."

    finally:
        release_connection(conn)
        

# ------------------------------------------
# Completed sessions
# ------------------------------------------

def completed_sessions():
    student_id = require_role("student")

    conn = get_connection()
    try:
        with conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cur:
            cur.execute("""
                SELECT
                    sr.request_id AS id,
                    sr.status,
                    a.available_date AS "Date",
                    a.start_time AS time,
                    a.end_time,
                    tu.full_name AS tutor,
                    c.course_code AS course,
                    f.feedback_id,
                    f.rating,
                    f.comments
                FROM session_request sr
                JOIN availability a
                    ON sr.availability_id = a.availability_id
                JOIN tutor t
                    ON a.tutor_id = t.user_id
                JOIN users tu
                    ON t.user_id = tu.user_id
                JOIN course c
                    ON a.course_id = c.course_id
                LEFT JOIN feedback f
                    ON sr.request_id = f.request_id
                WHERE sr.student_id = %s
                  AND sr.status = 'Completed'
                ORDER BY a.available_date DESC, a.start_time DESC
            """, (student_id,))

            results = [dict(row) for row in cur.fetchall()]

            for session in results:
                session["when"] = datetime.datetime.combine(
                    session["Date"], session["time"]
                )

            return results
    finally:
        release_connection(conn)

# ------------------------------------------
# Submit feedback after completed session
# ------------------------------------------

def submit_feedback(request_id, rating, comments):
    student_id = require_role("student")

    if rating < 1 or rating > 5:
        return False, "Rating must be between 1 and 5."

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT sr.status
                FROM session_request sr
                WHERE sr.request_id = %s
                  AND sr.student_id = %s
                FOR UPDATE
            """, (request_id, student_id))

            session = cur.fetchone()

            if session is None:
                return False, "Session not found."

            if session[0] != "Completed":
                return False, "You can only review completed sessions."

            cur.execute("""
                SELECT feedback_id
                FROM feedback
                WHERE request_id = %s
            """, (request_id,))

            if cur.fetchone():
                return False, "You have already reviewed this session."

            cur.execute("""
                INSERT INTO feedback (
                    request_id,
                    rating,
                    comments
                )
                VALUES (%s, %s, %s)
            """, (request_id, rating, comments.strip()))

        conn.commit()
        return True, "Your feedback was submitted successfully!"

    except Exception as error:
        conn.rollback()
        print("Feedback submission error:", error)
        return False, "Unable to submit feedback."

    finally:
        release_connection(conn)

# ------------------------------------------
# Retrieve feedback for tutor
# ------------------------------------------

def tutor_feedback():
    tutor_id = require_role("tutor")

    conn = get_connection()
    try:
        with conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cur:

            cur.execute("""
                SELECT
                    sr.request_id AS id,
                    su.full_name AS student,
                    c.course_code AS course,
                    f.rating,
                    f.comments,
                    f.created_at
                FROM session_request sr
                JOIN availability a
                    ON sr.availability_id = a.availability_id
                JOIN tutor t
                    ON a.tutor_id = t.user_id
                JOIN users su
                    ON sr.student_id = su.user_id
                JOIN course c
                    ON a.course_id = c.course_id
                JOIN feedback f
                    ON sr.request_id = f.request_id
                WHERE t.user_id = %s
                  AND sr.status = 'Completed'
                ORDER BY f.created_at DESC
            """, (tutor_id,))

            return [dict(row) for row in cur.fetchall()]

    finally:
        release_connection(conn)

# ------------------------------------------
# Calculate tutor ratings
# ------------------------------------------

def tutor_ratings():
    require_role("student")

    conn = get_connection()

    try:
        with conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cur:

            cur.execute("""
                SELECT
                    a.tutor_id,
                    ROUND(AVG(f.rating), 1) AS average_rating,
                    COUNT(f.feedback_id) AS review_count

                FROM feedback f

                JOIN session_request sr
                    ON f.request_id = sr.request_id

                JOIN availability a
                    ON sr.availability_id = a.availability_id

                WHERE sr.status = 'Completed'

                GROUP BY a.tutor_id
            """)

            return [dict(row) for row in cur.fetchall()]

    finally:
        release_connection(conn)

def tutor_reviews(tutor_id):
    require_role("student")

    conn = get_connection()

    try:
        with conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cur:

            cur.execute("""
                SELECT
                    c.course_code AS course,
                    f.rating,
                    f.comments,
                    f.created_at

                FROM feedback f

                JOIN session_request sr
                    ON f.request_id = sr.request_id

                JOIN availability a
                    ON sr.availability_id = a.availability_id

                JOIN course c
                    ON a.course_id = c.course_id

                WHERE a.tutor_id = %s
                  AND sr.status = 'Completed'

                ORDER BY f.created_at DESC
            """, (tutor_id,))

            return [dict(row) for row in cur.fetchall()]

    finally:
        release_connection(conn)

# ------------------------------------------
# Retrieve tutor meeting information
# ------------------------------------------

def get_tutor_meeting(tutor_id):
    require_role("student")

    conn = get_connection()

    try:
        with conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cur:

            cur.execute("""
                SELECT
                    meeting_type,
                    meeting_details
                FROM tutoring_meeting
                WHERE tutor_id = %s
                ORDER BY meeting_id DESC
                LIMIT 1
            """, (tutor_id,))

            result = cur.fetchone()

            return dict(result) if result else None

    finally:
        release_connection(conn)