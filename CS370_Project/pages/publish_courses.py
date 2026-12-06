
import datetime
import streamlit as st

from pages.style import apply_style

from components import (
    sidebar,
    page_header,
    empty_state
)

from session_store import publish, slots, cancel_availability
from auth import require_role



st.set_page_config(
    page_title="TutorHub | Publish Courses",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_style()



tutor_id = require_role("tutor")

tutor_name = st.session_state["full_name"]



sidebar("tutor", "publish_courses")

page_header(
    "Publish Courses & Availability",
    "Share your expertise, manage your schedule, "
    "and connect with students.",
    "tutor"
)

flash = st.session_state.pop("flash", None)

if flash:
    ok, msg = flash
    (st.success if ok else st.warning)(msg)



left, right = st.columns(
    [1, 1.2],
    gap="large"
)



with left:

    st.subheader("Create Availability")

    st.caption(
        "Enter your course and available tutoring time."
    )

    with st.form("publish_course_form"):

        st.caption("PUBLISHING AS")

        st.write(f"**{tutor_name}**")

        st.divider()

        course = st.text_input(
            "Course code",
            placeholder="Example: CS 370"
        )

        available_date = st.date_input(
            "Available date",
            value=datetime.date.today(),
            min_value=datetime.date.today()
        )

        available_time = st.time_input(
            "Available time",
            value=datetime.time(15, 0),
            format="12h"
        )

        meeting_label = st.radio(
            "Meeting type",
            ["Zoom", "In person"],
            horizontal=True
        )

        meeting_type = (
            "zoom" if meeting_label == "Zoom" else "in_person"
        )

        description = st.text_area(
            "About Me (Optional)",
            placeholder=(
                "Describe your tutoring experience "
                "and expertise."
            ),
            height=120
        )

        st.caption(
            "Review your course and schedule "
            "before publishing."
        )

        submitted = st.form_submit_button(
            "Publish Course & Availability",
            type="primary",
            use_container_width=True
        )


 
#submits to database
    if submitted:

        if not course.strip():

            st.warning(
                "Please enter a course code."
            )

        else:

            with st.spinner(
                "Publishing your availability..."
            ):

                success, message = publish(
                    tutor_name,
                    course,
                    available_date,
                    available_time,
                    description,
                    meeting_type
                )

            if success:

                st.success(message)

            else:

                st.warning(message)


published = slots()

published = sorted(
    published,
    key=lambda item: (
        item["Date"],
        item["time"]
    )
)

now = datetime.datetime.now()

upcoming_slots = [

    slot for slot in published

    if datetime.datetime.combine(
        slot["Date"],
        slot["time"]
    ) >= now
]

past_slots = [

    slot for slot in published

    if datetime.datetime.combine(
        slot["Date"],
        slot["time"]
    ) < now
]


def show_course(slot, upcoming=True):

    with st.container(border=True):

        col1, col2 = st.columns(
            [2, 1]
        )

        with col1:

            st.subheader(slot["course"])

            st.caption(
                slot.get("subject")
                or "Tutoring session"
            )

        with col2:

            if upcoming:

                st.html("""
                <span class="status-accepted">
                    Scheduled
                </span>
                """)

            else:

                st.html("""
                <span class="status-neutral">
                    Past
                </span>
                """)

        st.divider()

        date_text = slot["Date"].strftime(
            "%B %d, %Y"
        )

        time_text = slot["time"].strftime(
            "%I:%M %p"
        )

        if slot.get("end_time"):

            time_text += (
                " – "
                + slot["end_time"].strftime(
                    "%I:%M %p"
                )
            )

        st.caption("SESSION DATE")

        st.write(f"**{date_text}**")

        st.caption("SESSION TIME")

        st.write(f"**{time_text}**")

        st.caption("MEETING TYPE")

        st.write(
            "**Zoom**" if slot.get("meeting_type") == "zoom"
            else "**In person**"
        )


        if upcoming:

            if st.button(
                "Cancel availability",
                key=f"cancel_{slot['id']}",
                use_container_width=True
            ):

                success, message = cancel_availability(slot["id"])

                st.session_state["flash"] = (success, message)

                st.rerun()




with right:

    st.subheader("My Published Courses")

    st.caption(
        "View your published tutoring schedule."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Published courses",
            len({
                slot["course"]
                for slot in published
            })
        )

    with col2:

        st.metric(
            "Upcoming time slots",
            len(upcoming_slots)
        )


    tab1, tab2 = st.tabs([

        f"Upcoming ({len(upcoming_slots)})",

        f"Past ({len(past_slots)})"

    ])

    with tab1:

        if not upcoming_slots:

            empty_state(
                "No upcoming availability. "
                "Publish a course to get started."
            )

        for slot in upcoming_slots:

            show_course(
                slot,
                upcoming=True
            )


    with tab2:

        if not past_slots:

            empty_state(
                "No past availability."
            )

        for slot in past_slots:

            show_course(
                slot,
                upcoming=False
            )


st.divider()

st.html("""
<div style="
    text-align: center;
    color: #94A3B8;
    font-size: 12px;
    padding: 15px;
">
    TutorHub &nbsp;·&nbsp; Course Management
    &nbsp;·&nbsp; Campus Learning Network
</div>
""")
