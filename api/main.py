import os
import json
import psycopg2
import redis
from fastapi import FastAPI
from pydantic import BaseModel
from prometheus_fastapi-instrumentator import Instrumentator

app = FastAPI(title="FinHealth Core Transaction API")
Instrumentator().instrument(app).expose(app)

DB_HOST = os.getenv("DB_HOST", "postgres-svc")
DB_NAME = os.getenv("DB_NAME", "finhealth")
DB_USER = os.getenv("DB_USER", "finadmin")
DB_PASS = os.getenv("DB_PASS", "StrongPass123!")
REDIS_HOST = os.getenv("REDIS_HOST", "redis-svc")

cache = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

def get_db():
    conn = psycopg2.connect(host=DB_HOST, dbname=DB_NAME, user=DB_USER, password=DB_PASS)
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id SERIAL PRIMARY KEY,
                customer VARCHAR(100),
                amount NUMERIC(10, 2)
            );
        """)
    conn.commit()
    return conn

class TxRequest(BaseModel):
    customer: str
    amount: float

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/transactions")
def create_transaction(tx: TxRequest):
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("INSERT INTO transactions (customer, amount) VALUES (%s, %s) RETURNING id;", (tx.customer, tx.amount))
        tx_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    cache.delete("all_transactions")
    return {"id": tx_id, "customer": tx.customer, "amount": tx.amount}

@app.get("/transactions")
def list_transactions():
    cached = cache.get("all_transactions")
    if cached:
        return {"source": "redis-cache", "data": json.loads(cached)}
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT id, customer, amount FROM transactions ORDER BY id DESC;")
        rows = [{"id": r[0], "customer": r[1], "amount": float(r[2])} for r in cur.fetchall()]
    conn.close()
    cache.setex("all_transactions", 60, json.dumps(rows))
    return {"source": "postgresql-db", "data": rows}
