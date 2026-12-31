import os
from pathlib import Path

import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

app = FastAPI(docs_url=None, redoc_url=None)
root = Path(__file__).resolve().parent


def database():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=10, prepare_threshold=None)


@app.get("/")
def index():
    return FileResponse(root / "index.html")


@app.get("/style.css")
def css():
    return FileResponse(root / "style.css")


@app.get("/app.js")
def script():
    return FileResponse(root / "app.js")


@app.get("/api/health")
def health():
    try:
        with database() as db:
            db.execute("SELECT 1 FROM requests_by_day LIMIT 1")
        return {"status": "ok", "database": "connected"}
    except (psycopg.Error, KeyError):
        raise HTTPException(503, "Database unavailable") from None


def count_run():
    # One row per UTC day. No user inputs, account identifiers or outputs.
    with database() as db:
        row = db.execute("""INSERT INTO requests_by_day(day,runs) VALUES ((now() at time zone 'UTC')::date,1)
            ON CONFLICT(day) DO UPDATE SET runs=requests_by_day.runs+1 RETURNING runs""").fetchone()
        return row[0]


@app.on_event("startup")
def schema():
    try:
        initialize_counter()
    except (psycopg.Error, KeyError):
        # Keep the service available to report a retryable outage.
        pass


def initialize_counter():
    with database() as db:
        db.execute("SELECT pg_advisory_xact_lock(597012)")
        db.execute("CREATE TABLE IF NOT EXISTS requests_by_day(day date PRIMARY KEY,runs bigint NOT NULL)")


def record_calculation():
    try:
        return count_run()
    except (psycopg.Error, KeyError):
        raise HTTPException(503, "Counter unavailable. Please retry.", headers={"Retry-After": "5"}) from None


def currency(value):
    return f"₹{value:,.2f}"


if __package__:
    from .finance import scenario
else:
    from finance import scenario


class Purchase(BaseModel):
    price: float = Field(ge=1, le=50000)
    area: int = Field(ge=100, le=1000000)
    down: float = Field(ge=1, le=100)
    term: int = Field(ge=5, le=40)
    rate: float = Field(ge=0, le=50)
    growth: float = Field(ge=-100, le=100)
    rent: int = Field(ge=0, le=10000000)
    cost: int = Field(ge=0, le=10000000)


@app.post("/api/calculate")
def calculate(data: Purchase):
    price, payment, net, balance, future, gain = scenario(
        price_lakh=data.price, down_percent=data.down, annual_percent=data.rate,
        term_months=data.term * 12, growth_percent=data.growth,
        monthly_rent_rupees=data.rent, monthly_cost_rupees=data.cost,
    )
    return {"rows": [
        ("Listing per sq ft", currency(price/data.area)),
        ("Monthly EMI", currency(payment)),
        ("Monthly cash flow", currency(net)),
        ("Gross rental yield", f"{data.rent*1200/price:.2f}%"),
        ("Year 5 property value", currency(future)),
        ("Year 5 debt", currency(balance)),
        ("Net change after 5 years", currency(gain))
    ], "runs": record_calculation()}
