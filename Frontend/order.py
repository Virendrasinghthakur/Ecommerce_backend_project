import streamlit as st
import requests

BASE_URL = "http://127.0.0.1:8000"


def order_page():
    st.header("Your Orders")

    token = st.session_state.get("access_token")
    if not token:
        st.error("Please login first")
        return

    headers = {"Authorization": f"Bearer {token}"}

    try:
        res = requests.get(
            f"{BASE_URL}/orders",
            headers=headers,
            timeout=5
        )

        if res.status_code == 200:
            data = res.json()

            if not data.get("success"):
                st.info(data.get("response", "No orders found"))
                return

            orders = data.get("response", [])

            if not orders:
                st.info("No orders found")
                return

            for order in orders:
                st.write(
                    f"Order ID: {order.get('order_item_id')} | "
                    f"Product ID: {order.get('product_id')} | "
                    f"Qty: {order.get('qty')} | "
                    f"Amount: ₹{order.get('amount')} | "
                    f"Status: {order.get('status')}"
                )

        else:
            st.error("Failed to load orders")

    except requests.exceptions.ConnectionError:
        st.error("Backend not running")
