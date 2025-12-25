import json
import os
from typing import Dict
import copy


# ================= BASE JSON DATABASE =================

class BaseJSONDB:
    FILE: str = ""
    DEFAULT: Dict = {}

    @classmethod
    def read(cls) -> Dict:
        """
        Safely read JSON data from disk.
        Always returns a valid structure.
        """
        if not cls.FILE:
            raise ValueError("FILE path not defined")

        if not os.path.exists(cls.FILE):
            return copy.deepcopy(cls.DEFAULT)   

        try:
            with open(cls.FILE, "r", encoding="utf-8") as file:
                content = file.read().strip()
                if not content:
                    return copy.deepcopy(cls.DEFAULT)  
                return json.loads(content)
        except (json.JSONDecodeError, IOError):
            return copy.deepcopy(cls.DEFAULT)   
    @classmethod
    def write(cls, data: Dict) -> None:
        """
        Safely write JSON data to disk.
        """
        if not cls.FILE:
            raise ValueError("FILE path not defined")   

        dir_path = os.path.dirname(cls.FILE)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)   

        temp_file = cls.FILE + ".tmp"

        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        os.replace(temp_file, cls.FILE)


# ================= APPLICATION DATABASES =================

class ProductsDB(BaseJSONDB):
    FILE = "database/products.json"
    DEFAULT = {"products": []}


class UsersDB(BaseJSONDB):
    FILE = "database/loginDB.json"
    DEFAULT = {"users": []}


class AddressDB(BaseJSONDB):
    FILE = "database/addresses.json"
    DEFAULT = {"addresses": []}


class OrdersDB(BaseJSONDB):
    FILE = "database/orders.json"
    DEFAULT = {"orders": []}


class CartDB(BaseJSONDB):
    FILE = "database/cart.json"
    DEFAULT = {"carts": []}


class RefreshTokenDB(BaseJSONDB):
    FILE = "database/refresh_tokens.json"
    DEFAULT = {"tokens": []}


# ================= CLEAN ALIASES =================

products_db = ProductsDB
users_db = UsersDB
address_db = AddressDB
orders_db = OrdersDB
cart_db = CartDB
refresh_db = RefreshTokenDB
