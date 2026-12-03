import datetime
import hashlib
import hmac
import json
import os
import sys
import time
import webbrowser

import Casino

password = ""
balance = 0.0
amount_deposited_today = 0.0
last_deposit_date = "0"

DAILY_DEPOSIT_LIMIT = 100
SAVE_FILE = os.path.join(os.path.dirname(__file__), "BankVault2.json")
ABOUT_FILE = os.path.join(os.path.dirname(__file__), "About.md")


# Password functions

def hash_password(plain_password):
    salt = os.urandom(16)
    key = hashlib.pbkdf2_hmac("sha256", plain_password.encode(), salt, 200_000)
    return (salt + key).hex()  # hex string so it can go in the JSON file


def check_password(plain_password, stored):
    try:
        raw = bytes.fromhex(stored)
    except ValueError:
        return False
    salt, key = raw[:16], raw[16:]
    new_key = hashlib.pbkdf2_hmac("sha256", plain_password.encode(), salt, 200_000)
    return hmac.compare_digest(key, new_key)


# Helper functions

def get_number(prompt, number_type):
    try:
        return number_type(input(prompt))
    except ValueError:
        return None


def get_amount(prompt):
    """Ask for an amount of money. Returns it, or None if it was invalid."""
    amount = get_number(prompt, float)

    if amount is not None:
        amount = round(amount, 2)

    # "not amount > 0" (instead of "amount <= 0") also catches weird input like "nan"
    if amount is None or not amount > 0:
        print("Invalid amount. It must be a number of at least £0.01.")
        return None

    return amount


# Menus

def welcome_bank():
    print("================================")
    print("     Welcome to the Bank")
    print("================================")
    print()


def bank_options():
    print("Options:")
    print()
    print("1) View Balance")
    print()
    print("2) Deposit Money")
    print()
    print("3) Withdraw Money")
    print()
    print("4) Gamble")
    print()
    print("5) Settings")
    print()
    print("6) Exit")
    print()
    print()


def bank_menu():
    welcome_bank()
    bank_options()


def settings_menu():
    print()
    print("==========================")
    print("== Welcome To Settings! ==")
    print("==========================")
    print()
    print("Options:")
    print()
    print("1) Change Password")
    print()
    print("2) Casino Statistics")
    print()
    print("3) Delete Account")
    print()
    print("4) About")
    print()
    print("5) Return To Bank")
    print()


# Saving and loading 

def file_read():
    global password, balance, amount_deposited_today, last_deposit_date

    with open(SAVE_FILE, "r") as f:
        data = json.load(f)

    password = data["password"]
    balance = data["balance"]
    amount_deposited_today = data["amount_deposited_today"]
    last_deposit_date = data["last_deposit_date"]

    casino_data = data.get("casino", {})
    Casino.games_played = casino_data.get("games_played", 0)
    Casino.games_won = casino_data.get("games_won", 0)
    Casino.games_lost = casino_data.get("games_lost", 0)


def file_write():
    data = {
        "password": password,
        "balance": balance,
        "amount_deposited_today": amount_deposited_today,
        "last_deposit_date": last_deposit_date,
        "casino": {
            "games_played": Casino.games_played,
            "games_won": Casino.games_won,
            "games_lost": Casino.games_lost
        }
    }
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ---------- account functions ----------

def new_account():
    global password, balance, amount_deposited_today, last_deposit_date

    print("Welcome! It seems like you don't have a bank account yet. Let's create one for you.")

    new_password = input("Please create a password for your new bank account:  ")
    while new_password == "":
        print("Your password can't be empty.")
        new_password = input("Please create a password for your new bank account:  ")

    password = hash_password(new_password)
    print("Creating Account...")
    time.sleep(0.5)
    print("Your password has been set up successfully")
    print()
    print()
    print("In order to access your bank account, you will need to enter your password again.")
    print()

    balance = 0.0
    amount_deposited_today = 0.0
    last_deposit_date = str(datetime.date.today())
    file_write()


def password_enter():
    attempts = 3

    while attempts > 0:
        input_password = input("Enter Your Password: ")
        print("Checking Password...")
        time.sleep(0.5)

        if check_password(input_password, password):
            print("Correct Password!")
            print(f"Your Current Balance is £{balance:.2f}")
            return

        attempts -= 1
        print(f"Wrong password. {attempts} tries left.")

    print("Access Denied!")
    sys.exit()


def reset_daily_deposit():
    global amount_deposited_today, last_deposit_date

    today = str(datetime.date.today())

    if today != last_deposit_date:
        amount_deposited_today = 0.0
        last_deposit_date = today


# ---------- bank functions ----------

