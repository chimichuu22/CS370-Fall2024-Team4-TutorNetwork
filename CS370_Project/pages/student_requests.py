
import streamlit as st

from pages.style import apply_style

from components import (
    sidebar,
    page_header,
    session_card,
    empty_state
)

from session_store import requests, decide
from auth import require_role


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="TutorHub | Student Requests",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_style()


# =====================================
# AUTHENTICATION
# =====================================

tutor_id = require_role("tutor")


# =====================================
# SIDEBAR AND HEADER
# =====================================

sidebar("tutor", "student_requests")

page_header(
    "Student Requests",
    "Review tutoring requests, manage approvals, "
    "and connect with your students.",
    "tutor"
)


# =====================================
# LOAD DATABASE RECORDS
# =====================================

all_requests = requests()

pending = [
    item for item in all_requests
    if item["status"] == "Pending"
]

accepted = [
    item for item in all_requests
    if item["status"] == "Accepted"
]

declined = [
    item for item in all_requests
    if item["status"] == "Declined"
]

completed = [
    item for item in all_requests
    if item["status"] == "Completed"
]


# =====================================
# SUCCESS NOTIFICATION
# =====================================

if "decision_message" in st.session_state:

    st.success(
        st.session_state.pop("decision_message")
    )


# =====================================
# REQUEST STATISTICS
# =====================================

st.subheader("Request Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Pending requests",
        len(pending)
    )

with col2:

    st.metric(
        "Accepted requests",
        len(accepted)
    )

with col3:

    st.metric(
        "Declined requests",
        len(declined)
    )

with col4:

    st.metric(
        "Completed sessions",
        len(completed)
    )


st.divider()


# =====================================
# REQUEST MANAGEMENT
# =====================================

st.header("Manage Requests")

st.caption(
    "Review incoming requests and track their status."
)

tab1, tab2, tab3, tab4 = st.tabs([

    f"Pending ({len(pending)})",

    f"Accepted ({len(accepted)})",

    f"Declined ({len(declined)})",

    f"Completed ({len(completed)})"

])


# =====================================
# UPDATE REQUEST STATUS
# =====================================

def update_request(request_id, status):

    success = decide(
        request_id,
        status
    )

    if success:

        st.session_state["decision_message"] = (
            f"Request {status.lower()} successfully."
        )

        st.rerun()

    else:

        st.error(
            "Unable to update this request. "
            "Please refresh and try again."
        )


# =====================================
# PENDING REQUESTS
# =====================================

with tab1:

    if not pending:

        empty_state(
            "No pending requests. "
            "New student requests will appear here."
        )

    for item in pending:

        with st.container(border=True):

            session_card(
                item,
                person="student"
            )

            if item.get("message"):

                st.caption("STUDENT MESSAGE")

                st.write(item["message"])

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "Accept Request",
                    key=f"accept_{item['id']}",
                    type="primary",
                    use_container_width=True,
                    icon=":material/check_circle:"
                ):

                    update_request(
                        item["id"],
                        "Accepted"
                    )

            with col2:

                if st.button(
                    "Decline Request",
                    key=f"decline_{item['id']}",
                    use_container_width=True,
                    icon=":material/cancel:"
                ):

                    update_request(
                        item["id"],
                        "Declined"
                    )


# =====================================
# ACCEPTED REQUESTS
# =====================================

with tab2:

    if not accepted:

        empty_state(
            "No accepted requests yet."
        )

    for item in accepted:

        session_card(
            item,
            person="student"
        )


# =====================================
# DECLINED REQUESTS
# =====================================

with tab3:

    if not declined:

        empty_state(
            "No declined requests."
        )

    for item in declined:

        session_card(
            item,
            person="student"
        )


# =====================================
# COMPLETED REQUESTS
# =====================================

with tab4:

    if not completed:

        empty_state(
            "No completed tutoring sessions yet."
        )

    for item in completed:

        session_card(
            item,
            person="student"
        )


# =====================================
# DASHBOARD NAVIGATION
# =====================================

st.divider()

if st.button(
    "Back to Dashboard",
    icon=":material/arrow_back:"
):

    st.switch_page(
        "pages/tutor_dashboard.py"
    )


# =====================================
# FOOTER
# =====================================

st.html("""
<div style="
    text-align: center;
    color: #94A3B8;
    font-size: 12px;
    padding: 15px;
">
    TutorHub &nbsp;·&nbsp; Student Requests
    &nbsp;·&nbsp; Campus Learning Network
</div>
""")
