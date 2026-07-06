"""models.py — SQLAlchemy ORM models."""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    created_at = Column(String, default=_now_utc, nullable=False)

    bookmarks = relationship("Bookmark", back_populates="user", cascade="all, delete")
    saved_searches = relationship("SavedSearch", back_populates="user", cascade="all, delete")


class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    process_id = Column(String, nullable=False)
    title = Column(String)
    entity = Column(String)
    amount_cents = Column(Integer)
    url = Column(String)
    saved_at = Column(String, default=_now_utc, nullable=False)

    user = relationship("User", back_populates="bookmarks")


class SavedSearch(Base):
    __tablename__ = "saved_searches"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    filters = Column(Text, nullable=False)  # JSON string
    created_at = Column(String, default=_now_utc, nullable=False)

    user = relationship("User", back_populates="saved_searches")
