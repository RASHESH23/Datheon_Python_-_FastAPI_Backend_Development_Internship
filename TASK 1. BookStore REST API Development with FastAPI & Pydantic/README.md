# BookStore REST API

A small asynchronous FastAPI example with Pydantic validation and interactive Swagger docs.

## Run locally

```bash
cd bookstore
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

Open **http://127.0.0.1:8000/docs** to try the endpoints. FastAPI also provides ReDoc at `/redoc`.

## Endpoints

- `GET /books` — list all books. Add `?search=word` to search titles and authors.
- `GET /books/{book_id}` — fetch one book.
- `POST /books` — create a book.
- `PUT /books/{book_id}` — replace a book's title, author, and price.
- `DELETE /books/{book_id}` — delete a book.

Example JSON for POST and PUT:

```json
{
  "title": "The Hobbit",
  "author": "J. R. R. Tolkien",
  "price": 12.99
}
```

IDs are assigned automatically. Prices must be greater than zero. The example stores books in memory, so data is cleared when the server restarts.
