import sqlite3
import os

DB_PATH = "sample_db/ecommerce.db"

def create_database():
    os.makedirs("sample_db", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        city TEXT,
        state TEXT
    );

    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY,
        name TEXT,
        category TEXT,
        price REAL
    );

    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        order_date TEXT,
        status TEXT,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    );

    CREATE TABLE IF NOT EXISTS order_items (
        item_id INTEGER PRIMARY KEY,
        order_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    );
    """)

    cursor.executemany("INSERT OR IGNORE INTO customers VALUES (?,?,?,?,?)", [
        (1, "Rahul Sharma", "rahul@gmail.com", "Mumbai", "Maharashtra"),
        (2, "Priya Singh", "priya@gmail.com", "Delhi", "Delhi"),
        (3, "Amit Patel", "amit@gmail.com", "Ahmedabad", "Gujarat"),
        (4, "Sneha Rao", "sneha@gmail.com", "Bangalore", "Karnataka"),
        (5, "Vikram Nair", "vikram@gmail.com", "Kochi", "Kerala"),
    ])

    cursor.executemany("INSERT OR IGNORE INTO products VALUES (?,?,?,?)", [
        (1, "Laptop", "Electronics", 55000),
        (2, "Headphones", "Electronics", 3500),
        (3, "T-Shirt", "Clothing", 799),
        (4, "Running Shoes", "Footwear", 2999),
        (5, "Notebook", "Stationery", 150),
        (6, "Smartwatch", "Electronics", 12000),
    ])

    cursor.executemany("INSERT OR IGNORE INTO orders VALUES (?,?,?,?)", [
        (1, 1, "2024-01-15", "delivered"),
        (2, 2, "2024-02-10", "delivered"),
        (3, 3, "2024-03-05", "shipped"),
        (4, 1, "2024-03-20", "pending"),
        (5, 4, "2024-04-01", "delivered"),
        (6, 5, "2024-04-15", "cancelled"),
    ])

    cursor.executemany("INSERT OR IGNORE INTO order_items VALUES (?,?,?,?)", [
        (1, 1, 1, 1),
        (2, 1, 2, 2),
        (3, 2, 3, 3),
        (4, 3, 4, 1),
        (5, 4, 6, 1),
        (6, 5, 5, 5),
        (7, 6, 2, 1),
    ])

    conn.commit()
    conn.close()

def get_schema():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    schema = ""
    for (table_name,) in tables:
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        cols = ", ".join([f"{col[1]} ({col[2]})" for col in columns])
        schema += f"Table: {table_name}\nColumns: {cols}\n\n"

    conn.close()
    return schema

def run_query(sql):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(sql)
    columns = [desc[0] for desc in cursor.description]
    rows = cursor.fetchall()
    conn.close()
    return columns, rows

if __name__ == "__main__":
    create_database()