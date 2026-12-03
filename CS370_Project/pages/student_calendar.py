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

def wallpaper():
    st.markdown("""
    <style>
    .stApp {
        background-color: #FFFFFF;
    }
    </style>
    """, unsafe_allow_html=True)
    


wallpaper()


student_id = require_role("student")

st.title("My Tutoring Calendar 📅")
st.write("View your accepted tutoring sessions.")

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
        "title": f'{item["course"]} {item["tutor"]}',
        "start": start.isoformat(),
        "end": end.isoformat()
        })

calendar_options = {
    "headerToolbar": {
        "left": "prev,next today",
        "center": "title",
        "right": "dayGridMonth,timeGridWeek"
    },
    "displayEventTime": True,
    "displayEventEnd": True,
    "eventTimeFormat": {
        "hour": "numeric",
        "minute": "2-digit",
        "meridiem": "short"
    },
    #"initialView": "dayGridMonth",
    "selectable": False,
    "editable": False,
    "height": 650
}

if not events:
    st.info("You have no accepted tutoring sessions yet.")

calendar(
    events=events,
    options=calendar_options,
    key="student_calendar"
)

st.divider()

if st.button("Back to Dashboard"):
    st.switch_page("pages/student_dashboard.py")

if st.button("Log out"):
    logout_user()
