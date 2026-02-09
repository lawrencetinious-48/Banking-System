# ==================== Project Details ====================
# Date: 2026-01-28 (Updated: )
# By: Mulindwa Lawrence Tinious
# Project: Banking Management System (Storage: SQLite)
# Notes: Enhanced with bug fixes, refactoring, and new features

from database import initialize_database, get_db_connection, logger, LOG_FILE
from model_class import Client, Transactions
from typing import List, Optional, Dict
import re
from datetime import datetime
import cowsay
import phonenumbers as pn
from phonenumbers import geocoder, carrier

# ===== Configuration =====
TRANSACTION_FILE = "client.json"
DEFAULT_PHONE = "+256709862572"


# ===== Input Validation Helpers =====
def get_name() -> str:
    while True:
        user_name = input("Enter your name: ").title().strip()
        if not user_name:
            print("Name cannot be empty.")
            continue
        if not user_name.replace(" ", "").isalpha():
            print("Invalid name. Use letters only.")
            continue
        return user_name


def get_age() -> int:
    while True:
        try:
            age = int(input("Enter your age: ").strip())
            if 18 <= age <= 120:
                return age
            print("Age must be between 18 and 120.")
        except ValueError:
            print("Invalid age. Please enter a number.")


def get_gender() -> str:
    genders = ["male", "female", "other"]
    while True:
        user_input = input(f"Enter your gender {genders}: ").strip().lower()
        if user_input in genders:
            return user_input
        print(f"Invalid input. Choose from {genders}.")


def get_email() -> str:
    while True:
        user_email = input("Enter your email: ").strip().lower()
        if re.match(r"^[^@]+@[^@]+\.[^@]+$", user_email):
            return user_email
        print("Invalid email format.")


def get_ID_no() -> str:
    while True:
        user_input = input("Enter your National ID (9 digits): ").strip()
        if user_input.isdigit() and len(user_input) == 9:
            return user_input
        print("Invalid National ID. Must be 9 digits.")


def get_phone_info() -> Dict[str, str]:
    while True:
        user_input = input(f"Enter your phone number (e.g. {DEFAULT_PHONE}): ").strip()
        try:
            user_number = pn.parse(user_input, None)
            if not pn.is_valid_number(user_number):
                print("Invalid phone number.")
                continue

            return {
                "country": geocoder.description_for_number(user_number, "en") or "Unknown",
                "network": carrier.name_for_number(user_number, "en") or "Unknown",
                "phone": pn.format_number(
                    user_number, pn.PhoneNumberFormat.INTERNATIONAL
                ),
            }
        except pn.NumberParseException:
            print("Invalid phone number format.")


# ===== Client Menu System =====
def client_menu(client: Client):
    assert client.client_id is not None, "Client must have an ID"
    transaction = Transactions(client.client_id, client.balance)

    while True:
        print(f"\n===== CLIENT MENU ({client.name}) =====")
        print(f"Current Balance: {transaction.get_balance():.2f}")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. View Balance")
        print("4. Transaction History")
        print("5. Update Profile")
        print("6. Exit")

        choice = input("\nEnter your choice (1-6): ").strip()

        try:
            match choice:
                case "1":
                    amount = float(input("Enter deposit amount: "))
                    transaction.deposit(amount)
                    client.balance = transaction.get_balance()
                    client.save_to_db()

                case "2":
                    amount = float(input("Enter withdrawal amount: "))
                    transaction.withdraw(amount)
                    client.balance = transaction.get_balance()
                    client.save_to_db()

                case "3":
                    print(f"\nYour current balance: {transaction.get_balance():.2f}")

                case "4":
                    transaction.display_history()

                case "5":
                    update_client_profile(client)

                case "6":
                    print("Thank you for using our banking system. Goodbye!")
                    break

                case _:
                    print("Invalid choice.")
        except Exception as error:
            print(f"Error: {error}")


def update_client_profile(client: Client) -> None:
    print("\n--- Update Profile ---")
    print("1. Update Email")
    print("2. Update Age")
    print("3. Update Phone")
    print("4. Back")

    choice = input("Select option (1-4): ").strip()

    match choice:
        case "1":
            client.email = get_email()
        case "2":
            client.age = get_age()
        case "3":
            info = get_phone_info()
            client.phone = info["phone"]
            client.country = info["country"]
            client.network = info["network"]
        case "4":
            return
        case _:
            print("Invalid choice.")
            return

    client.save_to_db()
    print("Profile updated successfully.")


def view_all_clients() -> None:
    clients = Client.get_all()
    if not clients:
        print("No clients found.")
        return

    print("\n===== ALL CLIENTS =====")
    for client in clients:
        print(client)


def search_client() -> Optional[Client]:
    client_id = input("Enter client ID: ").strip()
    if client_id.isdigit():
        return Client.get_by_id(int(client_id))
    print("Invalid client ID.")
    return None


def delete_client() -> None:
    client = search_client()
    if not client:
        return

    confirm = input(f"Delete {client.name}? (yes/no): ").lower()
    if confirm == "yes":
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transactions WHERE client_id=?", (client.client_id,))
            cursor.execute("DELETE FROM clients WHERE id=?", (client.client_id,))
        print("Client deleted.")


def main():
    print("Banking Management System started")

    while True:
        print("\n===== MAIN MENU =====")
        print("1. Create Client")
        print("2. Access Client")
        print("3. View All Clients")
        print("4. Delete Client")
        print("5. Exit")

        choice = input("Choose: ").strip()

        match choice:
            case "1":
                info = get_phone_info()
                client = Client(
                    name=get_name(),
                    age=get_age(),
                    gender=get_gender(),
                    email=get_email(),
                    ID_no=get_ID_no(),
                    country=info["country"],
                    network=info["network"],
                    phone=info["phone"],
                    balance=0.0,
                )
                client.save_to_db()
                print("Client created successfully.")

            case "2":
                client = search_client()
                if client:
                    client_menu(client)

            case "3":
                view_all_clients()

            case "4":
                delete_client()

            case "5":
                print(cowsay.tux("Goodbye!"))#type: ignore
                break

            case _:
                print("Invalid option.")


if __name__ == "__main__":
    initialize_database()
    main()
