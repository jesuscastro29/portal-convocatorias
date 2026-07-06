"""schemas.py — Pydantic request/response schemas."""
from typing import Optional
from pydantic import BaseModel, EmailStr


# ── Auth ──────────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str


# ── Bookmarks ─────────────────────────────────────────────────────────────────

class BookmarkCreate(BaseModel):
    process_id: str
    title: Optional[str] = None
    entity: Optional[str] = None
    amount_cents: Optional[int] = None
    url: Optional[str] = None


class BookmarkOut(BaseModel):
    id: int
    process_id: str
    title: Optional[str]
    entity: Optional[str]
    amount_cents: Optional[int]
    url: Optional[str]
    saved_at: str

    model_config = {"from_attributes": True}


# ── Saved Searches ────────────────────────────────────────────────────────────

class SavedSearchCreate(BaseModel):
    name: str
    filters: dict  # free-form filters dict, serialized to JSON


class SavedSearchOut(BaseModel):
    id: int
    name: str
    filters: str  # raw JSON string from DB
    created_at: str

    model_config = {"from_attributes": True}
