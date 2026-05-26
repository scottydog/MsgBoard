from fastapi import FastAPI, HTTPException, status
from typing import List

from .models import Message, MessageCreate, MessageUpdate
from .storage import create_message, delete_message, get_message, list_messages, update_message

app = FastAPI(title="MsgBoard")


@app.get("/", response_model=dict)
def root() -> dict:
    return {"status": "ok", "service": "MsgBoard"}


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
