"""Database tables: User and Note."""

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    """The users table. One user can own many notes."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)

    # One-to-many: one user has many notes.
    # "delete-orphan" removes a note from the table if it is removed from the list.
    notes = relationship(
        "Note",
        back_populates="owner",
        cascade="all, delete-orphan",
    )


class Note(Base):
    """The notes table. Every note belongs to exactly one user."""

    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)

    # Foreign key: links each note to the user who owns it.
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Many-to-one: many notes belong to one user.
    owner = relationship("User", back_populates="notes")
