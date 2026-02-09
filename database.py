import sqlite3
from contextlib import contextmanager
import logging

DATABASE_FILE = "client.db"

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception as error:
        conn.rollback()
        logger.error(f"Database error: {error}")
        raise
    finally:
        conn.close()

LOG_FILE = "banking.log"

logging.basicConfig(
    filename=LOG_FILE,
    encoding="utf-8",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

logger.debug("Debug logging initialized")
logger.info("Info logging initialized")
logger.warning("Warning logging initialized")
logger.error("Error logging initialized")

def initialize_database():
    """Initialize database and create tables"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clients(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    gender TEXT NOT NULL,
                    email_address TEXT NOT NULL,
                    ID_no TEXT NOT NULL UNIQUE,
                    country TEXT,
                    network TEXT,
                    phone_number TEXT,
                    next_of_kin_name TEXT,
                    next_of_kin_phone TEXT,
                    next_of_kin_network TEXT,
                    balance REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    client_id INTEGER NOT NULL,
                    transaction_date TEXT NOT NULL,
                    description TEXT NOT NULL,
                    amount REAL NOT NULL,
                    balance REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (client_id) REFERENCES clients(id)
                )
            """)

        print("Database initialized successfully")

    except Exception as error:
        logger.error(f"Failed to initialize database: {error}")
        print(f"Failed to initialize database: {error}")
        raise
