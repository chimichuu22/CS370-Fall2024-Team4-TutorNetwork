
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
    cancel_session,
    tutor_feedback,
    slots
)


st.set_page_config(
    page_title="TutorHub | Tutor Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_style()


#used for authetnication 
tutor_id = require_role("tutor")

full_name = st.session_state["full_name"]


sidebar("tutor", "tutor_dashboard")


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


#loading the database
all_requests = requests()

all_feedback = tutor_feedback()

published_slots = slots()

now = datetime.now()


@st.dialog("Confirm Cancellation")
def confirm_cancel(item):

    st.write("Are you sure you want to cancel this session?")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Keep Session", use_container_width=True):
            st.rerun()

    with col2:
        if st.button("Yes, Cancel", type="primary", use_container_width=True):

            success, message = cancel_session(item["id"])

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)


def show_cancel_button(item, label):

    if st.button(label, key=f"cancel_{item['id']}", type="secondary"):
        confirm_cancel(item)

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



if "completion_message" in st.session_state:

    st.success(
        st.session_state.pop("completion_message")
    )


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


with tab1:

    if not upcoming:

        empty_state(
            "No upcoming or active sessions. "
            "Publish your availability to connect with students."
        )

    for item in upcoming:

        session_card(item, person="student")

        st.subheader("Meeting Information")

        meeting_type = item.get("meeting_type")
        meeting_details = item.get("meeting_details")

        if meeting_type and meeting_details:

            if meeting_type == "zoom":

                st.write("Meeting Type: Zoom")

                st.link_button(
                    "Join Zoom Meeting",
                    meeting_details
                )

            else:

                st.write("Meeting Type: In-Person")

                st.write(
                    "Location:",
                    meeting_details
                )

        else:

            st.info(
                "The tutor has not provided meeting information yet."
            )
        
        show_cancel_button(item, "Cancel session")

        st.divider()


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
        show_cancel_button(item, "Cancel session")

    if pending:

        if st.button(
            "Review Student Requests",
            type="primary",
            icon=":material/inbox:"
        ):

            st.switch_page(
                "pages/student_requests.py"
            )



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
