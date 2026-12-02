
import streamlit as st

from pages.style import apply_style
from auth import register_user


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="TutorHub | Tutor Registration",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

apply_style()


# =====================================
# REGISTRATION PAGE CSS
# =====================================

st.html("""
<style>

[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"] {
    display: none;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
}

.registration-brand {
    color: #172554;
    font-size: 28px;
    font-weight: 800;
    margin-bottom: 20px;
}

.registration-panel {
    background: linear-gradient(
        145deg, #172554, #312E81
    );
    border-radius: 18px;
    padding: 40px;
    min-height: 520px;
}

.registration-panel h1 {
    color: white !important;
    font-size: 38px;
    line-height: 1.2;
    margin-bottom: 20px;
}

.registration-panel p {
    color: #C7D2FE;
    font-size: 16px;
    line-height: 1.7;
}

.registration-eyebrow {
    color: #A5B4FC;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 24px;
}

.registration-feature {
    color: #E0E7FF;
    font-size: 15px;
    margin-top: 25px;
}

.registration-feature strong {
    color: white;
}

[data-testid="stForm"] {
    border: none;
    padding: 0;
    background: transparent;
}

@media (max-width: 768px) {

    .registration-panel {
        min-height: auto;
        padding: 25px;
    }

    .registration-panel h1 {
        font-size: 30px;
    }
}

</style>
""")


# =====================================
# BRAND HEADER
# =====================================

st.html("""
<div class="registration-brand">
    Tutor<span style="color:#4F46E5;">Hub</span>
</div>
""")

if st.button(
    "Back to Home",
    icon=":material/arrow_back:"
):

    st.switch_page("app.py")

st.divider()


# =====================================
# MAIN LAYOUT
# =====================================

left, right = st.columns(
    [1, 1],
    gap="large"
)


# =====================================
# LEFT WELCOME PANEL
# =====================================

with left:

    st.html("""
    <div class="registration-panel">

        <div class="registration-eyebrow">
            TUTOR MEMBERSHIP
        </div>

        <h1>
            Share your knowledge.
            Make a difference.
        </h1>

        <p>
            Join TutorHub as a tutor and help fellow
            students achieve their academic goals.
        </p>

        <div style="
            border-top: 1px solid rgba(255,255,255,0.15);
            margin-top: 25px;
        "></div>

        <div class="registration-feature">
            <strong>01 — Share your expertise</strong>
            <p>
                Publish the courses you are confident
                in teaching.
            </p>
        </div>

        <div class="registration-feature">
            <strong>02 — Manage your own schedule</strong>
            <p>
                Set your availability and review
                student requests.
            </p>
        </div>

        <div class="registration-feature">
            <strong>03 — Make a positive impact</strong>
            <p>
                Help students succeed while developing
                your teaching and communication skills.
            </p>
        </div>

    </div>
    """)


# =====================================
# RIGHT REGISTRATION FORM
# =====================================

with right:

    with st.container(border=True):

        st.header("Create your account")

        st.caption(
            "Register as a tutor to get started."
        )

        st.divider()

        with st.form("tutor_registration_form"):

            full_name = st.text_input(
                "Full name",
                placeholder="Enter your full name"
            )

            email = st.text_input(
                "Email address",
                placeholder="you@example.edu"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Create a password"
            )

            st.caption(
                "Use at least 8 characters."
            )

            confirm_password = st.text_input(
                "Confirm password",
                type="password",
                placeholder="Re-enter your password"
            )

            submitted = st.form_submit_button(
                "Create Tutor Account",
                type="primary",
                use_container_width=True
            )


        # =================================
        # REGISTRATION VALIDATION
        # =================================

        if submitted:

            if not full_name.strip() or not email.strip():

                st.warning(
                    "Please complete all required fields."
                )

            elif len(password) < 8:

                st.warning(
                    "Password must contain at least 8 characters."
                )

            elif password != confirm_password:

                st.warning(
                    "Passwords do not match."
                )

            else:

                with st.spinner(
                    "Creating your tutor account..."
                ):

                    success, message = register_user(
                        full_name,
                        email,
                        password,
                        "tutor"
                    )

                if success:

                    st.success(message)

                else:

                    st.error(message)


        # =================================
        # EXISTING ACCOUNT
        # =================================

        st.divider()

        st.caption("Already have an account?")

        if st.button(
            "Sign in",
            use_container_width=True
        ):

            st.switch_page("app.py")

        st.caption(
            "Want to register as a student instead?"
        )

        if st.button(
            "Join as a Student",
            use_container_width=True
        ):

            st.session_state["selected_role"] = "Student"

            st.switch_page("pages/student_reg.py")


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
    TutorHub &nbsp;·&nbsp; Tutor Registration
    &nbsp;·&nbsp; Campus Learning Network
</div>
""")
