
import streamlit as st
from session_store import slots, requests, submit, tutor_ratings, tutor_reviews
from auth import require_role, logout_user

st.set_page_config(
    page_title="TutorHub",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Only students can access this page
student_id = require_role("student")
student_name = st.session_state["full_name"]


st.title("🔎 Find Tutors")

st.write("Search for tutors based on your course.")

if "selected_tutor" not in st.session_state:
    st.session_state.selected_tutor = None


# Search Filters
search = st.text_input(
    "Search for a course",
    placeholder="Example: CS 370"
)

date_op = st.date_input(
    "Pick a date",
    value=None
)

time_op = st.time_input(
    "Pick a time",
    value=None,
    format="12h"
)

st.divider()


# Retrieve database records
available_slots = slots()
student_requests = requests()
ratings_data = tutor_ratings()

ratings_by_tutor = {
    item["tutor_id"]: item
    for item in ratings_data
}


selected = next(
    (
        tutor for tutor in available_slots
        if tutor["id"] == st.session_state.selected_tutor
    ),
    None
)


# ------------------------------------------
# Tutor Profile
# ------------------------------------------

if selected:

    st.subheader("👩‍🏫 Tutor Profile")

    if st.button("← Back to Find Tutors"):

        st.session_state.selected_tutor = None

        st.session_state.pop(
            "just_submitted_slot", None
        )

        st.rerun()

    st.header(selected["name"])

    st.write("**Subject:**", selected["subject"])
    st.write("**Course:**", selected["course"])

    rating_info = ratings_by_tutor.get(selected["tutor_id"])

    if rating_info:
        st.write(
            f"⭐ **Rating:** {rating_info['average_rating']}/5 "
            f"({rating_info['review_count']} reviews)"
        )
    else:
        st.write("⭐ **Rating:** New tutor")

    st.write("**About Me:**", selected["description"])
    st.divider()

    # Student Reviews
    st.subheader("💬 Student Reviews")

    reviews = tutor_reviews(selected["tutor_id"])

    if reviews:

        for review in reviews:

            with st.container(border=True):

                st.write("⭐" * int(review["rating"]))

                st.caption(
                    f"Course: {review['course']} | "
                    f"Date: {review['created_at'].strftime('%m/%d/%Y')}"
                )

                if review["comments"]:
                    st.write(review["comments"])
                else:
                    st.caption("No written comment was provided.")

    else:
        st.info("This tutor doesn't have any reviews yet.")

    st.divider()

    # Available Tutoring Session
    st.subheader("📅 Available Tutoring Session")

    st.write(
        "Date:",
        selected["Date"].strftime("%m/%d/%Y")
    )

    st.write(
        "Time:",
        selected["time"].strftime("%I:%M %p")
    )

    st.write("**Requesting as:**", student_name)

    active = next(
        (
            request for request in student_requests
            if request["slot_id"] == selected["id"]
            and request["status"] in ("Pending", "Accepted")
        ),
        None
    )

    if active:

        if active["status"] == "Pending":

            st.warning(
                "Request Status: PENDING",
                icon="⏳"
            )

            st.write(
                "Your tutoring request has been submitted "
                "and is waiting for the tutor's response."
            )

            st.success(
                "Your tutoring request was successfully submitted!"
            )

        elif active["status"] == "Accepted":

            st.success("Request Status: ACCEPTED")

    else:

        if st.button(
            "📨 Request Tutoring Session",
            type="primary"
        ):

            ok, message = submit(selected)

            if ok:

                st.session_state[
                    "just_submitted_slot"
                ] = selected["id"]

                st.rerun()

            else:
                st.warning(message)

# ------------------------------------------
# Search Results
# ------------------------------------------

else:

    st.subheader("Available Tutors")

    found = False

    for tutor in available_slots:

        if (
            (
                not search
                or search.lower().replace(" ", "")
                in tutor["course"].lower().replace(" ", "")
            )
            and (
                date_op is None
                or date_op == tutor["Date"]
            )
            and (
                time_op is None
                or time_op == tutor["time"]
            )
        ):

            found = True

            with st.container(border=True):

                st.subheader(tutor["name"])

                st.write(
                    "Date available:",
                    tutor["Date"].strftime("%m/%d/%Y")
                )

                st.write(
                    "Time available:",
                    tutor["time"].strftime("%I:%M %p")
                )

                st.write("Course:", tutor["course"])

                st.write("Subject:", tutor["subject"])
                rating_info = ratings_by_tutor.get(tutor["tutor_id"])
                if rating_info:
                    st.write(
                        f"⭐ **Rating:** {rating_info['average_rating']}/5 "
                        f"({rating_info['review_count']} reviews)"
                    )
                else:
                    st.write("⭐ **Rating:** New tutor")

                active = next(
                    (
                        request for request in student_requests
                        if request["slot_id"] == tutor["id"]
                        and request["status"] in (
                            "Pending", "Accepted"
                        )
                    ),
                    None
                )

                if active:

                    st.info(
                        "Status: " + active["status"]
                    )

                if st.button(
                    "View Profile",
                    key="profile_" + str(tutor["id"])
                ):

                    st.session_state.selected_tutor = tutor["id"]

                    st.rerun()

    if not found:

        st.warning(
            "Sorry! No tutor is available for this time or course."
        )


# ------------------------------------------
# Sidebar Navigation
# ------------------------------------------

with st.sidebar:

    st.title("🎓 TutorHub")

    st.write("Your campus tutoring network")

    st.caption(f"Logged in as: {student_name}")

    st.divider()

    st.subheader("Navigation")

    if st.button(
        "🏠 Home",
        use_container_width=True
    ):
        st.switch_page("app.py")

    if st.button(
        "🔎 Find Tutors",
        use_container_width=True
    ):
        st.switch_page("pages/find_tutors.py")

    if st.button(
        "📚 Student Dashboard",
        use_container_width=True
    ):
        st.switch_page("pages/student_dashboard.py")

    st.divider()

    if st.button(
        "🚪 Logout",
        use_container_width=True
    ):
        logout_user()
