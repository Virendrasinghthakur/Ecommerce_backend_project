from datetime import datetime
from database import products_db, orders_db, cart_db, address_db


# ================= PRODUCT SEARCH =================

class search_prod:
    def __init__(self):
        self.Cid = None

    def _load_products(self):
        data = products_db.read()
        if isinstance(data, dict):
            return data.get("products", [])
        return []

    def search_products(self, products, query):
        if not isinstance(query, str):
            query = ""

        query = query.lower()
        result = []

        for p in products:
            if not isinstance(p, dict):
                continue

            name = str(p.get("name", "")).lower()
            category = str(p.get("category", "")).lower()

            if query in name or query in category:
                result.append(p)

        return result

    def display_product(self, products):
        if not products:
            return {
                "success": True,
                "response": []
            }

        return {
            "success": True,
            "response": products
        }

    def searching(self, query, Cid):
        self.Cid = Cid
        products = self._load_products()
        results = self.search_products(products, query)
        return self.display_product(results)


# ================= ADDRESS =================

class Address:
    def __init__(self, Cid):
        self.Cid = Cid

    def _get_next_address_id(self, addresses):
        if not addresses:
            return 1
        return max(a.get("address_id", 0) for a in addresses) + 1   # ✅ FIX

    def add_address(self, payload: dict):
        data = address_db.read()
        addresses = data.get("addresses", [])

        address_id = self._get_next_address_id(addresses)

        is_default = not any(
            a.get("customer_id") == self.Cid and a.get("is_default", False)
            for a in addresses
        )

        payload.update({
            "address_id": address_id,
            "customer_id": self.Cid,
            "is_default": is_default,
            "status": "ACTIVE",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

        addresses.append(payload)
        address_db.write(data)

        return {"success": True, "response": "address added"}

    def list_address(self):
        data = address_db.read()
        addresses = data.get("addresses", [])

        result = [
            a for a in addresses
            if a.get("customer_id") == self.Cid
        ]

        return {"success": True, "response": result}


# ================= ORDERS =================

class Order:
    def __init__(self, Cid):
        self.Cid = Cid

    def _get_product_price(self, product_id):
        data = products_db.read()
        products = data.get("products", [])

        for p in products:
            if p.get("id") == product_id:
                return p.get("price")
        return None

    def create_new_order(self, product_id, qty, payment_mode="COD"):
        if qty <= 0:   
            return {"success": False, "response": "invalid quantity"}

        data = orders_db.read()
        orders = data.get("orders", [])

        order_item_id = max(
            [o.get("order_item_id", 0) for o in orders],
            default=0
        ) + 1

        order_group_id = max(
            [o.get("order_group_id", 5000) for o in orders],
            default=5000
        ) + 1

        price = self._get_product_price(product_id)
        if price is None:
            return {"success": False, "response": "product not found"}

        order = {
            "order_item_id": order_item_id,
            "order_group_id": order_group_id,
            "customer_id": self.Cid,
            "product_id": product_id,
            "qty": qty,
            "amount": price * qty,
            "payment_mode": payment_mode,
            "status": "PLACED",
            "ordered_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        orders.append(order)
        orders_db.write(data)

        return {"success": True, "response": "order placed"}

    def check_prev_order(self):
        data = orders_db.read()
        orders = data.get("orders", [])

        result = [
            o for o in orders
            if o.get("customer_id") == self.Cid
            and o.get("status") != "DELIVERED"
        ]

        if not result:
            return {"success": False, "response": "no orders"}

        return {"success": True, "response": result}


# ================= CART =================

class Cart:
    def __init__(self, Cid):
        self.Cid = Cid

    def _get_cart(self, data):
        for cart in data.get("carts", []):
            if cart.get("customer_id") == self.Cid:
                return cart
        return None

    def add_item(self, product_id, qty):
        if qty <= 0:   
            return {"success": False, "response": "invalid quantity"}

        data = cart_db.read()
        data.setdefault("carts", [])   

        cart = self._get_cart(data)

        if not cart:
            cart = {"customer_id": self.Cid, "items": []}
            data["carts"].append(cart)

        cart["items"].append({
            "product_id": product_id,
            "qty": qty
        })

        cart_db.write(data)
        return {"success": True, "response": "item added to cart"}

    def view_cart(self):
        data = cart_db.read()
        cart = self._get_cart(data)

        if not cart or not cart.get("items"):
            return {"success": True, "response": "cart is empty"}

        return {"success": True, "response": cart["items"]}

    def checkIn_cart(self):
        data = cart_db.read()
        cart = self._get_cart(data)

        if not cart or not cart.get("items"):
            return {"success": True, "response": "cart is empty"}

        order = Order(self.Cid)
        for item in cart["items"]:
            order.create_new_order(item.get("product_id"), item.get("qty"))

        cart["items"].clear()
        cart_db.write(data)

        return {"success": True, "response": "order placed from cart"}
