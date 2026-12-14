from fastapi.testclient import TestClient

from app import create_app


def test_item_crud_and_soft_delete():
    with TestClient(create_app()) as client:
        created = client.post("/api/v1/demo/item/create", json={"title": "hello", "content": "world"})
        assert created.status_code == 200
        body = created.json()
        assert body["success"] is True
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
