import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "stockpilot.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_db():
    with get_connection() as con:
        con.execute("PRAGMA journal_mode = WAL")
        con.executescript("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                buying_price INTEGER NOT NULL CHECK (buying_price > 0),
                selling_price INTEGER NOT NULL CHECK (selling_price > 0),
                quantity INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                CHECK (buying_price <= selling_price)
            );

            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_amount INTEGER NOT NULL CHECK (total_amount >= 0),
                total_cost INTEGER NOT NULL CHECK (total_cost >= 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS sale_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL REFERENCES sales(id),
                product_id INTEGER NOT NULL REFERENCES products(id),
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                unit_price INTEGER NOT NULL CHECK (unit_price > 0),
                unit_cost INTEGER NOT NULL CHECK (unit_cost > 0)
            );

            CREATE TABLE IF NOT EXISTS stock_movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL REFERENCES products(id),
                movement_type TEXT NOT NULL CHECK (movement_type IN ('OPENING', 'SALE', 'RESTOCK', 'ADJUSTMENT')),
                quantity_change INTEGER NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)


def _validate_product(name, buying_price, selling_price, quantity):
    name = str(name).strip()
    if not name:
        raise ValueError("Product name cannot be empty.")
    if isinstance(buying_price, bool) or int(buying_price) != buying_price:
        raise ValueError("Buying price must be a whole number.")
    if isinstance(selling_price, bool) or int(selling_price) != selling_price:
        raise ValueError("Selling price must be a whole number.")
    if isinstance(quantity, bool) or int(quantity) != quantity:
        raise ValueError("Quantity must be a whole number.")
    if buying_price <= 0 or selling_price <= 0:
        raise ValueError("Prices must be greater than zero.")
    if buying_price > selling_price:
        raise ValueError("Buying price cannot exceed selling price.")
    if quantity < 0:
        raise ValueError("Quantity cannot be negative.")
    return name, int(buying_price), int(selling_price), int(quantity)


def add_product(name, buying_price, selling_price, quantity):
    name, buying_price, selling_price, quantity = _validate_product(
        name, buying_price, selling_price, quantity
    )
    with get_connection() as con:
        cursor = con.execute("""
            INSERT INTO products (name, buying_price, selling_price, quantity)
            VALUES (?, ?, ?, ?)
        """, (name, buying_price, selling_price, quantity))
        con.execute("""
            INSERT INTO stock_movements
            (product_id, movement_type, quantity_change, note)
            VALUES (?, 'OPENING', ?, 'Initial stock')
        """, (cursor.lastrowid, quantity))
        return cursor.lastrowid


def get_products():
    with get_connection() as con:
        return con.execute("SELECT * FROM products ORDER BY name").fetchall()


def search_products(query):
    query = str(query).strip()
    with get_connection() as con:
        return con.execute("""
            SELECT * FROM products
            WHERE name LIKE ? ORDER BY name
        """, (f"%{query}%",)).fetchall()


def get_product(product_id):
    with get_connection() as con:
        return con.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()


