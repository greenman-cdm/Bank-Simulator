import json
import os
import random
import sys
import time

SAVE_FILE = os.path.join(os.path.dirname(__file__), "BankVault2.json")
games_played = 0
games_won = 0
games_lost = 0


# Helper functions

def get_number(prompt, number_type):
    try:
        return number_type(input(prompt))
    except ValueError:
        return None


def get_bet(balance):
    """Ask for a bet. Returns the bet, or None if it was invalid."""
    bet = get_number("Please enter the amount you want to bet: £", float)

    if bet is not None:
        bet = round(bet, 2)

    # "not bet > 0" (instead of "bet <= 0") also catches weird input like "nan"
    if bet is None or not bet > 0:
        print("Invalid bet. Your bet must be a number of at least £0.01.")
        return None

    if bet > balance:
        print(f"Insufficient funds. Your current balance is £{balance:.2f}")
        return None

    return bet


def save_progress(balance):
    """Save the balance and stats straight away, so quitting mid-game can't undo a loss."""
    try:
        with open(SAVE_FILE, "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        return

    data["balance"] = balance
    data["casino"] = {
        "games_played": games_played,
        "games_won": games_won,
        "games_lost": games_lost
    }

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=2)


# Casino menu

def casino_menu():
    print(" ")
    print(" ")
    print("=============================")
    print("   Welcome to the casino!")
    print("=============================")
    print(" ")
    print("Games:")
    print(" ")
    print("1) ⚠ DOUBLE OR NOTHING ⚠")
    print("2) Coin Flip")
    print("3) Dice Roll")
    print("4) Slots")
    print("5) Exit")
    print(" ")
    print(" ")


def casino(balance):

    while True:

        casino_menu()

        user_option = get_number("Please select an option:  ", int)
        if user_option == 1:
            balance = double_or_nothing(balance)
        elif user_option == 2:
            balance = coin_flip(balance)
        elif user_option == 3:
            balance = dice_roll(balance)
        elif user_option == 4:
            balance = slots(balance)
        elif user_option == 5:
            print("Returning to the bank...")
            break
        else:
            print("Invalid option. Please choose 1, 2, 3, 4 or 5.")

    return balance


# Casino games

def double_or_nothing_menu(balance):
    print("============================")
    print("  ⚠ DOUBLE OR NOTHING ⚠")
    print("============================")
    print(" ")
    print("You are about to gamble your ENTIRE bank balance.")
    print(f"Current Balance: £{balance:.2f}")
    print(" ")
    print("If you WIN:")
    print("- Your balance will be doubled.")
    print(" ")
    print("If you LOSE:")
    print("- Your balance will become £0.")
    print("- Your save file will be permanently deleted.")
    print("- Your account will be lost FOREVER!!!")
    print(" ")
    print("THIS ACTION CANNOT BE UNDONE.")
    print(" ")


def double_or_nothing(balance):
    global games_played, games_won

    # Doubling £0 gives £0, so there is nothing to win. Don't risk the account for it
    if balance <= 0:
        print("You have no money to gamble!")
        time.sleep(1)
        return balance

    double_or_nothing_menu(balance)

    confirmation = input("Type YES to accept your fate, or anything else to cancel: ").upper()

    if confirmation != "YES":
        print("You have chosen to cancel the gamble. Returning to the casino menu.")
        return balance

    print("Good luck...")
    games_played += 1
    print("CHOOSING YOUR FATE....")
    time.sleep(2)

    outcome = random.choice(["win", "lose"])

    if outcome == "win":
        balance = round(balance * 2, 2)
        games_won += 1
        save_progress(balance)
        print(f"CONGRATULATIONS! You won! Your new balance is £{balance:.2f}")
    else:
        print("YOU LOST!")
        # Delete first, then count down, so closing the game mid-countdown can't save the account
        try:
            os.remove(SAVE_FILE)
        except FileNotFoundError:
            pass  # the file is already gone, so there is nothing to delete
        for i in range(5, 0, -1):
            print(f"Account deleting in {i}...")
            time.sleep(1)
        print("Account deleted.")
        sys.exit()

    return balance


