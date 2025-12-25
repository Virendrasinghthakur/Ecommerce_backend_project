import streamlit as st
import requests

BASE_URL = "http://127.0.0.1:8000"


def cart_page():
    st.header("Your Cart")

    token = st.session_state.get("access_token")
    if not token:
        st.error("Please login first")
        return

    headers = {"Authorization": f"Bearer {token}"}

    try:
        res = requests.get(
            f"{BASE_URL}/cart",
            headers=headers,
            timeout=5
        )

        if res.status_code == 200:
            data = res.json()

            if not data.get("success"):
                st.info(data.get("response", "Cart is empty"))
                return

            items = data.get("response", [])

            if not items:
                st.info("Cart is empty")
                return

            for item in items:
                st.write(
                    f"Product ID: {item.get('product_id')} | "
                    f"Quantity: {item.get('qty')}"
                )

        else:
            st.error("Failed to load cart")

    except requests.exceptions.ConnectionError:
        st.error("Backend not running")
