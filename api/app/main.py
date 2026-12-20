import os
from contextlib import asynccontextmanager
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Query
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from pydantic import BaseModel

Status = Literal["available", "dispatched", "offline"]

pool = ConnectionPool(
    os.environ["DATABASE_URL"],
    min_size=1,
    max_size=5,
    kwargs={"row_factory": dict_row},
    open=False,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    pool.open(wait=True, timeout=30)
    yield
    pool.close()


app = FastAPI(title="AmbuLink demo API", version="0.1.0", lifespan=lifespan)


class AmbulanceUpdate(BaseModel):
    status: Optional[Status] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


@app.get("/health")
def health():
    """Healthcheck: succeeds only if the API can reach PostgreSQL."""
    try:
        with pool.connection() as conn:
            conn.execute("SELECT 1")
    except Exception:
        raise HTTPException(status_code=503, detail="database unreachable")
    return {"status": "ok"}


@app.get("/ambulances")
def list_ambulances(city: Optional[str] = None, status: Optional[Status] = None,
                    limit: int = Query(100, ge=1, le=500)):
    sql = "SELECT * FROM ambulances WHERE (%s::text IS NULL OR city = %s) " \
          "AND (%s::text IS NULL OR status = %s) ORDER BY id LIMIT %s"
    with pool.connection() as conn:
        return conn.execute(sql, (city, city, status, status, limit)).fetchall()


@app.get("/ambulances/{ambulance_id}")
def get_ambulance(ambulance_id: int):
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM ambulances WHERE id = %s", (ambulance_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="ambulance not found")
    return row


@app.patch("/ambulances/{ambulance_id}")
def update_ambulance(ambulance_id: int, update: AmbulanceUpdate):
    fields = update.model_dump(exclude_none=True)
    if not fields:
        raise HTTPException(status_code=422, detail="nothing to update")
    assignments = ", ".join(f"{name} = %s" for name in fields)  # names come from the model, not from user input
    sql = f"UPDATE ambulances SET {assignments}, updated_at = now() WHERE id = %s RETURNING *"
    with pool.connection() as conn:
        row = conn.execute(sql, (*fields.values(), ambulance_id)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="ambulance not found")
    return row
