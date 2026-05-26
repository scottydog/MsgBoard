# MsgBoard

A simple Python message board application built with FastAPI and Pydantic.

## Run locally

1. Install dependencies with uv:

```powershell
uv sync
```

2. Activate the virtual environment and start the app:

```powershell
.\.venv\Scripts\Activate.ps1
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

3. Open the API documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API

- `GET /` - health check
- `GET /messages` - list all messages
- `POST /messages` - create a message
- `GET /messages/{message_id}` - read a single message
- `PUT /messages/{message_id}` - update a message
- `DELETE /messages/{message_id}` - delete a message

## Testing

Run the test suite with:

```powershell
uv run pytest -q
```

## Notes

- Storage is currently file-based using `data/messages.json`.
- The initial implementation uses a single user model with no authentication.
