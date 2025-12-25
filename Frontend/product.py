import streamlit as st
import requests
from config import BASE_URL


def product_page():
    st.header("Products")

    token = st.session_state.get("access_token")
    if not token:
        st.error("You are not logged in")
        return

    headers = {"Authorization": f"Bearer {token}"}

    # 🔍 SEARCH
    query = st.text_input("Search products")

    try:
        url = f"{BASE_URL}/search?query={query}" if query else f"{BASE_URL}/products"
        res = requests.get(url, headers=headers, timeout=5)

        if res.status_code == 401:
            st.error("Session expired. Please login again.")
            st.session_state.clear()
            st.rerun()
            return

        data = res.json()
        products = data.get("response", [])

        if not products:
            st.info("No products found")
            return

        for p in products:
            st.subheader(p.get("name", "N/A"))
            st.write(f"₹ {p.get('price', 'N/A')}")
            st.write(f"Category: {p.get('category', 'N/A')}")

            qty = st.number_input(
                "Quantity",
                min_value=1,
                value=1,
                key=f"qty_{p.get('id')}"
            )

            if st.button("Add to Cart", key=f"add_{p.get('id')}"):
                add = requests.post(
                    f"{BASE_URL}/cart/add",
                    headers=headers,
                    params={
                        "product_id": p.get("id"),
                        "qty": qty
                    },
                    timeout=5
                )

                if add.status_code == 201:
                    st.success("Added to cart")
                else:
                    st.error("Failed to add to cart")

            st.divider()

    except requests.exceptions.ConnectionError:
        st.error("Backend not running")

    # 🧭 QUICK NAV
    col1, col2 = st.columns(2)
    with col1:
        if st.button("View Cart"):
            st.session_state.page = "cart"
            st.rerun()

    with col2:
        if st.button("View Orders"):
            st.session_state.page = "orders"
            st.rerun()
