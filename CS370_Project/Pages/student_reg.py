import streamlit as st
from auth import register_user

st.markdown("""
    <style>
        [data-testid="stSidebar"] {
            display: none;
        }
    </style>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns([2, 7, 2])

with col2:
    st.title("Student Registration")

    with st.container(border=True):
        st.subheader("Sign Up")

        full_name = st.text_input(
            "Full Name",
            placeholder="Enter your full name"
        )

        email = st.text_input(
            "Email",
            placeholder="Enter your email"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password"
        )

        button1, button2, button3 = st.columns([2, 3, 2])

        with button2:
            if st.button("Register", use_container_width=True):

                success, message = register_user(
                    full_name,
                    email,
                    password,
                    "student"
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)

            if st.button("Have an Account?", use_container_width=True):
                st.switch_page("pages/student_login.py")

button4, button5, button6 = st.columns([2, 3, 2])

with button5:
    if st.button("Home", use_container_width=True):
        st.switch_page("app.py")