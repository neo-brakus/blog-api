from fastapi.testclient import TestClient
from sqlalchemy import inspect

from blog_api.main import app


def test_health(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_lifespan_creates_tables(engine, patched_engine):
    assert not inspect(engine).has_table("post")
    with TestClient(app):  # the `with` is what runs the lifespan
        assert inspect(engine).has_table("post")
