
import streamlit as st
from auth import login_user
from auth import restore_session




st.set_page_config(
    page_title="TutorHub",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

restore_session()


# Redirect authenticated users
if st.session_state.get("authenticated", False):

    role = st.session_state.get("role")

    if role == "student":
        st.switch_page("pages/student_dashboard.py")

    elif role == "tutor":
        st.switch_page("pages/tutor_dashboard.py")


# Homepage CSS
st.markdown("""
<style>

[data-testid="stSidebar"] {
    display: none;
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}

.welcome-box {
    background-color: #EFF6FF;
    padding: 35px;
    border-radius: 15px;
    text-align: center;
    margin-bottom: 25px;
}

.welcome-box h1 {
    color: #1E3A8A;
    font-size: 42px;
}

.welcome-box p {
    color: #475569;
    font-size: 18px;
}

</style>
""", unsafe_allow_html=True)


# Welcome Section
st.markdown("""
<div class="welcome-box">
    <h1>Welcome to TutorHub 🎓</h1>
    <p>
        Connect with tutors, get academic support,
        and achieve your learning goals.
    </p>
</div>
""", unsafe_allow_html=True)


# Mission Section
st.subheader("Our Mission")

st.write(
    "TutorHub is a campus-based platform designed "
    "to help students connect with tutors. Students can "
    "search for tutors based on their courses, while tutors "
    "can share their knowledge and help others succeed."
)

st.divider()


# Unified Login Section
left, center, right = st.columns([1, 2, 1])

with center:

    with st.container(border=True):

        st.header("Login to TutorHub")

        st.write(
            "Sign in to access your account."
        )

        with st.form("login_form"):

            email = st.text_input(
                "Email",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            login = st.form_submit_button(
                "Login",
                use_container_width=True,
                type="primary"
            )

        if login:

            ok, message = login_user(email, password)

            if ok:

                role = st.session_state["role"]

                if role == "student":
                    st.switch_page(
                        "pages/student_dashboard.py"
                    )

                elif role == "tutor":
                    st.switch_page(
                        "pages/tutor_dashboard.py"
                    )

            else:
                st.error(message)

        st.divider()

        st.write("Don't have an account?")

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "Register as Student",
                use_container_width=True
            ):
                st.session_state["selected_role"] = "Student"
                st.switch_page("pages/student_reg.py")

        with col2:

            if st.button(
                "Register as Tutor",
                use_container_width=True
            ):
                st.session_state["selected_role"] = "Tutor"
                st.switch_page("pages/tutor_reg.py")


st.divider()


# How the Platform Works
st.subheader("How It Works?")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 🔎 Search")
    st.write("Find tutors for your courses.")

with col2:
    st.markdown("### 📅 Connect")
    st.write("Send tutoring requests.")

with col3:
    st.markdown("### 🎓 Learn")
    st.write(
        "Get academic support and improve your skills."
    )

st.divider()

st.caption("TutorHub | Campus Tutoring Network")
