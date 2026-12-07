# Notes API

A small REST API for users and their notes, built with **FastAPI**, **SQLAlchemy** and **SQLite**.
Data is stored in a local file (`notes.db`), so it is still there after the server restarts.

## Project structure

| File | Purpose |
| --- | --- |
| `database.py` | Connects to SQLite, creates sessions, provides the `get_db` dependency |
| `models.py` | Database tables: `User` and `Note` (one user has many notes) |
| `schemas.py` | Pydantic models that validate requests and shape responses |
| `main.py` | The FastAPI app and all endpoints |
| `requirements.txt` | Python packages needed |
| `notes.db` | The SQLite database file (created automatically on first run) |

## Run it

Requires Python 3.10 or newer.

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Then open <http://127.0.0.1:8000/docs> for the interactive Swagger UI, where you can try every endpoint from the browser.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| `POST` | `/users/` | Create a user |
| `GET` | `/users/` | List all users |
| `GET` | `/users/{user_id}` | Get one user with all of their notes |
| `POST` | `/notes/` | Create a note for a user |
| `GET` | `/notes/` | List all notes (add `?owner_id=1` to filter) |
| `GET` | `/notes/{note_id}` | Get one note |
| `PUT` | `/notes/{note_id}` | Update a note (only the fields you send are changed) |
| `DELETE` | `/notes/{note_id}` | Delete a note |

## Example requests

Create a user:

```bash
curl -X POST http://127.0.0.1:8000/users/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Aarav", "email": "aarav@example.com"}'
```

Create a note for that user (use the `id` returned above):

```bash
curl -X POST http://127.0.0.1:8000/notes/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Shopping list", "content": "Milk, eggs, bread", "owner_id": 1}'
```

Update the note:

```bash
curl -X PUT http://127.0.0.1:8000/notes/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Groceries"}'
```

Delete the note:

```bash
curl -X DELETE http://127.0.0.1:8000/notes/1
```

## How it works

- **One-to-many relationship**: `Note.owner_id` is a foreign key that points to `User.id`. The `notes` and `owner` relationships in `models.py` let you move between a user and their notes in both directions.
- **Sessions through dependency injection**: every endpoint asks for a session with `db: Session = Depends(get_db)`. FastAPI runs `get_db`, hands the session to the endpoint and closes it when the request is done.
- **Validation**: Pydantic schemas check incoming data (for example a non-empty title and a valid email) and decide which fields are sent back. Invalid input gets a `422` response automatically.
- **Persistence**: `Base.metadata.create_all(bind=engine)` creates the tables once. After that, every change is committed to `notes.db`. Stopping and restarting the server does not delete anything.

To start with an empty database, stop the server and delete `notes.db`; it is recreated on the next start.
