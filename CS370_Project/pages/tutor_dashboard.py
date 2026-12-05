
import streamlit as st
from datetime import datetime
from database import get_connection, release_connection

from pages.style import apply_style

from components import (
    sidebar,
    page_header,
    session_card,
    empty_state
)

from auth import require_role

from session_store import (
    requests,
    complete_session,
    tutor_feedback,
    slots
)


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="TutorHub | Tutor Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_style()


# =====================================
# AUTHENTICATION
# =====================================

tutor_id = require_role("tutor")

full_name = st.session_state["full_name"]


# =====================================
# SIDEBAR
# =====================================

sidebar("tutor", "tutor_dashboard")


# =====================================
# WELCOME BANNER
# =====================================

page_header(
    f"Welcome back, {full_name}!",
    "Manage your courses, availability, "
    "and student tutoring sessions.",
    "tutor"
)

if st.button(
    "Publish Courses & Availability",
    type="primary",
    icon=":material/add:"
):

    st.switch_page("pages/publish_courses.py")

st.divider()

st.subheader("Tutoring Meeting Details")

meeting_type = st.radio(
    "Choose meeting type:",
    ["Zoom", "In-Person"]
)

if meeting_type == "Zoom":
    meeting_details = st.text_input(
        "Enter Zoom link:",
        placeholder="https://zoom.us/j/..."
    )
else:
    meeting_details = st.text_input(
        "Enter meeting location:",
        placeholder="Library second floor room 100"
    )

# =====================================
# tutor meeting info
# =====================================
if st.button("Save Meeting Information"):

    if meeting_details.strip():

        conn = get_connection()

        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO tutoring_meeting
                    (tutor_id, meeting_type, meeting_details)
                    VALUES (%s, %s, %s)
                """, (
                    tutor_id,
                    meeting_type.lower().replace("-", "_"),
                    meeting_details
                ))

            conn.commit()
            st.success("Meeting information saved!")

        finally:
            release_connection(conn)

    else:
        st.warning("Please enter meeting information.")


# =====================================
# LOAD DATABASE INFORMATION
# =====================================

all_requests = requests()

all_feedback = tutor_feedback()

published_slots = slots()

now = datetime.now()


# =====================================
# FILTER SESSIONS
# =====================================

upcoming = [
    item for item in all_requests
    if item["status"] == "Accepted"
    and item["when_end"] > now
]

pending = [
    item for item in all_requests
    if item["status"] == "Pending"
]

past = [
    item for item in all_requests
    if item["status"] in ["Accepted", "Completed"]
    and item["when_end"] <= now
]

declined = [
    item for item in all_requests
    if item["status"] == "Declined"
]

completed_count = sum(
    1 for item in all_requests
    if item["status"] == "Completed"
)

published_courses = len({
    item["course"]
    for item in published_slots
})

upcoming.sort(
    key=lambda item: item["when"]
)

past.sort(
    key=lambda item: item["when"],
    reverse=True
)


# =====================================
# SUCCESS NOTIFICATION
# =====================================

if "completion_message" in st.session_state:

    st.success(
        st.session_state.pop("completion_message")
    )


# =====================================
# DASHBOARD STATISTICS
# =====================================

st.subheader("Your tutoring overview")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Published courses",
        published_courses
    )

with col2:

    st.metric(
        "Pending requests",
        len(pending)
    )

with col3:

    st.metric(
        "Upcoming / active",
        len(upcoming)
    )

with col4:

    st.metric(
        "Completed sessions",
        completed_count
    )


st.divider()


# =====================================
# SESSION MANAGEMENT
# =====================================

st.header("My Sessions")

st.caption(
    "Manage your tutoring sessions and student requests."
)

tab1, tab2, tab3, tab4 = st.tabs([

    f"Upcoming / active ({len(upcoming)})",

    f"Pending ({len(pending)})",

    f"Past ({len(past)})",

    f"Declined ({len(declined)})"

])


# =====================================
# UPCOMING SESSIONS
# =====================================

with tab1:

    if not upcoming:

        empty_state(
            "No upcoming or active sessions. "
            "Publish your availability to connect with students."
        )

    for item in upcoming:

        session_card(
            item,
            person="student"
        )


# =====================================
# PENDING REQUESTS
# =====================================

with tab2:

    if not pending:

        empty_state(
            "No pending student requests."
        )

    for item in pending:

        session_card(
            item,
            person="student"
        )

    if pending:

        if st.button(
            "Review Student Requests",
            type="primary",
            icon=":material/inbox:"
        ):

            st.switch_page(
                "pages/student_requests.py"
            )


# =====================================
# PAST SESSIONS
# =====================================

with tab3:

    if not past:

        empty_state(
            "Your past tutoring sessions will appear here."
        )

    for item in past:

        with st.container(border=True):

            session_card(
                item,
                person="student"
            )

            # Mark finished sessions as completed

            if item["status"] == "Accepted":

                if st.button(
                    "Mark as Completed",
                    key=f"complete_{item['id']}",
                    type="primary",
                    icon=":material/check_circle:"
                ):

                    success, message = complete_session(
                        item["id"]
                    )

                    if success:

                        st.session_state[
                            "completion_message"
                        ] = message

                        st.rerun()

                    else:

                        st.error(message)

            # Display completed sessions and feedback

            elif item["status"] == "Completed":

                st.success(
                    "This session has been completed."
                )

                reviews = [
                    review for review in all_feedback
                    if review["id"] == item["id"]
                ]

                if reviews:

                    with st.expander(
                        "View Student Feedback"
                    ):

                        for review in reviews:

                            st.write(
                                "**Student rating:**"
                            )

                            st.write(
                                "⭐" * int(review["rating"])
                            )

                            if review["comments"]:

                                st.write(
                                    "**Student comments:**"
                                )

                                st.write(
                                    review["comments"]
                                )

                            else:

                                st.caption(
                                    "No written comment was provided."
                                )

                else:

                    st.caption(
                        "No student feedback received yet."
                    )


# =====================================
# DECLINED REQUESTS
# =====================================

with tab4:

    if not declined:

        empty_state(
            "No declined student requests."
        )

    for item in declined:

        session_card(
            item,
            person="student"
        )


# =====================================
# FOOTER
# =====================================

st.divider()

st.html("""
<div style="
    text-align: center;
    color: #94A3B8;
    font-size: 12px;
    padding: 15px;
">
    TutorHub &nbsp;·&nbsp; Tutor Workspace
    &nbsp;·&nbsp; Campus Learning Network
</div>
""")
