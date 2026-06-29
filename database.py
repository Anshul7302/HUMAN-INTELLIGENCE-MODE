import sqlite3

DB_NAME = "human_ai.db"


def create_table():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS memory(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_input TEXT,
        ai_response TEXT
    )
    """)

    conn.commit()
    conn.close()


def create_user(name, email, password):
    try:
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users(name, email, password) VALUES (?, ?, ?)",
            (name, email, password)
        )

        conn.commit()
        conn.close()
        return True

    except Exception as e:
        print(e)
        return False


def check_user(email, password):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, password)
    )

    user = cur.fetchone()

    conn.close()

    return user


def save_memory(user_input, ai_response):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO memory(user_input, ai_response) VALUES (?, ?)",
        (user_input, ai_response)
    )

    conn.commit()
    conn.close()


def get_memory(limit=5):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute(
        "SELECT user_input, ai_response FROM memory ORDER BY id DESC LIMIT ?",
        (limit,)
    )

    data = cur.fetchall()

    conn.close()

    return data[::-1]
