
import streamlit as st
from datetime import datetime
from session_store import requests, complete_session, tutor_feedback 
st.set_page_config(
    page_title="TutorHub",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

from auth import require_role,logout_user
tutor_id = require_role("tutor")

full_name = st.session_state["full_name"]

st.title(f"Welcome back, {full_name}! 🎓")

st.write(
    "Here you can view your upcoming sessions "
    "and manage your courses."
)

st.divider()

st.header("My Dashboard")

# ------------------------------------------
# Publish Courses & Availability
# ------------------------------------------

if st.button(
    "📚 Publish Courses & Availability",
    use_container_width=True,
    type="primary"
):
    st.switch_page("pages/publish_courses.py")

st.divider()

# ------------------------------------------
# Upcoming Sessions
# ------------------------------------------

all_requests = requests()
all_feedback = tutor_feedback()

st.subheader("Upcoming Sessions")

upcoming = [
    item for item in all_requests
    if item["status"] == "Accepted"
    and item["when"] >= datetime.now()
]

if not upcoming:
    st.info("No upcoming sessions.")

for item in upcoming:
    with st.container(border=True):

        st.write("Student:", item["student"])
        st.write("Course:", item["course"])

        st.write(
            "Date:",
            item["when"].strftime("%m/%d/%Y")
        )

        st.write(
            "Time:",
            item["when"].strftime("%I:%M %p")
        )

        st.write("Status: Upcoming")

st.divider()

# ------------------------------------------
# Completion session
# ------------------------------------------

st.subheader("Past Sessions")

now = datetime.now()

ready = [
    item for item in all_requests
    if item["status"] in ["Accepted", "Completed"]
    and item["when_end"] <= now
]

if not ready:
    st.info("No past sessions.")

for item in ready:
    with st.container(border=True):
        st.write("Student:", item["student"])
        st.write("Course:", item["course"])
        st.write("Date:", item["when"].strftime("%m/%d/%Y"))
        st.write(
            "Time:",
            item["when"].strftime("%I:%M %p")
            + " - "
            + item["when_end"].strftime("%I:%M %p")
        )

        if item["status"] == "Accepted":

            if st.button(
                "✅ Mark as Completed",
                key=f"complete_{item['id']}"
            ):
                success, message = complete_session(item["id"])

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

        elif item["status"] == "Completed":
            st.success("✅ This session has already been completed.")
            # Display student feedback
            reviews = [
                review for review in all_feedback
                if review["id"] == item["id"]
            ]

            for review in reviews:
                st.divider()
                st.write("⭐ Student Feedback")

                st.write(
                    "Rating:",
                    "⭐" * int(review["rating"])
                )

                if review["comments"]:
                    st.write("Comment:", review["comments"])
                else:
                    st.write("No written comment was provided.")

# ------------------------------------------
# Sidebar Navigation
# ------------------------------------------

with st.sidebar:

    st.title("🎓 TutorHub")
    st.divider()

    if st.button(
        "🏠 Home",
        use_container_width=True
    ):
        st.switch_page("app.py")

    if st.button(
        "📚 Publish Courses",
        use_container_width=True
    ):
        st.switch_page("pages/publish_courses.py")

    if st.button(
        "📩 Student Requests",
        use_container_width=True
    ):
        st.switch_page("pages/student_requests.py")


    if st.button(
        "View Calendar",
        use_container_width=True
    ):
        st.info("Calendar coming soon")

    if st.button(
        "Settings",
        use_container_width=True
    ):
        st.info("Settings coming soon")

    if st.button(
        "Logout",
        use_container_width=True
    ):
        logout_user()
