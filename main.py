import json
import random
import string
from pathlib import Path
class Bank:


    @classmethod
    def _accountgenerate(cls):
        # alpha = random.choices(string.ascii_letters,k= 3)
        num = random.choices(string.digits,k = 11)
        # spchar = random.choices("!@#$%^&", k = 1)
        # id = alpha + num + spchar
        id = num
        random.shuffle(id)
        return "".join(id)

          


    database = "data.json"
    data = []


    try:
        if Path (database).exists():
            with open(database) as fs:
                data = json.loads(fs.read())
        else:
            print("NO such file exist")
    except Exception as err:
        print(f"An exception occured as {err}")


    @staticmethod
    def update():
        with open("data.json","w") as file:
            file.write(json.dumps(Bank.data,indent = 4))


    def CreatAcount(self):
        
        info = {
            "name" : input("Enter your name:-"),
            "age" : int(input("Enter Your age:-")),
            "email" : input("Enter your email:-"),
            "contact"  : input('Enter your Contact:-'),
            "pin": int(input("Enter your pin:-")),
            "account" : Bank._accountgenerate(),
            "balance" : 0

        }
        if info["age"]<18 or len(str(info["pin"])) != 4:
            print(" Sorry Your Bank Account be Created Don't Creat Again...")
        else:
            print("Bank Account Created Sucessfully...")
            for key ,value in info.items():
                print(f"{key}: {value}")

            Bank.data.append(info)
            Bank.update()


    def Access_Account(self):
        account_no = input("Enter your account Number:-")
        pin_no = int(input("Enter Your Pin number:-"))

        userdata = [i for i in Bank.data if i["account"] == account_no and i["pin"] == pin_no]

        if userdata == False:
            
            print("Sorry no data Foound")

        else:
            amount = int(input("How much you want to Deposit Amount:-"))
            if amount > 100000 or amount < 0:
                print("sorry the amount is too much you can deposit belo 100000 and above 0")

            else:
                
                userdata[0][ "balance"] += amount
                Bank.update()
                print("Amount deposit successfully")



    def WithdrawAmount(self):
            account_no = input("Enter your account Number:-")
            pin_no = int(input("Enter Your Pin number:-"))
        
            userdata = [i for i in Bank.data if i["account"] == account_no and i["pin"] == pin_no]

            if userdata == False:
                print("Sorry no data Found")

            else:
                
                withdraw = int(input("Hoe much you want to you Withdraw Amount:-"))
                if userdata [0][ "balance"] < withdraw:
                    print("Sorry you don't have that Money")

                else:
                    userdata[0]["balance"] -= withdraw
                    print("Amount Withdraw is Successfully:")
                    Bank.update()

    def show_details(self):
        account_no = input("Enter your account Number:-")
        pin_no = int(input("Enter Your Pin number:-"))
                
        userdata = [i for i in Bank.data if i["account"] == account_no and i["pin"] == pin_no]

        print("Your Information are  \n \n ")
        for i  in userdata[0]:
            print(f"{i} : {userdata[0][i]}")


    def Updatedetails(self):
        account_no = input("Enter your account Number:-")
        pin_no = int(input("Enter Your Pin number:-"))
                        
        userdata = [i for i in Bank.data if i["account"] == account_no and i["pin"] == pin_no]

        if userdata == False:
            print("No such user is Found")

        else:

            print("You cannot Change the age,account,Balance")
            print("Fill the details for the change or leave it Empty if no change")

            newdata = {
                "name"  : input("Please tell new name or press enter:"),
                "email" : input("Please tell new email or press enter:"),
                "pin" : int(input("piease tell new pin or press enter:"))

            }           

            if newdata["name"] =="":
                newdata["name"] = userdata[0]["name"]

            if newdata["email"] =="":
                newdata["email"] = userdata[0]["email"]

            
            if newdata["pin"] =="":
                newdata["pin"] = userdata[0]["pin"]

            newdata["age"] = userdata[0]["age"]
            newdata["account"] = userdata[0]["account"]
            newdata["balance"] = userdata[0]["balance"]

            if type(newdata["pin"]) == str:
                newdata["pin"] = int(newdata["pin"])

            for i in newdata:
                if newdata[i] == userdata[0][i]:
                    continue
                else:
                    userdata[0][i] = newdata[i]

            Bank.update()
            print("Details Update successfully:...")


    def Delete(self):
        account_no = input("Enter your account Number:-")
        pin_no = int(input("Enter Your Pin number:-"))
        
        userdata = [i for i in Bank.data if i["account"] == account_no and i["pin"] == pin_no]

        if userdata == False:
            print("Sorry no data Found")
        else:
            check = input("Press y if you actually want to delete the account or press n")
            if check == "n" or check == "N":
                print("Bypassed")
            else:
                index = Bank.data.index(userdata[0])
                Bank.data.pop(index)
                print("Account delete succcessfully:.....")
                Bank.update()



        
print("Bank Management System")
print("="*60)
print("Press 1 for Creating account details-:")
print("Press 2 for Deposit Amount-:")
print("Press 3 for Withdraw Amount-:")
print("press 4 for Show details Amount:-")
print("Press 5 for Updating account details-:")
print("Press 6 for deleting account details-:")
print("press 0 for Exit")

print("_" *60)



user = Bank()
choice = int(input("Enter any Choise:-"))

if choice ==1:
    user.CreatAcount()
    

if choice == 2:
    user.Access_Account()

if choice == 3:
    user.WithdrawAmount()

if choice == 4:
    user.show_details()

if choice == 5:
    user.Updatedetails()

if choice ==6:
    user.Delete()

if choice == 0:
    exit(0)



