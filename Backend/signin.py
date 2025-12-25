from database import users_db
from security import verify_password, hash_password


class signup:
    def __init__(self, email, password, role):
        self.email = email.lower()
        self.password = password   
        self.role = role

    def create_Cid(self, db):
        users = db.get("users", [])
        if not users:
            return 1
        return max(
            u.get("customer_id", 0) for u in users
        ) + 1   

    def auth(self):
        db = users_db.read()
        users = db.get("users", [])

        for user in users:
            if user.get("email") == self.email:
                return {
                    "success": False,
                    "response": "user already exists"
                }

        Cid = self.create_Cid(db)

        new_user = {
            "customer_id": Cid,
            "email": self.email,
            "password": hash_password(self.password),   
            "role": self.role,
            "status": "active"
        }

        users.append(new_user)
        users_db.write(db)

        return {
            "success": True,
            "response": "account created successfully"
        }


class login:
    def __init__(self, email, password):
        self.email = email.lower()
        self.password = password

    def auth(self):
        db = users_db.read()
        users = db.get("users", [])

        for user in users:
            if user.get("email") == self.email:
                if not verify_password(
                    self.password,
                    user.get("password")
                ):
                    return {
                        "success": False,
                        "reason": "wrong password"
                    }

                return {
                    "success": True,
                    "Cid": user.get("customer_id")
                }

        return {
            "success": False,
            "reason": "no such user found"
        }
