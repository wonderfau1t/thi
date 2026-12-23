from contextlib import asynccontextmanager, closing

import psycopg2
import redis
from fastapi import APIRouter, HTTPException, Request

router = APIRouter()


@asynccontextmanager
async def lifespan(app):
    if not (app.state.database_url and app.state.redis_url):
        app.state.cache = None
        yield
        return

    with closing(psycopg2.connect(app.state.database_url)) as conn:
        with conn, conn.cursor() as cur:
            cur.execute(
                "CREATE TABLE IF NOT EXISTS visits "
                "(id SERIAL PRIMARY KEY, created_at TIMESTAMP NOT NULL)"
            )

    with redis.from_url(app.state.redis_url) as cache:
        app.state.cache = cache
        yield


@router.get("/visits")
def visits(request: Request):
    cache = request.app.state.cache
    if cache is None:
        raise HTTPException(503, "Configure DATABASE_URL and REDIS_URL")

    cached = cache.get("visits_count")
    if cached is not None:
        return {"count": int(cached), "source": "cache"}

    with closing(psycopg2.connect(request.app.state.database_url)) as conn:
        with conn, conn.cursor() as cur:
            cur.execute("INSERT INTO visits (created_at) VALUES (NOW()) RETURNING id")
            new_id = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM visits")
            count = cur.fetchone()[0]

    cache.set("visits_count", count, ex=10)
    return {"count": count, "source": "db", "lastId": new_id}
