import pytest
from fastapi.testclient import TestClient
from testcontainers.community.postgres import PostgresContainer
from testcontainers.community.redis import RedisContainer

from app.main import create_app


@pytest.fixture()
def app_client():
    with PostgresContainer("postgres:16") as pg, RedisContainer("redis:7") as cache:
        database_url = pg.get_connection_url().replace("postgresql+psycopg2", "postgresql")
        redis_url = f"redis://{cache.get_container_host_ip()}:{cache.get_exposed_port(6379)}"
        with TestClient(create_app(database_url, redis_url)) as client:
            yield client
