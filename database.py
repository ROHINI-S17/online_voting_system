import sqlite3

DB_NAME = "voting_system.db"

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role     TEXT NOT NULL DEFAULT 'admin'
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS election (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date   TEXT NOT NULL,
            is_active  INTEGER DEFAULT 1,
            tie_rule   TEXT DEFAULT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS candidates (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id TEXT UNIQUE NOT NULL,
            name         TEXT NOT NULL,
            party        TEXT NOT NULL,
            vote_count   INTEGER DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS voters (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id  TEXT UNIQUE NOT NULL,
            name      TEXT NOT NULL,
            password  TEXT NOT NULL,
            age       INTEGER NOT NULL,
            status    TEXT NOT NULL DEFAULT 'registered'
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS votes (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id     TEXT NOT NULL,
            candidate_id TEXT NOT NULL,
            timestamp    DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute("INSERT OR IGNORE INTO admins (username, password, role) VALUES (?, ?, ?)", ("admin", "admin123", "admin"))
    cursor.execute("INSERT OR IGNORE INTO admins (username, password, role) VALUES (?, ?, ?)", ("eco", "eco123", "eco"))

    conn.commit()
    conn.close()
