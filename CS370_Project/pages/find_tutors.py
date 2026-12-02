
import streamlit as st

from pages.style import apply_style

from components import (
    sidebar,
    page_header,
    empty_state
)

from session_store import (
    slots,
    requests,
    submit,
    tutor_ratings,
    tutor_reviews
)

from auth import require_role


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="TutorHub | Find a Tutor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_style()


# =====================================
# AUTHENTICATION
# =====================================

student_id = require_role("student")

student_name = st.session_state["full_name"]


# =====================================
# SIDEBAR AND HEADER
# =====================================

sidebar("student", "find_tutors")

page_header(
    "Find a Tutor",
    "Discover campus tutors, explore their profiles, "
    "and schedule your next learning session.",
    "student"
)


# =====================================
# SESSION STATE
# =====================================

if "selected_tutor" not in st.session_state:

    st.session_state.selected_tutor = None


# =====================================
# LOAD DATABASE RECORDS
# =====================================

available_slots = slots()

student_requests = requests()

ratings_data = tutor_ratings()

ratings_by_tutor = {
    item["tutor_id"]: item
    for item in ratings_data
}


# =====================================
# HELPER FUNCTIONS
# =====================================

def get_active_request(slot_id):

    return next(
        (
            request
            for request in student_requests

            if request["slot_id"] == slot_id

            and request["status"] in (
                "Pending",
                "Accepted"
            )
        ),
        None
    )


def show_rating(tutor_id):

    rating_info = ratings_by_tutor.get(
        tutor_id
    )

    if rating_info:

        st.write(
            f"⭐ **{rating_info['average_rating']}/5** "
            f"({rating_info['review_count']} reviews)"
        )

    else:

        st.caption("New tutor · No reviews yet")


# =====================================
# SELECTED TUTOR
# =====================================

selected = next(
    (
        tutor for tutor in available_slots

        if tutor["id"]
        == st.session_state.selected_tutor
    ),
    None
)


# =====================================
# TUTOR PROFILE VIEW
# =====================================

if selected:

    if st.button(
        "Back to search results",
        icon=":material/arrow_back:"
    ):

        st.session_state.selected_tutor = None

        st.session_state.pop(
            "just_submitted_slot",
            None
        )

        st.rerun()

    left, right = st.columns(
        [1.5, 1],
        gap="large"
    )


    # =================================
    # TUTOR INFORMATION
    # =================================

    with left:

        with st.container(border=True):

            st.caption("TUTOR PROFILE")

            st.header(selected["name"])

            show_rating(selected["tutor_id"])

            st.divider()

            st.write(
                "**Course:**",
                selected["course"]
            )

            st.write(
                "**Subject:**",
                selected["subject"]
            )

            st.subheader("About the tutor")

            st.write(
                selected.get("description")
                or "No description provided."
            )

            if selected.get("qualifications"):

                st.subheader("Qualifications")

                st.write(
                    selected["qualifications"]
                )


        # =================================
        # STUDENT REVIEWS
        # =================================

        st.subheader("Student Reviews")

        reviews = tutor_reviews(
            selected["tutor_id"]
        )

        if reviews:

            for review in reviews:

                with st.container(border=True):

                    st.write(
                        "⭐" * int(review["rating"])
                    )

                    review_date = review[
                        "created_at"
                    ].strftime("%b %d, %Y")

                    st.caption(
                        f"{review['course']} · "
                        f"{review_date}"
                    )

                    if review["comments"]:

                        st.write(
                            review["comments"]
                        )

                    else:

                        st.caption(
                            "No written comment provided."
                        )

        else:

            empty_state(
                "This tutor has not received "
                "any reviews yet."
            )


    # =================================
    # SESSION BOOKING
    # =================================

    with right:

        with st.container(border=True):

            st.caption("SESSION DETAILS")

            st.subheader("Book a session")

            st.divider()

            st.write("**Course**")

            st.write(selected["course"])

            st.write("**Session date**")

            st.write(
                selected["Date"].strftime(
                    "%B %d, %Y"
                )
            )

            st.write("**Session time**")

            session_time = selected[
                "time"
            ].strftime("%I:%M %p")

            if selected.get("end_time"):

                session_time += (
                    " – "
                    + selected["end_time"].strftime(
                        "%I:%M %p"
                    )
                )

            st.write(session_time)

            st.divider()

            st.caption("Requesting as")

            st.write(student_name)

            active = get_active_request(
                selected["id"]
            )

            if active:

                if active["status"] == "Pending":

                    st.warning(
                        "Pending approval",
                        icon="⏳"
                    )

                    st.caption(
                        "Your request has been submitted "
                        "and is waiting for the tutor's response."
                    )

                elif active["status"] == "Accepted":

                    st.success(
                        "Your session is confirmed!"
                    )

            else:

                if st.button(
                    "Request Tutoring Session",
                    type="primary",
                    use_container_width=True,
                    icon=":material/calendar_add_on:"
                ):

                    ok, message = submit(selected)

                    if ok:

                        st.session_state[
                            "just_submitted_slot"
                        ] = selected["id"]

                        st.rerun()

                    else:

                        st.warning(message)


# =====================================
# SEARCH PAGE
# =====================================

else:

    st.subheader("Search tutors")

    with st.container(border=True):

        col1, col2, col3 = st.columns(
            [2, 1, 1]
        )

        with col1:

            search = st.text_input(
                "Course",
                placeholder="Example: CS 370"
            )

        with col2:

            date_op = st.date_input(
                "Session date",
                value=None
            )

        with col3:

            time_op = st.time_input(
                "Session time",
                value=None,
                format="12h"
            )


    # =================================
    # FILTER RESULTS
    # =================================

    search_text = (
        search.lower().replace(" ", "")
    )

    filtered_tutors = [

        tutor for tutor in available_slots

        if (
            not search_text

            or search_text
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
    ]


    # =================================
    # SEARCH RESULTS
    # =================================

    st.subheader("Available Tutors")

    st.caption(
        f"{len(filtered_tutors)} matching "
        "session(s) found"
    )

    if not filtered_tutors:

        empty_state(
            "No matching tutors found. "
            "Try changing your search filters."
        )


    # =================================
    # TUTOR RESULT CARDS
    # =================================

    for tutor in filtered_tutors:

        with st.container(border=True):

            left, right = st.columns(
                [3, 1]
            )

            with left:

                st.subheader(tutor["name"])

                show_rating(tutor["tutor_id"])

                st.write(
                    f"**{tutor['course']}**"
                    f" · {tutor['subject']}"
                )

                date_text = tutor[
                    "Date"
                ].strftime("%b %d, %Y")

                time_text = tutor[
                    "time"
                ].strftime("%I:%M %p")

                if tutor.get("end_time"):

                    time_text += (
                        " – "
                        + tutor["end_time"].strftime(
                            "%I:%M %p"
                        )
                    )

                st.caption(
                    f"📅 {date_text}  |  "
                    f"🕒 {time_text}"
                )

            with right:

                active = get_active_request(
                    tutor["id"]
                )

                if active:

                    if active["status"] == "Pending":

                        st.html("""
                        <span class="status-pending">
                            Pending
                        </span>
                        """)

                    elif active["status"] == "Accepted":

                        st.html("""
                        <span class="status-accepted">
                            Accepted
                        </span>
                        """)

                else:

                    st.html("""
                    <span class="status-accepted">
                        Available
                    </span>
                    """)

                if st.button(
                    "View Profile",
                    key=f"profile_{tutor['id']}",
                    use_container_width=True,
                    type="primary"
                ):

                    st.session_state.selected_tutor = (
                        tutor["id"]
                    )

                    st.rerun()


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
    TutorHub &nbsp;·&nbsp; Find a Tutor
    &nbsp;·&nbsp; Campus Learning Network
</div>
""")
