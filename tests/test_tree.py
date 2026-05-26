from datetime import datetime, timezone

from app.models import Message
from app.tree import build_tree


def _msg(id: int, parent_id=None) -> Message:
    now = datetime.now(timezone.utc)
    return Message(id=id, content=f"msg{id}", author="anon", parent_id=parent_id, created_at=now, updated_at=now)


def test_flat_list_all_roots():
    msgs = [_msg(1), _msg(2), _msg(3)]
    roots = build_tree(msgs)
    assert len(roots) == 3
    assert all(len(n.replies) == 0 for n in roots)


def test_single_parent_with_reply():
    msgs = [_msg(1), _msg(2, parent_id=1)]
    roots = build_tree(msgs)
    assert len(roots) == 1
    assert roots[0].message.id == 1
    assert len(roots[0].replies) == 1
    assert roots[0].replies[0].message.id == 2


def test_multi_level_nesting():
    msgs = [_msg(1), _msg(2, parent_id=1), _msg(3, parent_id=2)]
    roots = build_tree(msgs)
    assert len(roots) == 1
    assert roots[0].message.id == 1
    level2 = roots[0].replies
    assert len(level2) == 1
    assert level2[0].message.id == 2
    assert level2[0].replies[0].message.id == 3


def test_orphan_becomes_root():
    # parent_id=99 doesn't exist — should be treated as a root
    msgs = [_msg(1, parent_id=99)]
    roots = build_tree(msgs)
    assert len(roots) == 1
    assert roots[0].message.id == 1


def test_empty_list():
    assert build_tree([]) == []


def test_multiple_replies_to_same_parent():
    msgs = [_msg(1), _msg(2, parent_id=1), _msg(3, parent_id=1)]
    roots = build_tree(msgs)
    assert len(roots) == 1
    assert len(roots[0].replies) == 2
