import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import List, Optional

from .models import Message, MessageCreate, MessageUpdate

DATA_PATH = Path("data/messages.json")
_LOCK = Lock()


def _resolve_path(path: Optional[Path] = None) -> Path:
    return path or DATA_PATH


def _ensure_storage(path: Optional[Path] = None) -> None:
    path = _resolve_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("[]", encoding="utf-8")


def _load_messages(path: Optional[Path] = None) -> List[Message]:
    path = _resolve_path(path)
    _ensure_storage(path)
    with path.open("r", encoding="utf-8") as handle:
        raw = json.load(handle)
    return [Message.model_validate(item) for item in raw]


def _save_messages(messages: List[Message], path: Optional[Path] = None) -> None:
    path = _resolve_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = []
    for message in messages:
        payload = message.model_dump()
        payload["created_at"] = message.created_at.isoformat()
        payload["updated_at"] = message.updated_at.isoformat()
        serialized.append(payload)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(serialized, handle, indent=2)


def list_messages(path: Optional[Path] = None) -> List[Message]:
    return sorted(_load_messages(path), key=lambda message: message.id)


def get_message(message_id: int, path: Optional[Path] = None) -> Optional[Message]:
    return next((message for message in _load_messages(path) if message.id == message_id), None)


def _next_id(messages: List[Message]) -> int:
    return max((message.id for message in messages), default=0) + 1


def create_message(message_create: MessageCreate, path: Optional[Path] = None) -> Message:
    with _LOCK:
        messages = _load_messages(path)
        now = datetime.now(timezone.utc)
        message = Message(
            id=_next_id(messages),
            content=message_create.content,
            author=message_create.author,
            created_at=now,
            updated_at=now,
        )
        messages.append(message)
        _save_messages(messages, path)
    return message


def update_message(message_id: int, message_update: MessageUpdate, path: Optional[Path] = None) -> Optional[Message]:
    with _LOCK:
        messages = _load_messages(path)
        for index, existing in enumerate(messages):
            if existing.id == message_id:
                updated = existing.model_copy(update={
                    "content": message_update.content or existing.content,
                    "updated_at": datetime.now(timezone.utc),
                })
                messages[index] = updated
                _save_messages(messages, path)
                return updated
    return None


def delete_message(message_id: int, path: Optional[Path] = None) -> bool:
    with _LOCK:
        messages = _load_messages(path)
        filtered = [message for message in messages if message.id != message_id]
        if len(filtered) == len(messages):
            return False
        _save_messages(filtered, path)
        return True
