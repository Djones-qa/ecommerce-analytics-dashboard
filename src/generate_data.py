"""
Generate realistic synthetic e-commerce data and store in SQLite.
"""
import sqlite3
import random
import os
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

CATEGORIES = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books", "Beauty", "Toys", "Food"]
REGIONS = ["North", "South", "East", "West", "Central"]
PRODUCTS = {
    "Electronics":   ["Laptop Pro", "Wireless Earbuds", "Smart Watch", "Tablet", "Phone Case", "USB Hub", "Webcam", "Monitor"],
    "Clothing":      ["Running Shoes", "Denim Jacket", "Summer Dress", "Polo Shirt", "Yoga Pants", "Hoodie", "Sneakers", "Scarf"],
    "Home & Garden": ["Coffee Maker", "Air Purifier", "Desk Lamp", "Plant Pot", "Throw Pillow", "Candle Set", "Wall Clock", "Rug"],
    "Sports":        ["Yoga Mat", "Dumbbells", "Resistance Bands", "Water Bottle", "Gym Bag", "Jump Rope", "Foam Roller", "Knee Brace"],
    "Books":         ["Python Cookbook", "Data Science Guide", "Clean Code", "The Pragmatic Programmer", "Design Patterns", "Atomic Habits"],
    "Beauty":        ["Face Serum", "Moisturiser", "Lip Balm", "Eye Cream", "Sunscreen SPF50", "Shampoo", "Body Lotion", "Perfume"],
    "Toys":          ["LEGO Set", "Board Game", "Puzzle 1000pc", "RC Car", "Stuffed Bear", "Card Game", "Drone Mini", "Art Kit"],
    "Food":          ["Protein Powder", "Granola Bars", "Green Tea", "Olive Oil", "Honey Jar", "Nuts Mix", "Coffee Beans", "Oat Milk"],
}
BASE_PRICES = {
    "Electronics": (25, 1200), "Clothing": (15, 180), "Home & Garden": (10, 250),
    "Sports": (8, 150),        "Books": (8, 45),       "Beauty": (5, 90),
    "Toys": (10, 120),         "Food": (4, 60),
}
SEGMENTS = ["New", "Returning", "Loyal", "At-Risk", "Churned"]
SEGMENT_WEIGHTS = [0.25, 0.30, 0.20, 0.15, 0.10]

random.seed(42)
np.random.seed(42)


def generate_database(db_path: str = "data/ecommerce.db", n_orders: int = 5000) -> str:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # products
    cur.execute("DROP TABLE IF EXISTS products")
    cur.execute("""
        CREATE TABLE products (
            product_id   INTEGER PRIMARY KEY,
            name         TEXT NOT NULL,
            category     TEXT NOT NULL,
            base_price   REAL NOT NULL,
            cost_price   REAL NOT NULL
        )
    """)
    products = []
    pid = 1
    for cat, names in PRODUCTS.items():
        lo, hi = BASE_PRICES[cat]
        for name in names:
            price = round(random.uniform(lo, hi), 2)
            cost  = round(price * random.uniform(0.35, 0.60), 2)
            products.append((pid, name, cat, price, cost))
            pid += 1
    cur.executemany("INSERT INTO products VALUES (?,?,?,?,?)", products)

    # customers
    cur.execute("DROP TABLE IF EXISTS customers")
    cur.execute("""
        CREATE TABLE customers (
            customer_id  INTEGER PRIMARY KEY,
            region       TEXT NOT NULL,
            segment      TEXT NOT NULL,
            join_date    TEXT NOT NULL
        )
    """)
    n_customers = 800
    start = datetime(2023, 1, 1)
    customers_data = []
    for cid in range(1, n_customers + 1):
        region  = random.choice(REGIONS)
        segment = random.choices(SEGMENTS, weights=SEGMENT_WEIGHTS)[0]
        jdate   = start + timedelta(days=random.randint(0, 540))
        customers_data.append((cid, region, segment, jdate.strftime("%Y-%m-%d")))
    cur.executemany("INSERT INTO customers VALUES (?,?,?,?)", customers_data)

    # orders
    cur.execute("DROP TABLE IF EXISTS orders")
    cur.execute("""
        CREATE TABLE orders (
            order_id     INTEGER PRIMARY KEY,
            customer_id  INTEGER NOT NULL,
            product_id   INTEGER NOT NULL,
            order_date   TEXT NOT NULL,
            quantity     INTEGER NOT NULL,
            unit_price   REAL NOT NULL,
            discount     REAL NOT NULL,
            revenue      REAL NOT NULL,
            profit       REAL NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (product_id)  REFERENCES products(product_id)
        )
    """)
    orders = []
    end = datetime(2025, 12, 31)
    total_days = (end - start).days
    for oid in range(1, n_orders + 1):
        cid   = random.randint(1, n_customers)
        prod  = random.choice(products)
        pid_v, _, _, base_price, cost_price = prod
        odate = start + timedelta(days=random.randint(0, total_days))
        qty   = random.choices([1, 2, 3, 4, 5], weights=[50, 25, 12, 8, 5])[0]
        disc  = random.choices([0.0, 0.05, 0.10, 0.15, 0.20], weights=[50, 20, 15, 10, 5])[0]
        price = round(base_price * random.uniform(0.92, 1.08), 2)
        rev   = round(price * qty * (1 - disc), 2)
        profit = round((price - cost_price) * qty * (1 - disc), 2)
        orders.append((oid, cid, pid_v, odate.strftime("%Y-%m-%d"), qty, price, disc, rev, profit))
    cur.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?)", orders)

    conn.commit()
    conn.close()
    return db_path


if __name__ == "__main__":
    path = generate_database()
    print(f"Database generated: {path}")