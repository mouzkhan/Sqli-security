"""Initialize vulnerable lab database with fictional educational data."""

import sqlite3
import os

DB_NAME = os.environ.get('VULNERABLE_DB', 'vulnerable_lab.db')


def init_db():
    """Initialize database with fictional data for training."""
    # Remove existing DB to start fresh (only in development)
    if os.path.exists(DB_NAME):
        print(f"Removing existing database: {DB_NAME}")
        os.remove(DB_NAME)
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Create Users Table (plaintext passwords - VULNERABLE)
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT,
            role TEXT
        )
    ''')

    # 2. Create Products Table (for UNION injection demo)
    cursor.execute('''
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price REAL,
            description TEXT
        )
    ''')

    # 3. Create Secrets Table (hidden data to extract)
    cursor.execute('''
        CREATE TABLE secrets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            secret_flag TEXT,
            category TEXT
        )
    ''')

    # 4. Create Orders Table (for error-based demo)
    cursor.execute('''
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            status TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')

    # Seed Users (plaintext passwords - VULNERABLE)
    users = [
        ('alice', 'password123', 'user'),
        ('bob', 'secret456', 'user'),
        ('charlie', 'charlie789', 'user'),
        ('admin', 'admin123', 'admin'),
        ('demo', 'demo123', 'user'),
    ]
    
    cursor.executemany(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        users
    )

    # Seed Products
    products = [
        ('Laptop', 999.99, 'High-end laptop'),
        ('Mouse', 29.99, 'Wireless mouse'),
        ('Keyboard', 79.99, 'Mechanical keyboard'),
        ('Monitor', 299.99, '4K Monitor'),
        ('Headphones', 149.99, 'Noise-canceling headphones'),
    ]
    
    cursor.executemany(
        "INSERT INTO products (name, price, description) VALUES (?, ?, ?)",
        products
    )

    # Seed Secrets (hidden data to extract)
    secrets = [
        ('FLAG{Vulnerable_Lab_Demo}', 'training'),
        ('SECRET_KEY: sk_test_12345', 'api'),
        ('API_TOKEN: abc123xyz', 'api'),
    ]
    
    cursor.executemany(
        "INSERT INTO secrets (secret_flag, category) VALUES (?, ?)",
        secrets
    )

    # Seed Orders
    orders = [
        (1, 1, 1, 'completed'),
        (2, 2, 2, 'pending'),
        (3, 3, 1, 'shipped'),
    ]
    
    cursor.executemany(
        "INSERT INTO orders (user_id, product_id, quantity, status) VALUES (?, ?, ?, ?)",
        orders
    )

    conn.commit()
    conn.close()
    print(f"\nVulnerable lab database '{DB_NAME}' initialized successfully.")
    print("Database contains:")
    print(f"  - {len(users)} users (plaintext passwords)")
    print(f"  - {len(products)} products")
    print(f"  - {len(secrets)} secrets (hidden data)")
    print(f"  - {len(orders)} orders")
    print("\n⚠️  WARNING: This is a VULNERABLE lab for educational purposes only!")


if __name__ == '__main__':
    init_db()
