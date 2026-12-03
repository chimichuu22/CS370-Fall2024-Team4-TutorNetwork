from html import escape
import streamlit as st
from auth import logout_user

# =====================================
# SETTINGS AND SUPPORT
# =====================================


@st.dialog("Settings & Support")
def show_settings():

    st.subheader("How can we help you?")

    st.caption("TutorHub Account & Support Services")

    st.divider()

    st.markdown("""
    - 🔐 Password changes and account assistance
    - ⚠️ Urgent account issues
    - ℹ️ General information and inquiries
    - 💬 Feedback and suggestions
    """)

    st.divider()

    st.html("""
    <div style="
        background: #EEF2FF;
        border: 1px solid #C7D2FE;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin-bottom: 15px;
    ">

        <div style="
            color: #64748B;
            font-size: 12px;
            font-weight: 600;
            letter-spacing: 1px;
        ">
            CONTACT TUTORHUB SUPPORT
        </div>

        <div style="
            color: #172554;
            font-size: 24px;
            font-weight: 700;
            margin-top: 15px;
        ">
            📞 +1 (760) XXX-XXXX
        </div>

        <div style="
            font-size: 16px;
            font-weight: 600;
            margin-top: 15px;
        ">
            ✉️
            <a href="mailto:support@example.com"
               style="color: #4F46E5;">
                www.ramir1808@csusm.edu
            </a>
        </div>

        <div style="
            color: #64748B;
            font-size: 13px;
            margin-top: 15px;
        ">
            We're here to help you.
        </div>

    </div>
    """)

    if st.button(
        "Close", type="primary", use_container_width=True, key="close_settings"
    ):

        st.rerun()


# =====================================
# SHARED SIDEBAR
# =====================================


def sidebar(role, active):

    name = escape(str(st.session_state.get("full_name", "")))

    links = {
        "student": [("Overview", "student_dashboard"), ("Find a Tutor", "find_tutors"),("Calendar","student_calendar")],
        "tutor": [
            ("Overview", "tutor_dashboard"),
            ("Publish Courses", "publish_courses"),
            ("Student Requests", "student_requests"),
            ("Calendar","tutor_calendar")
        ],
    }

    with st.sidebar:

        st.html(f"""
        <div class="th-brand">
            Tutor<span>Hub</span>
        </div>

        <div class="th-eyebrow">
            {role.upper()} WORKSPACE
        </div>

        <div class="th-profile">
            {name}
            <small>{role.title()} account</small>
        </div>
        """)

        st.caption("WORKSPACE")

        for label, page in links[role]:

            if page == active:

                st.html(f"""
                <div class="th-active">
                    {label}
                </div>
                """)

            elif st.button(label, key=f"nav_{page}", use_container_width=True):

                st.switch_page(f"pages/{page}.py")

        st.divider()

        st.caption("ACCOUNT")

        # Settings and Support

        if st.button(
            "Settings & Support",
            key="nav_settings",
            icon=":material/settings:",
            use_container_width=True,
        ):

            show_settings()

        # Logout

        if st.button(
            "Sign out",
            key="nav_logout",
            icon=":material/logout:",
            use_container_width=True,
        ):

            logout_user()


# =====================================
# SHARED PAGE HEADER
# =====================================


def page_header(title, description, role):

    st.caption(f"{role.title()} workspace / {title}")

    st.html(f"""
    <div class="tutorhub-hero">

        <h1>{escape(title)}</h1>

        <p>{escape(description)}</p>

    </div>
    """)


# =====================================
# SHARED SESSION CARD
# =====================================


def session_card(item, person="student"):

    status = str(item["status"])

    cls = (
        status.lower()
        if status in ("Accepted", "Pending", "Declined", "Completed")
        else "neutral"
    )

    date = item["when"].strftime("%b %d, %Y")

    time = item["when"].strftime("%I:%M %p")

    if item.get("when_end"):

        time += " – " + item["when_end"].strftime("%I:%M %p")

    st.html(f"""
    <div class="th-card">

        <div class="th-card-top">

            <div>

                <strong>
                    {escape(str(item["course"]))}
                </strong>

                <small>
                    {person.title()}:
                    {escape(str(item[person]))}
                </small>

            </div>

            <span class="status-{cls}">
                {escape(status)}
            </span>

        </div>

        <div class="th-details">

            {date} &nbsp; · &nbsp; {time}

        </div>

    </div>
    """)


# =====================================
# SHARED EMPTY STATE
# =====================================


def empty_state(message):

    st.html(f"""
    <div class="th-empty">
        {escape(message)}
    </div>
    """)