def deposit():
    global balance, amount_deposited_today

    left_today = round(DAILY_DEPOSIT_LIMIT - amount_deposited_today, 2)

    if left_today <= 0:
        print(f"You have reached your daily deposit limit of £{DAILY_DEPOSIT_LIMIT}. You cannot deposit any more money today.")
        return

    amount = get_amount(f"Please enter the amount you would like to deposit (You have £{left_today:.2f} left to deposit today): £")
    if amount is None:
        return

    if amount > left_today:
        print(f"Daily deposit limit exceeded. You can only deposit up to £{DAILY_DEPOSIT_LIMIT} per day.")
        return

    balance = round(balance + amount, 2)
    amount_deposited_today = round(amount_deposited_today + amount, 2)
    print(f"You have successfully deposited £{amount:.2f}. Your new balance is £{balance:.2f}")
    file_write()
    time.sleep(0.3)


def withdraw():
    global balance

    amount = get_amount("Please enter the amount you want to withdraw: £")
    if amount is None:
        return

    if amount > balance:
        print(f"Insufficient funds. Your current balance is £{balance:.2f}")
        return

    balance = round(balance - amount, 2)
    print("Withdrawing money...")
    time.sleep(0.5)
    print(f"You have successfully withdrawn £{amount:.2f}. Your new balance is £{balance:.2f}")
    file_write()


def casino_switch():
    global balance

    balance = Casino.casino(balance)
    file_write()


# ---------- settings functions ----------

def change_password():
    global password

    confirmation = input("Please confirm you want to change your password by typing 'YES':  ").strip().upper()
    if confirmation != "YES":
        print("Password change cancelled.")
        return

    attempts = 3
    while attempts > 0:
        input_password = input("Enter Your Old Password: ")

        if check_password(input_password, password):
            print("Correct Password!")

            new_password = input("Please enter a new password:  ")
            if new_password == "":
                print("Your password can't be empty.")
            elif check_password(new_password, password):
                print("You have entered the same password.")
            else:
                password = hash_password(new_password)
                file_write()
                print("Password changed successfully.")
            return

        attempts -= 1
        print(f"Wrong password. {attempts} tries left.")

    print("Access Denied!")


def casino_stats():
    print()
    print("===========================================")
    print("=== You Have Selected Casino Statistics ===")
    print("===========================================")
    print()
    print("LOADING STATS....")
    time.sleep(1)
    print(f"Games Played: {Casino.games_played}")
    print(f"Games Won: {Casino.games_won}")
    print(f"Games Lost: {Casino.games_lost}")

    if Casino.games_played > 0:
        win_rate = (Casino.games_won / Casino.games_played) * 100
        print(f"Win Rate: {win_rate:.1f}%")
    else:
        print("Win Rate: N/A")
    time.sleep(1)


def delete_account():
    confirmation = input("Are you sure you want to PERMANENTLY delete your account? (Type: YES):  ").strip().upper()
    if confirmation != "YES":
        print("Account deletion cancelled.")
        return

    print("ACCOUNT DELETING NOW")
    try:
        os.remove(SAVE_FILE)
    except FileNotFoundError:
        pass  # the file is already gone, so there is nothing to delete
    print("Account deleted successfully. Goodbye.")
    sys.exit()


def about():
    if os.path.exists(ABOUT_FILE):
        webbrowser.open(ABOUT_FILE)
    else:
        print("About.md could not be found.")


def settings():
    print("Loading settings...")
    time.sleep(0.5)

    while True:

        settings_menu()

        settings_option = get_number("Please select an option: ", int)
        if settings_option == 1:
            change_password()
        elif settings_option == 2:
            casino_stats()
        elif settings_option == 3:
            delete_account()
        elif settings_option == 4:
            about()
        elif settings_option == 5:
            print("Returning to the bank...")
            break
        else:
            print("Invalid option. Please choose 1, 2, 3, 4 or 5.")


# ---------- main code ----------

welcome_bank()
try:
    file_read()
except (FileNotFoundError, json.JSONDecodeError):
    new_account()
password_enter()

reset_daily_deposit()
time.sleep(1)

while True:

    print()
    bank_menu()

    user_option = get_number("Please select an option: ", int)
    if user_option == 1:
        print(f"Your current balance is £{balance:.2f}")
    elif user_option == 2:
        deposit()
    elif user_option == 3:
        withdraw()
    elif user_option == 4:
        casino_switch()
    elif user_option == 5:
        settings()
    elif user_option == 6:
        print("Goodbye!")
        break
    else:
        print("Invalid option. Please select 1, 2, 3, 4, 5 or 6.")














