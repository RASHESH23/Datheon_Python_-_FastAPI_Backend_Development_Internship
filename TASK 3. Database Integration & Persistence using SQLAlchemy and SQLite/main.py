"""Notes REST API built with FastAPI, SQLAlchemy and SQLite."""

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, engine, get_db

# Create the tables (users, notes) if they do not exist yet.
# Existing tables and data are left untouched, so restarts keep the data.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Notes API",
    description="A simple REST API for users and their notes, stored in SQLite.",
    version="1.0.0",
)


@app.get("/")
def root():
    """Welcome message with a link to the interactive documentation."""
    return {"message": "Notes API is running", "docs": "/docs"}


# ---------------------------------------------------------------- users ----

@app.post(
    "/users/",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Create a new user."""
    existing_user = (
        db.query(models.User).filter(models.User.email == user.email).first()
    )
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists",
        )

    db_user = models.User(name=user.name, email=user.email)
    db.add(db_user)       # stage the new row
    db.commit()           # save it to the database
    db.refresh(db_user)   # reload it so the generated id is available
    return db_user


@app.get("/users/", response_model=list[schemas.UserResponse])
def list_users(db: Session = Depends(get_db)):
    """Return all users."""
    return db.query(models.User).all()


@app.get("/users/{user_id}", response_model=schemas.UserWithNotes)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Return one user together with all of their notes."""
    db_user = db.get(models.User, user_id)
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return db_user


# ---------------------------------------------------------------- notes ----

@app.post(
    "/notes/",
    response_model=schemas.NoteResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_note(note: schemas.NoteCreate, db: Session = Depends(get_db)):
    """Create a note owned by an existing user."""
    owner = db.get(models.User, note.owner_id)
    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    db_note = models.Note(
        title=note.title,
        content=note.content,
        owner_id=note.owner_id,
    )
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note


@app.get("/notes/", response_model=list[schemas.NoteResponse])
def list_notes(owner_id: int | None = None, db: Session = Depends(get_db)):
    """Return all notes, optionally only those of one user (?owner_id=1)."""
    query = db.query(models.Note)
    if owner_id is not None:
        query = query.filter(models.Note.owner_id == owner_id)
    return query.all()


@app.get("/notes/{note_id}", response_model=schemas.NoteResponse)
def get_note(note_id: int, db: Session = Depends(get_db)):
    """Return a single note by its id."""
    db_note = db.get(models.Note, note_id)
    if db_note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found",
        )
    return db_note


@app.put("/notes/{note_id}", response_model=schemas.NoteResponse)
def update_note(note_id: int, note: schemas.NoteUpdate, db: Session = Depends(get_db)):
    """Update a note. Only the fields you send are changed."""
    db_note = db.get(models.Note, note_id)
    if db_note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found",
        )

    # exclude_unset=True ignores fields that were not sent in the request body.
    updates = note.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(db_note, field, value)

    db.commit()
    db.refresh(db_note)
    return db_note


@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    """Delete a note."""
    db_note = db.get(models.Note, note_id)
    if db_note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found",
        )

    db.delete(db_note)
    db.commit()
