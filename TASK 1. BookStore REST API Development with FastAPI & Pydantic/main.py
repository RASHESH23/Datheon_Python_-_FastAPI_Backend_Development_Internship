from fastapi import FastAPI, HTTPException, Query, Response, status
from pydantic import BaseModel, Field

app = FastAPI(
    title="BookStore API",
    description="A beginner-friendly async REST API for managing books.",
    version="1.0.0",
)


class BookInput(BaseModel):
    """Fields required when adding or replacing a book."""

    title: str = Field(min_length=1, max_length=200, description="Book title")
    author: str = Field(min_length=1, max_length=100, description="Book author")
    price: float = Field(gt=0, description="Price must be greater than zero")


class Book(BookInput):
    """A book returned by the API."""

    id: int = Field(gt=0, description="Unique book ID")


# In-memory storage keeps this example simple. Data resets when the server restarts.
books: dict[int, Book] = {}
next_book_id = 1


@app.get("/", tags=["Info"])
async def home():
    return {"message": "Welcome to the BookStore API", "docs": "/docs"}


@app.get("/books", response_model=list[Book], tags=["Books"])
async def get_books(
    search: str | None = Query(
        default=None,
        description="Search titles and authors (case-insensitive)",
        min_length=1,
    ),
):
    """Return all books, or filter by a word in the title or author."""
    result = list(books.values())
    if search:
        term = search.casefold()
        result = [
            book for book in result
            if term in book.title.casefold() or term in book.author.casefold()
        ]
    return result


@app.get("/books/{book_id}", response_model=Book, tags=["Books"])
async def get_book(book_id: int):
    book = books.get(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.post(
    "/books",
    response_model=Book,
    status_code=status.HTTP_201_CREATED,
    tags=["Books"],
)
async def create_book(book_input: BookInput):
    global next_book_id
    book = Book(id=next_book_id, **book_input.model_dump())
    books[next_book_id] = book
    next_book_id += 1
    return book


@app.put("/books/{book_id}", response_model=Book, tags=["Books"])
async def update_book(book_id: int, book_input: BookInput):
    if book_id not in books:
        raise HTTPException(status_code=404, detail="Book not found")
    updated_book = Book(id=book_id, **book_input.model_dump())
    books[book_id] = updated_book
    return updated_book


@app.delete(
    "/books/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    tags=["Books"],
)
async def delete_book(book_id: int):
    if book_id not in books:
        raise HTTPException(status_code=404, detail="Book not found")
    del books[book_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
