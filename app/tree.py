from dataclasses import dataclass, field
from typing import List

from .models import Message


@dataclass
class MessageNode:
    message: Message
    replies: List["MessageNode"] = field(default_factory=list)


def build_tree(messages: List[Message]) -> List[MessageNode]:
    """Convert a flat list of Messages into a nested tree. Orphans (missing parent) become roots."""
    by_id = {m.id: MessageNode(message=m) for m in messages}
    roots: List[MessageNode] = []
    for message in messages:
        node = by_id[message.id]
        if message.parent_id is None or message.parent_id not in by_id:
            roots.append(node)
        else:
            by_id[message.parent_id].replies.append(node)
    return roots
