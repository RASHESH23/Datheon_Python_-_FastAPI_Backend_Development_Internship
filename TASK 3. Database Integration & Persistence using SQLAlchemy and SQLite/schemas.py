"""Pydantic schemas: what the API accepts as input and returns as output."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------------------------------------------------------------- notes ----

class NoteCreate(BaseModel):
    """Data needed to create a note."""

    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    owner_id: int = Field(..., ge=1)


class NoteUpdate(BaseModel):
    """Data needed to update a note. Every field is optional."""

    title: str | None = Field(None, min_length=1, max_length=200)
    content: str | None = Field(None, min_length=1)


class NoteResponse(BaseModel):
    """A note as returned by the API."""

    id: int
    title: str
    content: str
    owner_id: int

    # Lets FastAPI read the values straight from a SQLAlchemy model object.
    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------- users ----

class UserCreate(BaseModel):
    """Data needed to create a user."""

    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr


class UserResponse(BaseModel):
    """A user as returned by the API."""

    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class UserWithNotes(UserResponse):
    """A user together with all of their notes."""

    notes: list[NoteResponse] = []
