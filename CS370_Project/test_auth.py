import streamlit as st
import requests

url = st.secrets["supabase"]["url"].strip().rstrip("/")
key = st.secrets["supabase"]["key"].strip()

email = st.text_input("Test Email")
password = st.text_input("Test Password", type="password")

if st.button("Test Registration"):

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
                "full_name": "Test Student",
                "role": "student"
            }
        },
        timeout=15
    )

    st.write("Status Code:", response.status_code)

    if response.ok:
        st.success("Registration successful!")
    else:
        st.write("Response:", response.text)