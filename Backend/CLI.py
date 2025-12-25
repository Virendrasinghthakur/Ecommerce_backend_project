from signin import login, signup
from searchorder import search_prod
search=search_prod()
from database import products_db
products=products_db.read()

class UserSignup:
    def __init__(self):
        self.result = self.log_in()
        self.Cid=None

    def log_in(self):
        print('Welcome to Flipkart!!')

        try:
            inp = int(input("""
This is the login page
1. Press 1 to login (if you already have an account)
2. Press 2 to signup (create new account)
3. press 3 to search products
>> """))
        except ValueError:
            return 'Please enter a number only.'
        if inp == 1:
            email = input('Enter your email address: ')
            password = input('Enter your password: ')
            obj=login(email, password)
            result=obj.auth()
            if result["success"]:
                self.Cid=result["Cid"]
                # return result['Cid']
                print( "Login successfull")
                return browse(result["Cid"])
            else:
                return result["reason"]
        elif inp == 2:
            email = input('Enter your email address: ')
            password = input('Enter a valid password: ')
            obj=signup(email, password, role='user')
            return obj.auth()
        elif inp==3:
            print('---Search Your Product---')
            search.searching(products)
        
        else:
            return 'Please select a valid option.'


class browse:
    def __init__(self,Cid):
        self.Cid=Cid
        self.menu()
    def menu(self):
        q=input("""
                [s]-search
                [v]-view your previous orders
                [c]-check items in your cart
                [a]-check your addresses 
        """)
        if q=='s':
            search.searching(products)
        elif q=='v':
            pass
        elif q=='c':
            pass
        elif q=='a':
            pass
        # elif q=='v':
        #     pass
        else:
            print("please select a valid option")
            self.menu()

user=UserSignup()
print(user.result)
# print(user.Cid)