import streamlit as st

# ---- UI imports ----
from auth import login as login_ui, signup as signup_ui
from product import product_page
from cart import cart_page
from order import order_page

st.set_page_config(page_title="Apni Dukaan", layout="wide")

# ================= SESSION INIT =================
if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "page" not in st.session_state:
    st.session_state.page = "products"

# ================= AUTH GATE =================
if not st.session_state.access_token:
    st.title("Welcome to Apni Dukaan ")

    tab1, tab2 = st.tabs(["Login", "Signup"])

    with tab1:
        login_ui()

    with tab2:
        signup_ui()

    st.stop()   

# ================= SIDEBAR =================
st.sidebar.title("Menu")

if st.sidebar.button("Products"):
    st.session_state.page = "products"

if st.sidebar.button("Cart"):
    st.session_state.page = "cart"

if st.sidebar.button("Orders"):
    st.session_state.page = "orders"

if st.sidebar.button("Logout"):
    st.session_state.clear()
    st.rerun()

# ================= PAGE ROUTER =================
page = st.session_state.page

if page == "products":
    product_page()

elif page == "cart":
    cart_page()

elif page == "orders":
    order_page()
