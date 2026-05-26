from pathlib import Path

from app.models import MessageCreate, MessageUpdate
from app.storage import create_message, delete_message, get_message, get_thread_root_id, list_messages, update_message


def test_storage_create_and_get(tmp_path: Path) -> None:
    path = tmp_path / "messages.json"
    create_message(MessageCreate(content="Hello", author="tester"), path=path)

    result = get_message(1, path=path)
    assert result is not None
    assert result.id == 1
    assert result.content == "Hello"
    assert result.author == "tester"


def test_list_messages_returns_sorted(tmp_path: Path) -> None:
    path = tmp_path / "messages.json"
    create_message(MessageCreate(content="A"), path=path)
    create_message(MessageCreate(content="B"), path=path)

    messages = list_messages(path=path)
    assert [message.id for message in messages] == [1, 2]


def test_update_message(tmp_path: Path) -> None:
    path = tmp_path / "messages.json"
    create_message(MessageCreate(content="Original"), path=path)

    updated = update_message(1, MessageUpdate(content="Changed"), path=path)
    assert updated is not None
    assert updated.content == "Changed"


def test_delete_message(tmp_path: Path) -> None:
    path = tmp_path / "messages.json"
    create_message(MessageCreate(content="Stay"), path=path)

    deleted = delete_message(1, path=path)
    assert deleted is True
    assert get_message(1, path=path) is None


def test_parent_id_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "messages.json"
    create_message(MessageCreate(content="Parent"), path=path)
    create_message(MessageCreate(content="Reply", parent_id=1), path=path)

    reply = get_message(2, path=path)
    assert reply is not None
    assert reply.parent_id == 1


def test_cascade_delete_removes_direct_reply(tmp_path: Path) -> None:
    path = tmp_path / "messages.json"
    create_message(MessageCreate(content="Parent"), path=path)
    create_message(MessageCreate(content="Child", parent_id=1), path=path)

    delete_message(1, path=path)

    assert get_message(1, path=path) is None
    assert get_message(2, path=path) is None


def test_cascade_delete_removes_deep_descendants(tmp_path: Path) -> None:
    path = tmp_path / "messages.json"
    create_message(MessageCreate(content="Root"), path=path)
    create_message(MessageCreate(content="Child", parent_id=1), path=path)
    create_message(MessageCreate(content="Grandchild", parent_id=2), path=path)

    delete_message(1, path=path)

    assert get_message(1, path=path) is None
    assert get_message(2, path=path) is None
    assert get_message(3, path=path) is None


def test_get_thread_root_id_top_level(tmp_path: Path) -> None:
    path = tmp_path / "messages.json"
    create_message(MessageCreate(content="Root"), path=path)

    assert get_thread_root_id(1, path=path) == 1


def test_get_thread_root_id_nested(tmp_path: Path) -> None:
    path = tmp_path / "messages.json"
    create_message(MessageCreate(content="Root"), path=path)
    create_message(MessageCreate(content="Child", parent_id=1), path=path)
    create_message(MessageCreate(content="Grandchild", parent_id=2), path=path)

    assert get_thread_root_id(3, path=path) == 1
