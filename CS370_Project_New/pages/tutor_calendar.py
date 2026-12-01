import streamlit as st
from datetime import datetime
from session_store import accepted_sessions
from streamlit_calendar import calendar
from auth import require_role, logout_user

st.set_page_config(
    page_title="My Calendar - TutorHub",
    page_icon="🎓",
    layout="wide"
)

tutor_id = require_role("tutor")

st.title("My Calendar 📅")
st.write("View your tutoring sessions.")

accepted = accepted_sessions()

events = []

for item in accepted:
    start = datetime.combine(
        item["session_date"],
        item["start_time"]
    )

    end = datetime.combine(
        item["session_date"],
        item["end_time"]
    )

    events.append({
        "title": f'{item["course"]} - {item["student"]}',
        "start": start.isoformat(),
        "end": end.isoformat()
    })

calendar_options = {
    "headerToolbar": {
        "left": "prev,next today",
        "center": "title",
        "right": "dayGridMonth,timeGridWeek",
    },
    "initialView": "dayGridMonth",
    "selectable": False,
    "editable": False,
    "height": 650
}

if not events:
    st.info("You don't have any accepted tutoring sessions yet.")

calendar(
    events=events,
    options=calendar_options,
    key="tutor_calendar"
)

st.divider()

if st.button("Back to Dashboard"):
    st.switch_page("pages/tutor_dashboard.py")

if st.button("Log out"):
    logout_user()
