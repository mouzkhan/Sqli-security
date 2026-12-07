import sqlite3
import os

DB_NAME = "sqli_lab.db"

def init_db():
    # Remove existing DB to start fresh
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Create Users Table
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT,
            role TEXT
        )
    ''')

    # 2. Create Secret Table (The Flag)
    cursor.execute('''
        CREATE TABLE secrets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            secret_flag TEXT
        )
    ''')

    # 3. Seed Data
    # Normal Users
    cursor.execute("INSERT INTO users (username, password, role) VALUES ('alice', 'password123', 'user')")
    cursor.execute("INSERT INTO users (username, password, role) VALUES ('bob', 'secret456', 'user')")
    
    # Admin User (The target)
    cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'supersecret', 'admin')")

    # The Flag (Hidden data)
    cursor.execute("INSERT INTO secrets (secret_flag) VALUES ('FLAG{SQLi_Simulator_Safe_Lab}')")

    conn.commit()
    conn.close()
    print(f"Database '{DB_NAME}' initialized successfully.")

if __name__ == "__main__":
    init_db()