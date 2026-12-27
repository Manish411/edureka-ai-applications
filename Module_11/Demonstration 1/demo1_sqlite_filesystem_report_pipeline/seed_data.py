import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "data", "shopease.db")

PRODUCTS = [
    (1, "Wireless Mouse", "Electronics", 799.0, 120),
    (2, "USB-C Cable", "Electronics", 299.0, 400),
    (3, "Yoga Mat", "Fitness", 1199.0, 60),
    (4, "Water Bottle", "Fitness", 499.0, 200),
    (5, "Notebook", "Stationery", 149.0, 500),
    (6, "Desk Lamp", "Home", 1599.0, 45),
    (7, "Bluetooth Speaker", "Electronics", 2499.0, 30),
    (8, "Resistance Bands", "Fitness", 899.0, 80),
]

CUSTOMERS = [
    (1, "Asha", "Bengaluru"),
    (2, "Ravi", "Pune"),
    (3, "Meera", "Delhi"),
    (4, "Karan", "Mumbai"),
    (5, "Divya", "Bengaluru"),
]

# (id, customer_id, product_id, qty, order_date)
ORDERS = [
    (1, 1, 1, 2, "2026-07-01"),
    (2, 2, 3, 1, "2026-07-02"),
    (3, 1, 5, 10, "2026-07-03"),
    (4, 3, 6, 1, "2026-07-05"),
    (5, 4, 2, 5, "2026-07-06"),
    (6, 2, 4, 3, "2026-07-07"),
    (7, 3, 1, 1, "2026-07-10"),
    (8, 4, 3, 2, "2026-07-12"),
    (9, 5, 7, 1, "2026-07-14"),
    (10, 1, 8, 4, "2026-07-15"),
    (11, 5, 2, 6, "2026-07-18"),
    (12, 3, 4, 2, "2026-07-20"),
]


def seed() -> str:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL
        );
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL
        );
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(id),
            product_id INTEGER NOT NULL REFERENCES products(id),
            qty INTEGER NOT NULL,
            order_date TEXT NOT NULL
        );
        """
    )
    cur.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?)", PRODUCTS)
    cur.executemany("INSERT INTO customers VALUES (?, ?, ?)", CUSTOMERS)
    cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", ORDERS)
    conn.commit()
    conn.close()
    return DB_PATH


if __name__ == "__main__":
    path = seed()
    print(f"Seeded ShopEase database at: {path}")
    print(f"  products : {len(PRODUCTS)} rows")
    print(f"  customers: {len(CUSTOMERS)} rows")
    print(f"  orders   : {len(ORDERS)} rows")
