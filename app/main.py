import os

from fastapi import FastAPI

from app.visits import lifespan, router


def create_app(database_url=None, redis_url=None):
    app = FastAPI(lifespan=lifespan)
    app.state.database_url = database_url or os.getenv("DATABASE_URL")
    app.state.redis_url = redis_url or os.getenv("REDIS_URL")
    app.include_router(router)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app


app = create_app()
