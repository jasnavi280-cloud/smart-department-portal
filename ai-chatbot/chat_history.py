import sqlite3

def connect_db():
    conn = sqlite3.connect("chat_history.db")
    return conn


def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT NOT NULL,
            bot_reply TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def save_chat(user_message, bot_reply):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO chat_history (user_message, bot_reply) VALUES (?, ?)",
        (user_message, bot_reply)
    )

    conn.commit()
    conn.close()


def get_history():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, user_message, bot_reply, created_at FROM chat_history ORDER BY id DESC"
    )

    history = cursor.fetchall()
    conn.close()

    return history
def get_history():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, user_message, bot_reply, created_at
        FROM chat_history
        ORDER BY id DESC
    """)

    history = cursor.fetchall()
    conn.close()

    return history