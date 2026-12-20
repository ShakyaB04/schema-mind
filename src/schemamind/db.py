from __future__ import annotations
import sqlite3
from pathlib import Path
from time import monotonic
from typing import Any

def create_demo_database(path: str | Path) -> Path:
    """Create deterministic sample retail data for local development."""
    db_path = Path(path); db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists(): db_path.unlink()
    with sqlite3.connect(db_path) as con:
        con.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE customers(customer_id INTEGER PRIMARY KEY, customer_name TEXT NOT NULL, country TEXT NOT NULL, segment TEXT NOT NULL);
        CREATE TABLE products(product_id INTEGER PRIMARY KEY, product_name TEXT NOT NULL, category TEXT NOT NULL, unit_price REAL NOT NULL CHECK(unit_price>=0));
        CREATE TABLE orders(order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(customer_id), order_date TEXT NOT NULL, status TEXT NOT NULL);
        CREATE TABLE order_items(order_item_id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(order_id), product_id INTEGER NOT NULL REFERENCES products(product_id), quantity INTEGER NOT NULL CHECK(quantity>0), unit_price REAL NOT NULL CHECK(unit_price>=0));
        """)
        con.executemany("INSERT INTO customers VALUES (?,?,?,?)", [(1,"Aster Retail","United Kingdom","Business"),(2,"Northstar Goods","Germany","Business"),(3,"Mira Home","France","Consumer"),(4,"Greenfield Shop","United Kingdom","Consumer"),(5,"Harbour Stores","Italy","Business")])
        con.executemany("INSERT INTO products VALUES (?,?,?,?)", [(101,"Ceramic Mug","Home",8.5),(102,"Desk Lamp","Home",24.0),(103,"Notebook Set","Stationery",6.25),(104,"Canvas Tote","Accessories",12.0)])
        con.executemany("INSERT INTO orders VALUES (?,?,?,?)", [(1001,1,"2025-01-12","Completed"),(1002,2,"2025-01-18","Completed"),(1003,3,"2025-02-02","Completed"),(1004,1,"2025-02-20","Completed"),(1005,4,"2025-03-03","Completed"),(1006,5,"2025-03-16","Completed"),(1007,2,"2025-03-21","Completed")])
        con.executemany("INSERT INTO order_items VALUES (?,?,?,?,?)", [(1,1001,101,10,8.5),(2,1001,103,15,6.25),(3,1002,102,4,24.0),(4,1002,104,8,12.0),(5,1003,101,6,8.5),(6,1003,103,10,6.25),(7,1004,102,7,24.0),(8,1004,101,12,8.5),(9,1005,104,11,12.0),(10,1006,103,20,6.25),(11,1007,102,5,24.0),(12,1007,104,3,12.0)])
    return db_path

def open_readonly(path: str | Path) -> sqlite3.Connection:
    db_path = Path(path).resolve()
    if not db_path.exists(): raise FileNotFoundError(f"Database not found: {db_path}. Run scripts/init_demo_db.py first.")
    con = sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True, timeout=5.0)
    con.row_factory = sqlite3.Row; con.execute("PRAGMA query_only=ON"); con.execute("PRAGMA foreign_keys=ON")
    return con

def get_schema(con: sqlite3.Connection) -> dict[str, list[dict[str, Any]]]:
    schema = {}
    tables = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()
    for row in tables:
        table = row[0]; quoted = '"' + table.replace('"','""') + '"'
        cols = con.execute(f"PRAGMA table_info({quoted})").fetchall()
        fks = con.execute(f"PRAGMA foreign_key_list({quoted})").fetchall()
        refs = {fk[3]: f"{fk[2]}.{fk[4]}" for fk in fks}
        schema[table] = [{"name":c[1],"type":c[2],"not_null":bool(c[3]),"primary_key":bool(c[5]),"references":refs.get(c[1])} for c in cols]
    return schema

def run_readonly_query(con: sqlite3.Connection, sql: str, max_rows: int = 200, max_seconds: float = 3.0) -> list[dict[str, Any]]:
    """Execute validated SQL with row and approximate execution-time limits."""
    if not 1 <= max_rows <= 1000: raise ValueError("max_rows must be between 1 and 1000")
    if not 0 < max_seconds <= 30: raise ValueError("max_seconds must be greater than 0 and no more than 30")
    deadline = monotonic() + max_seconds
    con.set_progress_handler(lambda: 1 if monotonic() > deadline else 0, 1000)
    try:
        rows = con.execute(sql).fetchmany(max_rows + 1)
    except sqlite3.OperationalError as exc:
        if "interrupted" in str(exc).lower(): raise TimeoutError(f"Query exceeded {max_seconds:.1f}s execution budget.") from exc
        raise
    finally: con.set_progress_handler(None, 0)
    return [dict(row) for row in rows[:max_rows]]
