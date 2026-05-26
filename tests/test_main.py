from pathlib import Path
from fastapi.testclient import TestClient

from app.main import app
from app.storage import DATA_PATH

client = TestClient(app)


def test_root_health_check(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "MsgBoard"}


def test_create_and_read_message(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    create_response = client.post("/messages", json={"content": "Hello world", "author": "tester"})
    assert create_response.status_code == 201
    message = create_response.json()
    assert message["id"] == 1
    assert message["content"] == "Hello world"
    assert message["author"] == "tester"

    read_response = client.get(f"/messages/{message['id']}")
    assert read_response.status_code == 200
    assert read_response.json()["content"] == "Hello world"


def test_list_messages(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    client.post("/messages", json={"content": "First"})
    client.post("/messages", json={"content": "Second"})

    response = client.get("/messages")
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["content"] == "First"


def test_update_message(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    create_response = client.post("/messages", json={"content": "Original"})
    message_id = create_response.json()["id"]

    update_response = client.put(f"/messages/{message_id}", json={"content": "Updated"})
    assert update_response.status_code == 200
    assert update_response.json()["content"] == "Updated"


def test_delete_message(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    create_response = client.post("/messages", json={"content": "Delete me"})
    message_id = create_response.json()["id"]

    delete_response = client.delete(f"/messages/{message_id}")
    assert delete_response.status_code == 204
    assert client.get(f"/messages/{message_id}").status_code == 404
