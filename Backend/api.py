from fastapi import FastAPI, HTTPException, status, Depends
from jose import jwt, JWTError

# ---- internal imports ----
from signin import login, signup
from searchorder import search_prod, Order, Cart, Address
from auth import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    SECRET_KEY,
    ALGORITHM,
)
from schems import (
    LoginRequest,
    SignupRequest,
    RefreshRequest,
    LogoutRequest,
)
from database import refresh_db

app = FastAPI(title="Flipkart Backend API")

# ================= AUTH =================

@app.post("/login", status_code=status.HTTP_200_OK)
def login_api(payload: LoginRequest):
    auth_service = login(payload.email, payload.password)
    result = auth_service.auth()

    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=result["reason"]
        )

    access_token = create_access_token({"Cid": result["Cid"]})
    refresh_token = create_refresh_token({"Cid": result["Cid"]})

    data = refresh_db.read()
    data.setdefault("tokens", [])
    data["tokens"].append({
        "Cid": result["Cid"],
        "token": refresh_token
    })
    refresh_db.write(data)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@app.post("/signup", status_code=status.HTTP_201_CREATED)
def signup_api(payload: SignupRequest):
    signup_service = signup(payload.email, payload.password, role="user")
    result = signup_service.auth()

    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=result["response"]
        )

    return {
        "status": "success",
        "message": result["response"]
    }


@app.post("/logout", status_code=status.HTTP_200_OK)
def logout_api(payload: LogoutRequest):
    data = refresh_db.read()
    data.setdefault("tokens", [])   

    data["tokens"] = [
        t for t in data["tokens"]
        if t.get("token") != payload.refresh_token   
    ]

    refresh_db.write(data)

    return {
        "status": "success",
        "message": "Logged out successfully"
    }


@app.post("/refresh", status_code=status.HTTP_200_OK)
def refresh_token_api(payload: RefreshRequest):
    try:
        decoded = jwt.decode(
            payload.refresh_token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired or invalid"
        )

    if decoded.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type"
        )

    cid = decoded.get("Cid")
    if not cid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    data = refresh_db.read()
    stored_tokens = [t.get("token") for t in data.get("tokens", [])]

    if payload.refresh_token not in stored_tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token revoked or invalid"
        )

    return {
        "access_token": create_access_token({"Cid": cid}),
        "token_type": "bearer",
    }

@app.get("/cart/view", status_code=status.HTTP_200_OK)
def view_cart_alias(
    Cid: int = Depends(get_current_user)
):
    return Cart(Cid).view_cart()

@app.get("/order/view", status_code=status.HTTP_200_OK)
def view_orders_alias(
    Cid: int = Depends(get_current_user)
):
    return Order(Cid).check_prev_order()

# ================= SEARCH =================
search_service = search_prod()

# ================= PRODUCTS =================

@app.get("/products", status_code=status.HTTP_200_OK)
def get_all_products(
    Cid: int = Depends(get_current_user)
):
    return search_service.searching("", Cid)


@app.get("/products/public")
def public_products():
    return search_service.searching("", Cid=0)


@app.get("/search", status_code=status.HTTP_200_OK)
def search_api(
    query: str,
    Cid: int = Depends(get_current_user)
):
    return search_service.searching(query, Cid)

# ================= ORDERS =================

@app.post("/order", status_code=status.HTTP_201_CREATED)
def create_order(
    product_id: int,
    qty: int,
    Cid: int = Depends(get_current_user)
):
    return Order(Cid).create_new_order(product_id, qty)


@app.post("/order/cancel", status_code=status.HTTP_200_OK)
def cancel_order(
    order_item_id: int,
    Cid: int = Depends(get_current_user)
):
    return Order(Cid).cancel_order(order_item_id)


@app.get("/orders", status_code=status.HTTP_200_OK)
def view_orders(
    Cid: int = Depends(get_current_user)
):
    return Order(Cid).check_prev_order()

# ================= CART =================

@app.post("/cart/add", status_code=status.HTTP_201_CREATED)
def add_to_cart(
    product_id: int,
    qty: int,
    Cid: int = Depends(get_current_user)
):
    return Cart(Cid).add_item(product_id, qty)


@app.get("/cart", status_code=status.HTTP_200_OK)
def view_cart(
    Cid: int = Depends(get_current_user)
):
    return Cart(Cid).view_cart()


@app.post("/cart/checkout", status_code=status.HTTP_200_OK)
def checkout_cart(
    Cid: int = Depends(get_current_user)
):
    return Cart(Cid).checkIn_cart()

# ================= ADDRESS =================

@app.post("/address", status_code=status.HTTP_201_CREATED)
def add_address(
    payload: dict,
    Cid: int = Depends(get_current_user)
):
    return Address(Cid).add_address(payload)
