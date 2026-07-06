"""routers/searches.py — CRUD búsquedas guardadas (requiere JWT)."""
import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import SavedSearch, User
from app.schemas import SavedSearchCreate, SavedSearchOut
from app.auth import get_current_user

router = APIRouter(prefix="/api/searches", tags=["searches"])


@router.get("", response_model=list[SavedSearchOut])
def list_searches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(SavedSearch).filter(SavedSearch.user_id == current_user.id).all()


@router.post("", response_model=SavedSearchOut, status_code=status.HTTP_201_CREATED)
def create_search(
    body: SavedSearchCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ss = SavedSearch(
        user_id=current_user.id,
        name=body.name,
        filters=json.dumps(body.filters, ensure_ascii=False),
    )
    db.add(ss)
    db.commit()
    db.refresh(ss)
    return ss


@router.delete("/{search_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_search(
    search_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ss = db.query(SavedSearch).filter(
        SavedSearch.id == search_id, SavedSearch.user_id == current_user.id
    ).first()
    if not ss:
        raise HTTPException(status_code=404, detail="Búsqueda no encontrada")
    db.delete(ss)
    db.commit()
