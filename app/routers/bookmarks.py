"""routers/bookmarks.py — CRUD bookmarks (requiere JWT)."""
import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Bookmark, User
from app.schemas import BookmarkCreate, BookmarkOut
from app.auth import get_current_user

router = APIRouter(prefix="/api/bookmarks", tags=["bookmarks"])


@router.get("", response_model=list[BookmarkOut])
def list_bookmarks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(Bookmark).filter(Bookmark.user_id == current_user.id).all()


@router.post("", response_model=BookmarkOut, status_code=status.HTTP_201_CREATED)
def create_bookmark(
    body: BookmarkCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Prevent duplicate bookmark for same process
    existing = (
        db.query(Bookmark)
        .filter(Bookmark.user_id == current_user.id, Bookmark.process_id == body.process_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Esta convocatoria ya está en tus favoritos")
    bm = Bookmark(user_id=current_user.id, **body.model_dump())
    db.add(bm)
    db.commit()
    db.refresh(bm)
    return bm


@router.delete("/{bookmark_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bookmark(
    bookmark_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bm = db.query(Bookmark).filter(
        Bookmark.id == bookmark_id, Bookmark.user_id == current_user.id
    ).first()
    if not bm:
        raise HTTPException(status_code=404, detail="Bookmark no encontrado")
    db.delete(bm)
    db.commit()