def update_product(product_id, name, buying_price, selling_price, quantity):
    name, buying_price, selling_price, quantity = _validate_product(
        name, buying_price, selling_price, quantity
    )
    with get_connection() as con:
        current = con.execute(
            "SELECT quantity FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        if current is None:
            raise ValueError("Product not found.")
        difference = quantity - current["quantity"]
        con.execute("""
            UPDATE products
            SET name=?, buying_price=?, selling_price=?, quantity=?,
                updated_at=CURRENT_TIMESTAMP
            WHERE id=?
        """, (name, buying_price, selling_price, quantity, product_id))
        if difference:
            con.execute("""
                INSERT INTO stock_movements
                (product_id, movement_type, quantity_change, note)
                VALUES (?, 'ADJUSTMENT', ?, 'Quantity changed during product update')
            """, (product_id, difference))


def delete_product(product_id):
    with get_connection() as con:
        used = con.execute(
            "SELECT COUNT(*) AS n FROM sale_items WHERE product_id=?",
            (product_id,)
        ).fetchone()["n"]
        if used:
            raise ValueError(
                "This product has sales history and cannot be deleted. "
                "You can set its quantity to zero instead."
            )
        con.execute("DELETE FROM stock_movements WHERE product_id=?", (product_id,))
        cursor = con.execute("DELETE FROM products WHERE id=?", (product_id,))
        if cursor.rowcount == 0:
            raise ValueError("Product not found.")


def restock_product(product_id, amount, note="Stock replenishment"):
    if isinstance(amount, bool) or int(amount) != amount or amount <= 0:
        raise ValueError("Restock quantity must be a positive whole number.")
    amount = int(amount)
    with get_connection() as con:
        product = con.execute(
            "SELECT id FROM products WHERE id=?", (product_id,)
        ).fetchone()
        if product is None:
            raise ValueError("Product not found.")
        con.execute(
            "UPDATE products SET quantity=quantity+?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (amount, product_id)
        )
        con.execute("""
            INSERT INTO stock_movements
            (product_id, movement_type, quantity_change, note)
            VALUES (?, 'RESTOCK', ?, ?)
        """, (product_id, amount, note))


def process_sale(product_id, amount):
    if isinstance(amount, bool) or int(amount) != amount or amount <= 0:
        raise ValueError("Sale quantity must be a positive whole number.")
    amount = int(amount)

    with get_connection() as con:
        # BEGIN IMMEDIATE prevents two simultaneous sales from overselling stock.
        con.execute("BEGIN IMMEDIATE")
        product = con.execute(
            "SELECT * FROM products WHERE id=?", (product_id,)
        ).fetchone()
        if product is None:
            raise ValueError("Product not found.")
        if product["quantity"] < amount:
            raise ValueError(
                f"Insufficient stock. Available quantity: {product['quantity']}."
            )

        total = product["selling_price"] * amount
        cost = product["buying_price"] * amount

        cursor = con.execute(
            "INSERT INTO sales (total_amount, total_cost) VALUES (?, ?)",
            (total, cost)
        )
        sale_id = cursor.lastrowid

        con.execute(
            "UPDATE products SET quantity=quantity-?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (amount, product_id)
        )
        con.execute("""
            INSERT INTO sale_items
            (sale_id, product_id, product_name, quantity, unit_price, unit_cost)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (sale_id, product_id, product["name"], amount,
              product["selling_price"], product["buying_price"]))
        con.execute("""
            INSERT INTO stock_movements
            (product_id, movement_type, quantity_change, note)
            VALUES (?, 'SALE', ?, ?)
        """, (product_id, -amount, f"Sale #{sale_id}"))
        return {
            "sale_id": sale_id,
            "product": product["name"],
            "quantity": amount,
            "total": total,
            "profit": total - cost,
            "remaining": product["quantity"] - amount
        }


def dashboard_stats(low_stock_threshold=5):
    with get_connection() as con:
        row = con.execute("""
            SELECT
                COUNT(*) AS product_types,
                COALESCE(SUM(quantity), 0) AS stock_units,
                COALESCE(SUM(buying_price * quantity), 0) AS inventory_cost,
                COALESCE(SUM(selling_price * quantity), 0) AS potential_sales,
                COALESCE(SUM(CASE WHEN quantity <= ? THEN 1 ELSE 0 END), 0) AS low_stock
            FROM products
        """, (low_stock_threshold,)).fetchone()
        return dict(row)


def recent_products(limit=8):
    with get_connection() as con:
        return con.execute("""
            SELECT name, selling_price, quantity
            FROM products ORDER BY updated_at DESC, id DESC LIMIT ?
        """, (limit,)).fetchall()


def low_stock_products(threshold=5):
    with get_connection() as con:
        return con.execute("""
            SELECT id, name, quantity FROM products
            WHERE quantity <= ? ORDER BY quantity, name
        """, (threshold,)).fetchall()


def recent_sales(limit=20):
    with get_connection() as con:
        return con.execute("""
            SELECT s.id, s.total_amount, s.total_cost, s.created_at,
                   GROUP_CONCAT(si.product_name || ' x' || si.quantity, ', ') AS items
            FROM sales s
            LEFT JOIN sale_items si ON si.sale_id = s.id
            GROUP BY s.id
            ORDER BY s.id DESC LIMIT ?
        """, (limit,)).fetchall()
