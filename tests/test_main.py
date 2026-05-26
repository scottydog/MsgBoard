from pathlib import Path
from fastapi.testclient import TestClient

from app.main import app
from app.storage import DATA_PATH

client = TestClient(app, follow_redirects=False)


def test_health_check(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    response = client.get("/api/health")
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


# ---------------------------------------------------------------------------
# HTML route tests
# ---------------------------------------------------------------------------

def test_feed_returns_html(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_feed_shows_message_content(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    client.post("/messages", json={"content": "Hello from feed test"})

    response = client.get("/")
    assert response.status_code == 200
    assert "Hello from feed test" in response.text


def test_feed_truncates_long_content(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    long_content = "x" * 200
    client.post("/messages", json={"content": long_content})

    response = client.get("/")
    assert "x" * 101 not in response.text  # full content should not appear


def test_new_message_form_get(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    response = client.get("/new")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "<form" in response.text


def test_post_new_message_redirects_to_feed(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    response = client.post("/new", data={"content": "A new post"})
    assert response.status_code == 303
    assert response.headers["location"] == "/"


def test_thread_detail_returns_full_content(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    created = client.post("/messages", json={"content": "Full content here"})
    msg_id = created.json()["id"]

    response = client.get(f"/thread/{msg_id}")
    assert response.status_code == 200
    assert "Full content here" in response.text


def test_thread_detail_404_on_missing(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    response = client.get("/thread/999")
    assert response.status_code == 404


def test_post_reply_redirects_to_thread(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    created = client.post("/messages", json={"content": "Root message"})
    root_id = created.json()["id"]

    response = client.post(f"/thread/{root_id}/reply", data={"content": "My reply"})
    assert response.status_code == 303
    assert response.headers["location"] == f"/thread/{root_id}"


def test_post_reply_to_missing_message_returns_404(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "messages.json"
    monkeypatch.setattr("app.storage.DATA_PATH", target)

    response = client.post("/thread/999/reply", data={"content": "Orphan reply"})
    assert response.status_code == 404
