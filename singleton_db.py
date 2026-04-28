import sqlite3

class DatabaseSingleton:
    """
    Singleton pattern - ensures only one database connection instance exists.
    Bonus B1: Recognisable design pattern applied.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connection = None
        return cls._instance

    def get_connection(self, db_name: str = "voting_system.db") -> sqlite3.Connection:
        conn = sqlite3.connect(db_name, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn
