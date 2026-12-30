import os
import math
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
    except psycopg.Error:
        raise HTTPException(503, "Database unavailable") from None


def count_run():
    # One row per UTC day. No user inputs, account identifiers or outputs.
    with database() as db:
        row = db.execute("""INSERT INTO requests_by_day(day,runs) VALUES ((now() at time zone 'UTC')::date,1)
            ON CONFLICT(day) DO UPDATE SET runs=requests_by_day.runs+1 RETURNING runs""").fetchone()
        return row[0]


@app.on_event("startup")
def schema():
    with database() as db:
        db.execute("SELECT pg_advisory_xact_lock(597012)")
        db.execute("CREATE TABLE IF NOT EXISTS requests_by_day(day date PRIMARY KEY,runs bigint NOT NULL)")


def currency(value):
    return f"₹{value:,.2f}"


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
    price = data.price * 100000
    deposit = price * data.down / 100
    principal = price - deposit
    rate = data.rate / 1200
    term = data.term * 12
    factor = -math.expm1(-term * math.log1p(rate))/rate if rate else term
    payment = principal / factor
    net = data.rent - data.cost - payment
    balance = principal
    for month in range(60):
        balance = max(0, balance * (1+rate)-payment)
    future = price * (1+data.growth/100)**5
    gain = future-balance-deposit+net*60
    return {"rows": [
        ("Listing per sq ft", currency(price/data.area)),
        ("Monthly EMI", currency(payment)),
        ("Monthly cash flow", currency(net)),
        ("Gross rental yield", f"{data.rent*1200/price:.2f}%"),
        ("Year 5 property value", currency(future)),
        ("Year 5 debt", currency(balance)),
        ("Net change after 5 years", currency(gain))
    ], "runs": count_run()}
