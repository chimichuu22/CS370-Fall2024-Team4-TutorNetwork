
import streamlit as st
import requests
from database import get_connection


def register_user(full_name, email, password, role):

    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name or not email or not password:
        return False, "Please fill in all fields."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    if role not in ("student", "tutor"):
        return False, "Invalid user role."

    url = st.secrets["supabase"]["url"].strip().rstrip("/")
    key = st.secrets["supabase"]["key"].strip()

    try:
        response = requests.post(
            f"{url}/auth/v1/signup",
            headers={
                "apikey": key,
                "Content-Type": "application/json"
            },
            json={
                "email": email,
                "password": password,
                "data": {
                    "full_name": full_name,
                    "role": role
                }
            },
            timeout=15
        )

        if response.ok:
            if response.json().get("access_token"):
                return True, "Registration successful! Please log in."

            return True, "Please check your email to confirm registration."

        return False, response.json().get(
            "msg", "Registration failed."
        )

    except Exception:
        return False, "Unable to complete registration. Please try again."


# Unified Login
def login_user(email, password, expected_role=None):

    email = email.strip().lower()

    if not email or not password:
        return False, "Please enter your email and password."

    url = st.secrets["supabase"]["url"].strip().rstrip("/")
    key = st.secrets["supabase"]["key"].strip()

    try:
        response = requests.post(
            f"{url}/auth/v1/token",
            params={"grant_type": "password"},
            headers={
                "apikey": key,
                "Content-Type": "application/json"
            },
            json={
                "email": email,
                "password": password
            },
            timeout=15
        )

        if not response.ok:
            return False, "Invalid email or password."

        data = response.json()
        auth_id = data["user"]["id"]

        conn = get_connection()

        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT user_id, full_name, email, role
                    FROM public.users
                    WHERE auth_id = %s
                """, (auth_id,))

                user = cur.fetchone()

        finally:
            conn.close()

        if not user:
            return False, "User profile not found."

        user_id, full_name, email, role = user

        if role not in ("student", "tutor"):
            return False, "Invalid user role."

        if expected_role is not None and role != expected_role:
            return False, f"Please use the {role} login page."

        st.session_state.clear()

        st.session_state["authenticated"] = True
        st.session_state["user_id"] = user_id
        st.session_state["full_name"] = full_name
        st.session_state["email"] = email
        st.session_state["role"] = role
        st.session_state["access_token"] = data["access_token"]
        st.session_state["refresh_token"] = data["refresh_token"]

        return True, "Login successful!"

    except Exception:
        return False, "Unable to log in. Please try again."


# Role-Based Access Control
def require_role(expected_role):

    if not st.session_state.get("authenticated", False):
        st.warning("Please log in to access this page.")
        st.stop()

    if st.session_state.get("role") != expected_role:
        st.error("Access denied. You do not have permission.")
        st.stop()

    token = st.session_state.get("access_token")

    if not token:
        st.session_state.clear()
        st.warning("Session expired. Please log in again.")
        st.stop()

    url = st.secrets["supabase"]["url"].strip().rstrip("/")
    key = st.secrets["supabase"]["key"].strip()

    try:
        response = requests.get(
            f"{url}/auth/v1/user",
            headers={
                "apikey": key,
                "Authorization": f"Bearer {token}"
            },
            timeout=10
        )

        if response.status_code in (401, 403):
            st.session_state.clear()
            st.warning("Session expired. Please log in again.")
            st.stop()

        if not response.ok:
            st.error("Unable to validate your session.")
            st.stop()

        auth_id = response.json()["id"]

        conn = get_connection()

        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT user_id, full_name, email, role
                    FROM public.users
                    WHERE auth_id = %s
                """, (auth_id,))

                user = cur.fetchone()

        finally:
            conn.close()

        if user is None:
            st.session_state.clear()
            st.error("User profile not found.")
            st.stop()

        user_id, full_name, email, role = user

        if role != expected_role:
            st.error("Access denied.")
            st.stop()

        st.session_state["user_id"] = user_id
        st.session_state["full_name"] = full_name
        st.session_state["email"] = email
        st.session_state["role"] = role

        return user_id

    except Exception:
        st.error("Unable to validate your session.")
        st.stop()


# Logout
def logout_user():

    token = st.session_state.get("access_token")

    url = st.secrets["supabase"]["url"].strip().rstrip("/")
    key = st.secrets["supabase"]["key"].strip()

    try:
        if token:
            requests.post(
                f"{url}/auth/v1/logout",
                params={"scope": "local"},
                headers={
                    "apikey": key,
                    "Authorization": f"Bearer {token}"
                },
                timeout=10
            )

    except requests.RequestException:
        pass

    finally:
        st.session_state.clear()

    st.switch_page("app.py")
