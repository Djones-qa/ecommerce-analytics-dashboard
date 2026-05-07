import pytest, os, sys, sqlite3, math, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from generate_data import generate_database
from queries import monthly_revenue, revenue_by_category, revenue_by_region, customer_segments, top_products, kpi_summary

DB = "data/test_ecommerce.db"

@pytest.fixture(scope="module")
def db():
    generate_database(DB, n_orders=500)
    yield DB
    if os.path.exists(DB): os.remove(DB)

class TestDataGeneration:
    def test_database_created(self, db): assert os.path.exists(db)
    def test_orders_count(self, db):
        conn = sqlite3.connect(db); c = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]; conn.close(); assert c == 500
    def test_products_populated(self, db):
        conn = sqlite3.connect(db); c = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]; conn.close(); assert c > 0
    def test_customers_populated(self, db):
        conn = sqlite3.connect(db); c = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]; conn.close(); assert c == 800
    def test_no_null_revenue(self, db):
        conn = sqlite3.connect(db); n = conn.execute("SELECT COUNT(*) FROM orders WHERE revenue IS NULL").fetchone()[0]; conn.close(); assert n == 0
    def test_revenue_positive(self, db):
        conn = sqlite3.connect(db); n = conn.execute("SELECT COUNT(*) FROM orders WHERE revenue <= 0").fetchone()[0]; conn.close(); assert n == 0
    def test_valid_categories(self, db):
        valid = {"Electronics","Clothing","Home & Garden","Sports","Books","Beauty","Toys","Food"}
        conn = sqlite3.connect(db); cats = {r[0] for r in conn.execute("SELECT DISTINCT category FROM products").fetchall()}; conn.close(); assert cats.issubset(valid)
    def test_valid_regions(self, db):
        valid = {"North","South","East","West","Central"}
        conn = sqlite3.connect(db); regions = {r[0] for r in conn.execute("SELECT DISTINCT region FROM customers").fetchall()}; conn.close(); assert regions.issubset(valid)
    def test_valid_segments(self, db):
        valid = {"New","Returning","Loyal","At-Risk","Churned"}
        conn = sqlite3.connect(db); segs = {r[0] for r in conn.execute("SELECT DISTINCT segment FROM customers").fetchall()}; conn.close(); assert segs.issubset(valid)
    def test_discount_range(self, db):
        conn = sqlite3.connect(db); bad = conn.execute("SELECT COUNT(*) FROM orders WHERE discount < 0 OR discount > 1").fetchone()[0]; conn.close(); assert bad == 0
    def test_quantity_positive(self, db):
        conn = sqlite3.connect(db); bad = conn.execute("SELECT COUNT(*) FROM orders WHERE quantity <= 0").fetchone()[0]; conn.close(); assert bad == 0
    def test_foreign_keys_valid(self, db):
        conn = sqlite3.connect(db)
        op = conn.execute("SELECT COUNT(*) FROM orders o LEFT JOIN products p ON o.product_id=p.product_id WHERE p.product_id IS NULL").fetchone()[0]
        oc = conn.execute("SELECT COUNT(*) FROM orders o LEFT JOIN customers c ON o.customer_id=c.customer_id WHERE c.customer_id IS NULL").fetchone()[0]
        conn.close(); assert op == 0 and oc == 0
    def test_cost_less_than_price(self, db):
        conn = sqlite3.connect(db); bad = conn.execute("SELECT COUNT(*) FROM products WHERE cost_price >= base_price").fetchone()[0]; conn.close(); assert bad == 0
    def test_order_dates_in_range(self, db):
        conn = sqlite3.connect(db); bad = conn.execute("SELECT COUNT(*) FROM orders WHERE order_date < '2023-01-01' OR order_date > '2025-12-31'").fetchone()[0]; conn.close(); assert bad == 0
    def test_date_format_valid(self, db):
        conn = sqlite3.connect(db); dates = [r[0] for r in conn.execute("SELECT DISTINCT order_date FROM orders LIMIT 20").fetchall()]; conn.close()
        assert all(re.match(r"^\d{4}-\d{2}-\d{2}$", d) for d in dates)
    def test_tables_exist(self, db):
        conn = sqlite3.connect(db); tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type=\'table\'").fetchall()]; conn.close()
        assert "orders" in tables and "products" in tables and "customers" in tables

class TestQueries:
    def test_monthly_revenue_not_empty(self, db):
        df = monthly_revenue(db); assert not df.empty
    def test_monthly_revenue_columns(self, db):
        df = monthly_revenue(db); assert "month" in df.columns and "total_revenue" in df.columns
    def test_monthly_revenue_sorted(self, db):
        df = monthly_revenue(db); assert list(df["month"]) == sorted(df["month"].tolist())
    def test_monthly_revenue_positive(self, db):
        df = monthly_revenue(db); assert (df["total_revenue"] > 0).all()
    def test_category_count(self, db): assert len(revenue_by_category(db)) == 8
    def test_category_sorted(self, db):
        df = revenue_by_category(db); assert list(df["total_revenue"]) == sorted(df["total_revenue"].tolist(), reverse=True)
    def test_region_count(self, db): assert len(revenue_by_region(db)) == 5
    def test_region_has_customers(self, db):
        df = revenue_by_region(db); assert (df["unique_customers"] > 0).all()
    def test_segments_count(self, db): assert len(customer_segments(db)) == 5
    def test_segments_positive(self, db):
        df = customer_segments(db); assert (df["customer_count"] > 0).all()
    def test_top_products_default(self, db): assert len(top_products(db)) == 10
    def test_top_products_limit(self, db): assert len(top_products(db, limit=5)) == 5
    def test_top_products_sorted(self, db):
        df = top_products(db); assert list(df["total_revenue"]) == sorted(df["total_revenue"].tolist(), reverse=True)
    def test_top_products_category(self, db): assert top_products(db)["category"].notna().all()

class TestKPISummary:
    def test_keys_present(self, db):
        k = kpi_summary(db)
        for key in ["total_revenue","total_profit","total_orders","unique_customers","avg_order_value","profit_margin"]: assert key in k
    def test_revenue_positive(self, db): assert kpi_summary(db)["total_revenue"] > 0
    def test_orders_match_db(self, db):
        conn = sqlite3.connect(db); exp = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]; conn.close()
        assert kpi_summary(db)["total_orders"] == exp
    def test_margin_range(self, db):
        m = kpi_summary(db)["profit_margin"]; assert 0 < m < 100
    def test_avg_order_positive(self, db): assert kpi_summary(db)["avg_order_value"] > 0
    def test_customers_lte_orders(self, db):
        k = kpi_summary(db); assert k["unique_customers"] <= k["total_orders"]

class TestDataIntegrity:
    def test_monthly_sums_to_total(self, db):
        assert math.isclose(kpi_summary(db)["total_revenue"], monthly_revenue(db)["total_revenue"].sum(), rel_tol=0.01)
    def test_category_sums_to_total(self, db):
        assert math.isclose(kpi_summary(db)["total_revenue"], revenue_by_category(db)["total_revenue"].sum(), rel_tol=0.01)
    def test_region_sums_to_total(self, db):
        assert math.isclose(kpi_summary(db)["total_revenue"], revenue_by_region(db)["total_revenue"].sum(), rel_tol=0.01)
