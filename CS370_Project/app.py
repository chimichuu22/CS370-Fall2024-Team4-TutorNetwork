import streamlit as st
from pages.style import apply_style
from auth import login_user

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="TutorHub | Campus Learning Network",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_style()


# =====================================
# AUTHENTICATED USER REDIRECT
# =====================================

if st.session_state.get("authenticated", False):

    role = st.session_state.get("role")

    if role == "student":
        st.switch_page("pages/student_dashboard.py")

    elif role == "tutor":
        st.switch_page("pages/tutor_dashboard.py")


# =====================================
# HOMEPAGE CSS
# =====================================

st.html("""
<style>

[data-testid="stSidebar"] {
    display: none;
}

[data-testid="stSidebarCollapsedControl"] {
    display: none;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Brand header */

.brand-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 0 24px 0;
    border-bottom: 1px solid #E2E8F0;
    margin-bottom: 32px;
}

.brand-name {
    color: #172554;
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -1px;
}

.brand-tagline {
    color: #64748B;
    font-size: 14px;
    font-weight: 500;
}

/* Left landing panel */

.landing-panel {
    background: linear-gradient(
        145deg, #172554 0%, #312E81 100%
    );
    border-radius: 20px;
    padding: 42px;
    min-height: 550px;
    box-shadow: 0 8px 24px rgba(23,37,84,0.10);
}

.landing-eyebrow {
    color: #A5B4FC;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 22px;
}

.landing-panel h1 {
    color: #FFFFFF !important;
    font-size: 46px;
    line-height: 1.15;
    font-weight: 800;
    letter-spacing: -1.5px;
    margin-bottom: 20px;
}

.landing-description {
    color: #C7D2FE;
    font-size: 17px;
    line-height: 1.7;
    margin-bottom: 30px;
}

.landing-divider {
    border-top: 1px solid rgba(255,255,255,0.15);
    margin-bottom: 24px;
}

.feature-item {
    display: flex;
    align-items: flex-start;
    gap: 15px;
    margin-top: 24px;
}

.feature-number {
    background: rgba(129,140,248,0.20);
    color: #C7D2FE;
    border-radius: 10px;
    min-width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    font-weight: 700;
}

.feature-title {
    color: #FFFFFF;
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 4px;
}

.feature-description {
    color: #C7D2FE;
    font-size: 14px;
    line-height: 1.5;
}

/* Right login panel */

.login-heading {
    color: #172554;
    font-size: 30px;
    font-weight: 750;
    letter-spacing: -0.8px;
    margin-bottom: 8px;
}

.login-description {
    color: #64748B;
    font-size: 15px;
    margin-bottom: 20px;
}

[data-testid="stForm"] {
    border: none;
    padding: 0;
    background: transparent;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-radius: 16px;
    border: 1px solid #E2E8F0;
}

.registration-label {
    text-align: center;
    color: #64748B;
    font-size: 14px;
    margin-bottom: 12px;
}

/* Footer */

.footer-text {
    text-align: center;
    color: #64748B;
    font-size: 13px;
    padding: 20px 0;
}

/* Responsive design */

@media (max-width: 768px) {

    .landing-panel {
        padding: 25px;
        min-height: auto;
    }

    .landing-panel h1 {
        font-size: 34px;
    }

    .brand-tagline {
        display: none;
    }
}

</style>
""")


# =====================================
# BRAND HEADER
# =====================================

st.html("""
<div class="brand-bar">

    <div class="brand-name">
        Tutor<span style="color:#4F46E5;">Hub</span>
    </div>

    <div class="brand-tagline">
        Campus Learning Network
    </div>

</div>
""")


# =====================================
# MAIN LANDING PAGE
# =====================================

left, right = st.columns([1.15, 1], gap="large")


# =====================================
# LEFT PANEL
# =====================================

with left:

    st.html("""
    <div class="landing-panel">

        <div class="landing-eyebrow">
            YOUR ACADEMIC SUCCESS PARTNER
        </div>

        <h1>
            Learn together.<br>
            Achieve more.
        </h1>

        <div class="landing-description">
            Connect with campus tutors, strengthen your
            understanding, and build confidence in your courses.
        </div>

        <div class="landing-divider"></div>

        <div class="feature-item">

            <div class="feature-number">01</div>

            <div>
                <div class="feature-title">
                    Find the right tutor
                </div>

                <div class="feature-description">
                    Discover tutors based on your academic courses.
                </div>
            </div>

        </div>

        <div class="feature-item">

            <div class="feature-number">02</div>

            <div>
                <div class="feature-title">
                    Flexible scheduling
                </div>

                <div class="feature-description">
                    Find available sessions that fit your schedule.
                </div>
            </div>

        </div>

        <div class="feature-item">

            <div class="feature-number">03</div>

            <div>
                <div class="feature-title">
                    Peer-to-peer learning
                </div>

                <div class="feature-description">
                    Learn, collaborate, and grow with your campus community.
                </div>
            </div>

        </div>

    </div>
    """)


# =====================================
# RIGHT PANEL - LOGIN
# =====================================

with right:

    with st.container(border=True):

        st.html("""
        <div class="login-heading">
            Welcome back
        </div>

        <div class="login-description">
            Sign in to access your TutorHub account.
        </div>
        """)

        with st.form("login_form"):

            email = st.text_input("Email address", placeholder="you@example.edu")

            password = st.text_input(
                "Password", type="password", placeholder="Enter your password"
            )

            login = st.form_submit_button(
                "Sign in", use_container_width=True, type="primary"
            )

        if login:

            with st.spinner("Signing in..."):

                ok, message = login_user(email, password)

            if ok:

                role = st.session_state.get("role")

                if role == "student":

                    st.switch_page("pages/student_dashboard.py")

                elif role == "tutor":

                    st.switch_page("pages/tutor_dashboard.py")

                else:
                    st.error("Invalid account role.")

            else:
                st.error(message)

        st.divider()

        st.html("""
        <div class="registration-label">
            New to TutorHub? Create your account.
        </div>
        """)

        if st.button("Join as a student", use_container_width=True):

            st.session_state["selected_role"] = "Student"

            st.switch_page("pages/student_reg.py")

        if st.button("Join as a tutor", use_container_width=True):

            st.session_state["selected_role"] = "Tutor"

            st.switch_page("pages/tutor_reg.py")


# =====================================
# FOOTER
# =====================================

st.divider()

st.html("""
<div class="footer-text">
    TutorHub &nbsp;·&nbsp; Campus Tutoring Network
    &nbsp;·&nbsp; Built for students, by students.
</div>
""")
