"""Database connection, session factory and the model base class."""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# SQLite keeps the whole database in a single file (notes.db) in this folder.
# Because the data lives on disk, it survives server restarts.
SQLALCHEMY_DATABASE_URL = "sqlite:///./notes.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    # SQLite normally allows a connection to be used by one thread only.
    # FastAPI may handle different requests in different threads, so we turn
    # that safety check off and let SQLAlchemy manage the connections.
    connect_args={"check_same_thread": False},
)

# A factory that creates a new database session for each request.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Every database model (table) inherits from this class."""


def get_db():
    """Give a request its own database session and close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
