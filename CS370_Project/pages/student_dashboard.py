
import streamlit as st
from datetime import datetime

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
    completed_sessions,
    submit_feedback,
    get_tutor_meeting
)


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="TutorHub | Student Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_style()


# =====================================
# AUTHENTICATION
# =====================================

student_id = require_role("student")

full_name = st.session_state["full_name"]


# =====================================
# SIDEBAR
# =====================================

sidebar("student", "student_dashboard")


# =====================================
# LOAD SESSION DATA
# =====================================

all_requests = requests()
completed = completed_sessions()

now = datetime.now()

pending = [
    item for item in all_requests
    if item["status"] == "Pending"
]

upcoming = [
    item for item in all_requests
    if item["status"] == "Accepted"
    and item["when"] >= now
]

past = [
    item for item in all_requests
    if item["status"] == "Completed"
    or (
        item["status"] == "Accepted"
        and item["when"] < now
    )
]

declined = [
    item for item in all_requests
    if item["status"] == "Declined"
]

completed_count = sum(
    1 for item in all_requests
    if item["status"] == "Completed"
)

feedback_lookup = {
    session["id"]: session
    for session in completed
}

upcoming.sort(
    key=lambda item: item["when"]
)

past.sort(
    key=lambda item: item["when"],
    reverse=True
)


# =====================================
# FEEDBACK FUNCTION
# =====================================

def show_feedback(item):

    if item["status"] != "Completed":
        return

    feedback_item = feedback_lookup.get(
        item["id"]
    )

    if feedback_item is None:
        return

    if feedback_item["feedback_id"] is None:

        with st.expander("Leave session feedback"):

            with st.form(
                key=f"feedback_form_{item['id']}"
            ):

                st.write(
                    "How was your tutoring experience?"
                )

                selected_rating = st.feedback(
                    "stars",
                    key=f"rating_{item['id']}"
                )

                comments = st.text_area(
                    "Comments (optional)",
                    placeholder="Share your experience..."
                )

                submitted = st.form_submit_button(
                    "Submit feedback",
                    type="primary",
                    use_container_width=True
                )

                if submitted:

                    if selected_rating is None:

                        st.warning(
                            "Please select a star rating."
                        )

                    else:

                        rating = selected_rating + 1

                        success, message = submit_feedback(
                            item["id"],
                            rating,
                            comments
                        )

                        if success:

                            st.session_state[
                                "feedback_success"
                            ] = message

                            st.rerun()

                        else:

                            st.error(message)

    else:

        with st.expander("View your feedback"):

            st.success(
                "You have already reviewed this session."
            )

            st.write(
                "Your rating:",
                "⭐" * int(feedback_item["rating"])
            )

            if feedback_item["comments"]:

                st.write(
                    "Your comments:",
                    feedback_item["comments"]
                )


# =====================================
# WELCOME BANNER
# =====================================

page_header(
    f"Welcome back, {full_name}!",
    "Manage your tutoring sessions, connect with tutors, "
    "and achieve your academic goals.",
    "student"
)

if st.button(
    "Find a Tutor",
    type="primary",
    icon=":material/search:",
    key="dashboard_find_tutor"
):

    st.switch_page("pages/find_tutors.py")


if "feedback_success" in st.session_state:

    st.success(
        st.session_state.pop("feedback_success")
    )


# =====================================
# DASHBOARD STATISTICS
# =====================================

st.subheader("Your learning overview")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Upcoming sessions",
        len(upcoming)
    )

with col2:

    st.metric(
        "Pending requests",
        len(pending)
    )

with col3:

    st.metric(
        "Completed sessions",
        completed_count
    )

with col4:

    st.metric(
        "Total requests",
        len(all_requests)
    )


st.divider()


# =====================================
# SESSION MANAGEMENT
# =====================================

st.header("My Sessions")

st.caption(
    "View and manage your tutoring requests."
)

tab1, tab2, tab3, tab4 = st.tabs([

    f"Upcoming ({len(upcoming)})",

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
            "No upcoming sessions. "
            "Find a tutor and schedule your next session."
        )

    for item in upcoming:

        session_card(item, person="tutor")

        meeting = get_tutor_meeting(item["tutor_id"])

        if meeting:

            st.subheader("Meeting Information")

            if meeting["meeting_type"] == "zoom":

                st.write("Meeting Type: Zoom")

                st.link_button(
                    "Join Zoom Meeting",
                    meeting["meeting_details"]
                )

            else:

                st.write("Meeting Type: In-Person")

                st.write(
                    "Location:",
                    meeting["meeting_details"]
                )

        else:

            st.info(
                "The tutor has not provided meeting information yet."
            )

        st.divider()

with tab1:

    if not upcoming:

        empty_state(
            "No upcoming sessions. "
            "Find a tutor and schedule your next session."
        )

    for item in upcoming:

        session_card(item, person="tutor")

        meeting = get_tutor_meeting(item["tutor_id"])

        if meeting:

            st.subheader("Meeting Information")

            if meeting["meeting_type"] == "zoom":

                st.write("Meeting Type: Zoom")

                st.link_button(
                    "Join Zoom Meeting",
                    meeting["meeting_details"]
                )

            else:

                st.write("Meeting Type: In-Person")

                st.write(
                    "Location:",
                    meeting["meeting_details"]
                )

        else:

            st.info(
                "The tutor has not provided meeting information yet."
            )

        st.divider()


# =====================================
# PENDING REQUESTS
# =====================================

with tab2:

    if not pending:

        empty_state(
            "No pending tutoring requests."
        )

    for item in pending:

        session_card(item, person="tutor")


# =====================================
# PAST SESSIONS
# =====================================

with tab3:

    if not past:

        empty_state(
            "Your past tutoring sessions will appear here."
        )

    for item in past:

        session_card(item, person="tutor")

        show_feedback(item)


# =====================================
# DECLINED REQUESTS
# =====================================

with tab4:

    if not declined:

        empty_state(
            "No declined tutoring requests."
        )

    for item in declined:

        session_card(item, person="tutor")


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
    TutorHub &nbsp;·&nbsp; Student Workspace
    &nbsp;·&nbsp; Campus Learning Network
</div>
""")