def coin_flip(balance):
    global games_played, games_won, games_lost

    print("========================================")
    print("              COIN FLIP")
    print("========================================")
    print(" ")
    print(f"Current Balance: £{balance:.2f}")
    print(" ")
    print("If you guess the correct side of the coin (Heads or Tails), you will win your bet amount.")
    print("If you guess incorrectly, you will lose your bet amount.")
    print(" ")

    bet = get_bet(balance)
    if bet is None:
        return balance

    guessed_side = input("Please guess 'Heads' or 'Tails': ").capitalize()
    if guessed_side not in ["Heads", "Tails"]:
        print("Invalid guess. Please guess 'Heads' or 'Tails'.")
        return balance

    games_played += 1
    flipped_side = random.choice(["Heads", "Tails"])
    print(f"The coin landed on: {flipped_side}")

    if guessed_side == flipped_side:
        balance = round(balance + bet, 2)
        games_won += 1
        print(f"Congratulations! You guessed correctly and won £{bet:.2f}! Your new balance is £{balance:.2f}")
    else:
        balance = round(balance - bet, 2)
        games_lost += 1
        print(f"Sorry, you guessed incorrectly. You lost £{bet:.2f}. Your new balance is £{balance:.2f}")

    save_progress(balance)
    time.sleep(1)
    return balance


def dice_roll(balance):
    global games_played, games_won, games_lost

    print("========================================")
    print("               DICE ROLL")
    print("========================================")
    print(" ")
    print("The dice is about to be rolled.")
    print(" ")
    print(f"Current Balance: £{balance:.2f}")
    print(" ")
    print("If you guess the correct number (1-6), you will win 3 times your bet amount.")
    print("If you guess incorrectly, you will lose your bet amount.")
    print(" ")

    bet = get_bet(balance)
    if bet is None:
        return balance

    guessed_number = get_number("Please guess a number between 1 and 6: ", int)
    if guessed_number is None or guessed_number < 1 or guessed_number > 6:
        print("Invalid number. Please guess a number between 1 and 6.")
        return balance

    games_played += 1
    rolled_number = random.randint(1, 6)
    print(f"The dice rolled: {rolled_number}")

    if guessed_number == rolled_number:
        winnings = bet * 3
        balance = round(balance + winnings, 2)
        games_won += 1
        print(f"Congratulations! You guessed correctly and won £{winnings:.2f}! Your new balance is £{balance:.2f}")
    else:
        balance = round(balance - bet, 2)
        games_lost += 1
        print(f"Sorry, you guessed incorrectly. You lost £{bet:.2f}. Your new balance is £{balance:.2f}")

    save_progress(balance)
    time.sleep(1)
    return balance


def slots(balance):
    global games_played, games_won, games_lost

    print("========================================")
    print("                 SLOTS")
    print("========================================")
    print(" ")
    print(f"Current Balance: £{balance:.2f}")
    print(" ")
    print("If you get 3 matching numbers, you will win 10 times your bet amount.")
    print("If you get 2 matching numbers, you will get your bet back.")
    print("If you get no matching numbers, you will lose your bet amount.")
    print(" ")

    bet = get_bet(balance)
    if bet is None:
        return balance

    games_played += 1
    symbols = ["1", "2", "3", "4", "5"]
    slot_results = [random.choice(symbols) for _ in range(3)]
    print(f"The slots rolled: {' | '.join(slot_results)}")

    if slot_results[0] == slot_results[1] == slot_results[2]:
        winnings = bet * 10
        balance = round(balance + winnings, 2)
        games_won += 1
        print(f"JACKPOT! You got 3 matching numbers and won £{winnings:.2f}! Your new balance is £{balance:.2f}")
    elif slot_results[0] == slot_results[1] or slot_results[0] == slot_results[2] or slot_results[1] == slot_results[2]:
        # Money back: counts as neither a win nor a loss
        print(f"You got 2 matching numbers. You get your £{bet:.2f} back. Your balance is still £{balance:.2f}")
    else:
        balance = round(balance - bet, 2)
        games_lost += 1
        print(f"Sorry, you got no matching numbers. You lost £{bet:.2f}. Your new balance is £{balance:.2f}")

    save_progress(balance)
    time.sleep(1)
    return balance







