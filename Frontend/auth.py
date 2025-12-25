import streamlit as st
import requests

BASE_URL = "http://127.0.0.1:8000"


def login():
    st.subheader("Login")

    email = st.text_input("Email", key="login_email")
    password = st.text_input("Password", type="password", key="login_password")

    if st.button("Login", key="login_btn"):
        if not email or not password:
            st.warning("Email and password required")
            return

        try:
            res = requests.post(
                f"{BASE_URL}/login",
                json={"email": email, "password": password},
                timeout=5
            )

            if res.status_code == 200:
                data = res.json()

                st.session_state["access_token"] = data.get("access_token")
                st.session_state["refresh_token"] = data.get("refresh_token")

                st.success("Login successful")
                st.rerun()

            else:
                try:
                    st.error(res.json().get("detail", "Invalid credentials"))
                except Exception:
                    st.error("Invalid credentials")

        except requests.exceptions.ConnectionError:
            st.error("Backend not running")


def signup():
    st.subheader("Create Account")

    email = st.text_input("Email", key="signup_email")
    password = st.text_input("Password", type="password", key="signup_password")
    confirm = st.text_input("Confirm Password", type="password", key="signup_confirm")

    if st.button("Signup", key="signup_btn"):
        if not all([email, password, confirm]):
            st.warning("All fields required")
            return

        if password != confirm:
            st.error("Passwords do not match")
            return

        try:
            res = requests.post(
                f"{BASE_URL}/signup",
                json={
                    "email": email,
                    "password": password
                },
                timeout=5
            )

            if res.status_code in (200, 201):
                st.success("Signup successful. Please login.")
            elif res.status_code == 409:
                st.error("User already exists")
            else:
                st.error("Signup failed")

        except requests.exceptions.ConnectionError:
            st.error("Backend not running")
