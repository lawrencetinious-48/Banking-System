from typing import List, Optional, Dict, Tuple
from datetime import datetime
from database import get_db_connection, logger
class Transactions:
    """Manages client transactions"""
    pattern = r"(\d{2}/\d{2}/\d{4})\s+(.+?)\s+(-?\d+\.\d{2})\s+(\d+\.\d{2})"

    def __init__(self, client_id: int, balance: float = 0.0):
        self.client_id = client_id
        self.balance = balance
        self.transaction_history: List[Dict] = []
        self.load_transactions()

    def load_transactions(self) -> None:
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT * FROM transactions WHERE client_id=? ORDER BY created_at DESC",
                    (self.client_id,)
                )
                for row in cursor.fetchall():
                    self.transaction_history.append({
                        "date": row['transaction_date'],
                        "description": row['description'],
                        "amount": row['amount'],
                        "balance": row['balance']
                    })
        except Exception as error:
            print(f"failed to load transactions: {error}")

    def deposit(self, amount: float) -> bool:
        try:
            if amount <= 0:
                print("Deposit amount must be positive.")
                return False
            
            self.balance += amount
            self._save_transaction("Deposit", amount)
            print(f"Deposit successful. New balance: {self.balance:.3f}")
            return True
        except Exception as error:
            print(f"Deposit failed: {error}")
            return False

    def withdraw(self, amount: float) -> bool:
        try:
            if amount <= 0:
                print("Withdrawal amount must be positive.")
                return False
            if amount > self.balance:
                print(f"Insufficient funds. Available balance: {self.balance:.3f}")
                return False
            
            self.balance -= amount
            self._save_transaction("Withdrawal", -amount)
            print(f"Withdrawal successful. New balance: {self.balance:.4f}")
            return True
        except Exception as error:
            print(f"Withdrawal failed: {error}")
            return False

    def _save_transaction(self, description: str, amount: float) -> None:
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                transaction_date = datetime.now().strftime("%d/%m/%Y")
                
                cursor.execute("""
                    INSERT INTO transactions(client_id, transaction_date, description, amount, balance)
                    VALUES(?, ?, ?, ?, ?)
                """, 
                (self.client_id, transaction_date, description, amount, self.balance)
                )
                
                cursor.execute(
                    "UPDATE clients SET balance=? WHERE id=?",
                    (self.balance, self.client_id)
                )

                print(f"Transaction saved - Client {self.client_id}: {description} {amount}")
        except Exception as error:
            print(f"Failed to save transaction: {error}")

    def get_balance(self) -> float:
        return self.balance

    def display_history(self) -> None:
        if not self.transaction_history:
            print("No transactions found.")
            return
        
        print("\n--- Transaction History ---")
        print(f"{'Date': <12} {'Description':<15} {'Amount':<12} {'Balance':<12}")
        print("-" * 51)
        for trans in self.transaction_history:
            print(f"{trans['date']:<12} {trans['description']:<15} {trans['amount']:>10.2f}  {trans['balance']:>10.2f}")

class Client:
    """Represents a bank client"""
    def __init__(self, name: str, age: int, gender: str, email: str, 
                 ID_no: str, country: str = "", network: str = "", 
                 phone: str = "", client_id: Optional[int] = None, balance: float = 0.0):
        self.client_id = client_id
        self.name = name
        self.age = int(age)
        self.gender = gender
        self.email = email
        self.ID_no = ID_no
        self.country = country
        self.network = network
        self.phone = phone
        self.balance = float(balance)

        self.client_id = client_id
        self.name = name
        self.age = age
        self.gender = gender
        self.email = email
        self.ID_no = ID_no
        self.country = country
        self.network = network
        self.phone = phone
        self.balance = balance

    def __str__(self) -> str:
        return (
            f"ID: {self.client_id} | Name: {self.name} | Age: {self.age} | "
            f"Email: {self.email} | Balance: {self.balance:.2f}"
        )

    def save_to_db(self) -> bool:
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                if self.client_id:
                    cursor.execute(
                        """
                        UPDATE clients
                        SET name=?, age=?, gender=?, email_address=?,
                            country=?, network=?, phone_number=?, balance=?, updated_at=?
                        WHERE id=?
                        """,
                        (
                            self.name,
                            self.age,
                            self.gender,
                            self.email,
                            self.country,
                            self.network,
                            self.phone,
                            self.balance,
                            datetime.now(),
                            self.client_id,
                        ),
                    )
                else:
                    cursor.execute(
                        """
                        INSERT INTO clients
                        (name, age, gender, email_address, ID_no, country, network, phone_number, balance)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            self.name,
                            self.age,
                            self.gender,
                            self.email,
                            self.ID_no,
                            self.country,
                            self.network,
                            self.phone,
                            self.balance,
                        ),
                    )
                    self.client_id = cursor.lastrowid
            return True
        except Exception as error:
            logger.error(f"Failed to save client: {error}")
            return False

    @staticmethod
    def get_by_id(client_id: int) -> Optional["Client"]:
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM clients WHERE id=?", (client_id,))
                row = cursor.fetchone()
                if row:
                    return Client(
                        name=row["name"],
                        age=row["age"],
                        gender=row["gender"],
                        email=row["email_address"],
                        ID_no=row["ID_no"],
                        country=row["country"],
                        network=row["network"],
                        phone=row["phone_number"],
                        client_id=row["id"],
                        balance=row["balance"],
                    )
        except Exception as error:
            logger.error(f"Failed to retrieve client: {error}")
        return None

    @staticmethod
    def get_all() -> List["Client"]:
        clients = []
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM clients")
                for row in cursor.fetchall():
                    clients.append(
                        Client(
                            name=row["name"],
                            age=row["age"],
                            gender=row["gender"],
                            email=row["email_address"],
                            ID_no=row["ID_no"],
                            country=row["country"],
                            network=row["network"],
                            phone=row["phone_number"],
                            client_id=row["id"],
                            balance=row["balance"],
                        )
                    )
        except Exception as error:
            logger.error(f"Failed to retrieve clients: {error}")
        return clients