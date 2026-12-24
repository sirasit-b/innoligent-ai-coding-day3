"""Sales API (training version for Day 3).
Same endpoints as the Docker/Kubernetes days, but stores data in SQLite
so the tests run on any laptop without MySQL."""
import os
import sqlite3
from datetime import date
from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, ConfigDict, Field

DB_PATH = os.getenv("DB_PATH", "sales.db")

TAGS = [
    {"name": "Health", "description": "Check that the API is running."},
    {"name": "Sales", "description": "Create and read sales."},
    {"name": "Reports", "description": "Sales summaries."},
]

app = FastAPI(
    title="Sales API",
    version="1.0.0",
    description=(
        "Small Sales API used in the AI Coding Agents course.\n\n"
        "All times are stored in UTC. Reports group sales by Thai date (UTC+7)."
    ),
    openapi_tags=TAGS,
)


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


# ---------- Schemas (used for validation and for the OpenAPI docs) ----------

class Sale(BaseModel):
    """Data sent to create a sale."""
    model_config = ConfigDict(json_schema_extra={
        "examples": [{"product": "Sensor A", "qty": 2, "price": 1500.0}]})

    product: str = Field(description="Product name", examples=["Sensor A"])
    qty: int = Field(description="Number of items sold", examples=[2])
    price: float = Field(description="Price per item (THB)", examples=[1500.0])


class SaleCreated(Sale):
    """The sale that was just created."""
    model_config = ConfigDict(json_schema_extra={
        "examples": [{"id": 1, "product": "Sensor A", "qty": 2, "price": 1500.0}]})

    id: int = Field(description="ID of the new sale", examples=[1])


class SaleOut(SaleCreated):
    """A stored sale."""
    model_config = ConfigDict(json_schema_extra={
        "examples": [{"id": 1, "product": "Sensor A", "qty": 2, "price": 1500.0,
                      "paid": 0, "created_at": "2026-12-21 03:15:42"}]})

    paid: int = Field(description="1 if paid, 0 if not paid", examples=[0])
    created_at: str = Field(description="When the sale was created, UTC, "
                            "format YYYY-MM-DD HH:MM:SS",
                            examples=["2026-12-21 03:15:42"])


class DailySales(BaseModel):
    """Sales for one Thai date."""
    model_config = ConfigDict(json_schema_extra={
        "examples": [{"date": "2026-12-21", "orders": 3, "items": 7, "revenue": 10500.0}]})

    date: str = Field(description="Thai date (UTC+7), YYYY-MM-DD", examples=["2026-12-21"])
    orders: int = Field(description="Number of sales (paid and unpaid)", examples=[3])
    items: int = Field(description="Total qty", examples=[7])
    revenue: float = Field(description="Sum of qty x price, rounded to 2 decimals",
                           examples=[10500.0])


class HealthOut(BaseModel):
    status: str = Field(examples=["ok"])


class ErrorOut(BaseModel):
    detail: str


def error(description: str, detail: str) -> dict:
    return {"model": ErrorOut, "description": description,
            "content": {"application/json": {"example": {"detail": detail}}}}


# ---------- Endpoints ----------

@app.get("/health", tags=["Health"], response_model=HealthOut,
         summary="Health check",
         description="Returns `{\"status\": \"ok\"}` when the API is up. "
                     "Used by Docker/Kubernetes health probes.")
def health():
    return {"status": "ok"}


@app.post("/sales", status_code=201, tags=["Sales"], response_model=SaleCreated,
          summary="Create a sale",
          description="Saves a new sale. `paid` starts at 0 and `created_at` is set "
                      "by the server (UTC); neither can be sent in the body.",
          response_description="The new sale with its ID")
def create_sale(s: Sale):
    with conn() as c:
        cur = c.execute("INSERT INTO sales(product, qty, price) VALUES (?,?,?)",
                        (s.product, s.qty, s.price))
        return {"id": cur.lastrowid, **s.model_dump()}


@app.get("/sales", tags=["Sales"], response_model=list[SaleOut],
         summary="List sales",
         description="Returns every sale, ordered by ID (oldest first).",
         response_description="All sales")
def list_sales():
    with conn() as c:
        rows = c.execute("SELECT id, product, qty, price, paid, created_at FROM sales ORDER BY id")
        return [dict(r) for r in rows]


@app.get("/sales/{sale_id}", tags=["Sales"], response_model=SaleOut,
         summary="Get one sale",
         description="Returns the sale with this ID.",
         response_description="The sale",
         responses={404: error("No sale with this ID", "sale not found")})
def get_sale(sale_id: int = Path(description="Sale ID", examples=[1])):
    with conn() as c:
        row = c.execute("SELECT id, product, qty, price, paid, created_at FROM sales WHERE id=?",
                        (sale_id,)).fetchone()
    if not row:
        raise HTTPException(404, "sale not found")
    return dict(row)


@app.get("/reports/daily", tags=["Reports"], response_model=list[DailySales],
         summary="Daily sales report",
         description="Sales per day between `start` and `end` (inclusive), grouped by "
                     "Thai date (UTC+7). Counts every sale, paid or not. "
                     "Days with no sales are left out.",
         response_description="One row per Thai date that has sales, ordered by date",
         responses={400: error("start is after end", "start must be on or before end")})
def daily_report(
    start: date = Query(description="First Thai date, YYYY-MM-DD", examples=["2026-12-01"]),
    end: date = Query(description="Last Thai date, YYYY-MM-DD", examples=["2026-12-31"]),
):
    """Sales per day between start and end (inclusive), by Thai time (UTC+7).
    created_at is stored in UTC. Days with no sales are not returned."""
    if start > end:
        raise HTTPException(400, "start must be on or before end")
    with conn() as c:
        rows = c.execute("""
            SELECT date(created_at, '+7 hours') AS date,
                   COUNT(*) AS orders,
                   SUM(qty) AS items,
                   ROUND(SUM(qty * price), 2) AS revenue
            FROM sales
            WHERE date(created_at, '+7 hours') BETWEEN ? AND ?
            GROUP BY 1 ORDER BY 1""", (start.isoformat(), end.isoformat()))
        return [dict(r) for r in rows]
