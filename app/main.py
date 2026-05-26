from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from .models import Message, MessageCreate, MessageUpdate
from .storage import (
    create_message,
    delete_message,
    get_message,
    get_thread_root_id,
    list_messages,
    update_message,
)
from .tree import MessageNode, build_tree

app = FastAPI(title="MsgBoard")

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

PAGE_SIZE = 50


# ---------------------------------------------------------------------------
# Health check (JSON)
# ---------------------------------------------------------------------------

@app.get("/api/health", response_model=dict)
def health() -> dict:
    return {"status": "ok", "service": "MsgBoard"}


# ---------------------------------------------------------------------------
# HTML routes
# ---------------------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
def feed(request: Request, page: int = 1) -> HTMLResponse:
    all_messages = list_messages()
    tree = build_tree(all_messages)
    # top-level nodes newest-first
    roots = sorted(tree, key=lambda n: n.message.created_at, reverse=True)
    total_roots = len(roots)
    total_pages = max(1, (total_roots + PAGE_SIZE - 1) // PAGE_SIZE)
    page = max(1, min(page, total_pages))
    start = (page - 1) * PAGE_SIZE
    page_roots = roots[start:start + PAGE_SIZE]
    return templates.TemplateResponse(
        request,
        "feed.html",
        {"roots": page_roots, "page": page, "total_pages": total_pages},
    )


@app.get("/thread/{message_id}", response_class=HTMLResponse)
def thread_detail(request: Request, message_id: int, reply_to: Optional[int] = None) -> HTMLResponse:
    message = get_message(message_id)
    if message is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    all_messages = list_messages()
    # build a subtree rooted at message_id
    subtree_ids = _collect_subtree_ids(message_id, all_messages)
    subtree = [m for m in all_messages if m.id in subtree_ids]
    nodes = build_tree(subtree)
    root_node = next((n for n in nodes if n.message.id == message_id), None)
    if root_node is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Thread not found")
    return templates.TemplateResponse(
        request,
        "thread.html",
        {"root_node": root_node, "reply_to": reply_to},
    )


@app.get("/new", response_class=HTMLResponse)
def new_message_form(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "new_message.html")


@app.post("/new")
def post_new_message(content: str = Form(...)) -> RedirectResponse:
    create_message(MessageCreate(content=content))
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/thread/{parent_id}/reply")
def post_reply(parent_id: int, content: str = Form(...)) -> RedirectResponse:
    parent = get_message(parent_id)
    if parent is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    create_message(MessageCreate(content=content, parent_id=parent_id))
    root_id = get_thread_root_id(parent_id)
    return RedirectResponse(url=f"/thread/{root_id}", status_code=status.HTTP_303_SEE_OTHER)


# ---------------------------------------------------------------------------
# JSON API (unchanged)
# ---------------------------------------------------------------------------

@app.get("/messages", response_model=List[Message])
def read_messages() -> List[Message]:
    return list_messages()


@app.post("/messages", response_model=Message, status_code=status.HTTP_201_CREATED)
def create_new_message(message_create: MessageCreate) -> Message:
    return create_message(message_create)


@app.get("/messages/{message_id}", response_model=Message)
def read_message(message_id: int) -> Message:
    message = get_message(message_id)
    if message is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    return message


@app.put("/messages/{message_id}", response_model=Message)
def update_existing_message(message_id: int, message_update: MessageUpdate) -> Message:
    message = update_message(message_id, message_update)
    if message is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    return message


@app.delete("/messages/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_message(message_id: int) -> None:
    deleted = delete_message(message_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _collect_subtree_ids(root_id: int, messages: List[Message], visited: Optional[set] = None) -> set:
    if visited is None:
        visited = {root_id}
    children = {m.id for m in messages if m.parent_id == root_id and m.id not in visited}
    visited |= children
    for child_id in children:
        _collect_subtree_ids(child_id, messages, visited)
    return visited
