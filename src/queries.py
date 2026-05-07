"""
SQL query helpers - load data from SQLite into DataFrames.
"""
import sqlite3
import pandas as pd

def get_connection(db_path: str = 'data/ecommerce.db') -> sqlite3.Connection:
    return sqlite3.connect(db_path)

def monthly_revenue(db_path: str = 'data/ecommerce.db') -> pd.DataFrame:
    conn = get_connection(db_path)
    df = pd.read_sql_query("SELECT strftime('%Y-%m', order_date) AS month, ROUND(SUM(revenue),2) AS total_revenue, ROUND(SUM(profit),2) AS total_profit, COUNT(*) AS order_count FROM orders GROUP BY month ORDER BY month", conn)
    conn.close()
    return df

def revenue_by_category(db_path: str = 'data/ecommerce.db') -> pd.DataFrame:
    conn = get_connection(db_path)
    df = pd.read_sql_query("SELECT p.category, ROUND(SUM(o.revenue),2) AS total_revenue, ROUND(SUM(o.profit),2) AS total_profit, COUNT(*) AS order_count FROM orders o JOIN products p ON o.product_id=p.product_id GROUP BY p.category ORDER BY total_revenue DESC", conn)
    conn.close()
    return df

def revenue_by_region(db_path: str = 'data/ecommerce.db') -> pd.DataFrame:
    conn = get_connection(db_path)
    df = pd.read_sql_query("SELECT c.region, ROUND(SUM(o.revenue),2) AS total_revenue, ROUND(SUM(o.profit),2) AS total_profit, COUNT(DISTINCT o.customer_id) AS unique_customers, COUNT(*) AS order_count FROM orders o JOIN customers c ON o.customer_id=c.customer_id GROUP BY c.region ORDER BY total_revenue DESC", conn)
    conn.close()
    return df

def customer_segments(db_path: str = 'data/ecommerce.db') -> pd.DataFrame:
    conn = get_connection(db_path)
    df = pd.read_sql_query("SELECT c.segment, COUNT(DISTINCT c.customer_id) AS customer_count, ROUND(SUM(o.revenue),2) AS total_revenue, ROUND(AVG(o.revenue),2) AS avg_order_value FROM customers c LEFT JOIN orders o ON c.customer_id=o.customer_id GROUP BY c.segment ORDER BY total_revenue DESC", conn)
    conn.close()
    return df

def top_products(db_path: str = 'data/ecommerce.db', limit: int = 10) -> pd.DataFrame:
    conn = get_connection(db_path)
    df = pd.read_sql_query(f"SELECT p.name, p.category, ROUND(SUM(o.revenue),2) AS total_revenue, ROUND(SUM(o.profit),2) AS total_profit, SUM(o.quantity) AS units_sold, ROUND(AVG(o.discount)*100,1) AS avg_discount_pct FROM orders o JOIN products p ON o.product_id=p.product_id GROUP BY p.product_id ORDER BY total_revenue DESC LIMIT {limit}", conn)
    conn.close()
    return df

def kpi_summary(db_path: str = 'data/ecommerce.db') -> dict:
    conn = get_connection(db_path)
    cur = conn.cursor()
    total_rev    = cur.execute('SELECT ROUND(SUM(revenue),2) FROM orders').fetchone()[0]
    total_profit = cur.execute('SELECT ROUND(SUM(profit),2) FROM orders').fetchone()[0]
    total_orders = cur.execute('SELECT COUNT(*) FROM orders').fetchone()[0]
    total_custs  = cur.execute('SELECT COUNT(DISTINCT customer_id) FROM orders').fetchone()[0]
    avg_order    = cur.execute('SELECT ROUND(AVG(revenue),2) FROM orders').fetchone()[0]
    margin       = round((total_profit / total_rev) * 100, 1) if total_rev else 0
    conn.close()
    return {'total_revenue': total_rev, 'total_profit': total_profit, 'total_orders': total_orders, 'unique_customers': total_custs, 'avg_order_value': avg_order, 'profit_margin': margin}
