from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.orm import Session

from app import create_app


def test_item_crud_and_soft_delete():
    with TestClient(create_app()) as client:
        created = client.post("/api/v1/demo/item/create", json={"title": "hello", "content": "world"})
        assert created.status_code == 200
        body = created.json()
        assert body["success"] is True
        assert body["data"]["created_time"].endswith("+00:00")
        item_id = body["data"]["id"]

        listed = client.get("/api/v1/demo/item/list")
        assert listed.json()["data"]["total"] == 1

        missing = client.get("/api/v1/demo/item/detail/99999")
        assert missing.status_code == 404
        assert missing.json()["success"] is False

        deleted = client.delete(f"/api/v1/demo/item/delete/{item_id}")
        assert deleted.status_code == 200
        assert client.get(f"/api/v1/demo/item/detail/{item_id}").status_code == 404
        assert client.get("/api/v1/demo/item/list").json()["data"]["total"] == 0


def test_health():
    with TestClient(create_app()) as client:
        assert client.get("/health").json() == {"status": "ok"}


def test_health_when_database_is_down(monkeypatch):
    from app.core.database import async_engine

    class Down:
        def connect(self):
            raise RuntimeError("db down")

        async def dispose(self):
            await async_engine.dispose()

    with TestClient(create_app(), raise_server_exceptions=False) as client:
        monkeypatch.setattr("app.async_engine", Down())
        response = client.get("/health")
        assert response.status_code == 503
        assert response.json()["status"] == "error"


def test_partial_update_keeps_content():
    with TestClient(create_app()) as client:
        created = client.post("/api/v1/demo/item/create", json={"title": "hello", "content": "world"})
        item_id = created.json()["data"]["id"]
        updated = client.put(f"/api/v1/demo/item/update/{item_id}", json={"title": "renamed"})
        assert updated.status_code == 200
        assert updated.json()["data"]["title"] == "renamed"
        assert updated.json()["data"]["content"] == "world"


def test_rejected_input():
    with TestClient(create_app()) as client:
        missing = client.post("/api/v1/demo/item/create", json={})
        assert missing.status_code == 422
        assert missing.json()["msg"] == "请求参数验证失败"

        created = client.post("/api/v1/demo/item/create", json={"title": "hello", "content": "world"})
        item_id = created.json()["data"]["id"]
        rejected = client.put(f"/api/v1/demo/item/update/{item_id}", json={"title": None})
        assert rejected.status_code == 422
        assert client.get(f"/api/v1/demo/item/detail/{item_id}").json()["data"]["title"] == "hello"

        assert client.get("/api/v1/demo/item/list", params={"page_no": 10_001}).status_code == 422
        too_long = client.post("/api/v1/demo/item/create", json={"title": "t", "content": "x" * 20_001})
        assert too_long.status_code == 422


def test_failed_commit_is_not_success():
    armed = True

    def boom(session: Session) -> None:
        nonlocal armed
        if not armed:
            return
        armed = False
        raise RuntimeError("commit exploded")

    event.listen(Session, "before_commit", boom)
    try:
        with TestClient(create_app(), raise_server_exceptions=False) as client:
            created = client.post("/api/v1/demo/item/create", json={"title": "hello", "content": "world"})
            assert created.status_code >= 500
            listed = client.get("/api/v1/demo/item/list")
            assert listed.status_code == 200
            assert listed.json()["data"]["total"] == 0
    finally:
        event.remove(Session, "before_commit", boom)
