"""Sales API (training version for Day 3).
Same endpoints as the Docker/Kubernetes days, but stores data in SQLite
so the tests run on any laptop without MySQL."""
import os
import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB_PATH = os.getenv("DB_PATH", "sales.db")

app = FastAPI(title="Sales API", version="1.0.0")


def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS sales(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product TEXT NOT NULL,
            qty INTEGER NOT NULL,
            price REAL NOT NULL,
            paid INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT (datetime('now')))""")


init_db()


class Sale(BaseModel):
    product: str
    qty: int
    price: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/sales", status_code=201)
def create_sale(s: Sale):
    with conn() as c:
        cur = c.execute("INSERT INTO sales(product, qty, price) VALUES (?,?,?)",
                        (s.product, s.qty, s.price))
        return {"id": cur.lastrowid, **s.model_dump()}


@app.get("/sales")
def list_sales():
    with conn() as c:
        rows = c.execute("SELECT id, product, qty, price, paid, created_at FROM sales ORDER BY id")
        return [dict(r) for r in rows]


@app.get("/sales/{sale_id}")
def get_sale(sale_id: int):
    with conn() as c:
        row = c.execute("SELECT id, product, qty, price, paid, created_at FROM sales WHERE id=?",
                        (sale_id,)).fetchone()
    if not row:
        raise HTTPException(404, "sale not found")
    return dict(row)
