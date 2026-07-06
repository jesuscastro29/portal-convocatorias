"""routers/convocatorias.py — Proxy hacia datos.gov.co / SECOP II."""
import os
from typing import Optional
import httpx
from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/api/convocatorias", tags=["convocatorias"])

SECOP_BASE_URL = os.getenv(
    "SECOP_BASE_URL",
    "https://www.datos.gov.co/resource/p6dx-8zbt.json",
)
DEFAULT_LIMIT = 20


@router.get("")
async def search_convocatorias(
    q: Optional[str] = Query(None, description="Término de búsqueda libre"),
    page: int = Query(1, ge=1),
    limit: int = Query(DEFAULT_LIMIT, ge=1, le=100),
    entidad: Optional[str] = Query(None),
    modalidad: Optional[str] = Query(None),
    fecha_desde: Optional[str] = Query(None, description="YYYY-MM-DD"),
    fecha_hasta: Optional[str] = Query(None, description="YYYY-MM-DD"),
):
    offset = (page - 1) * limit
    params: dict = {"$limit": limit, "$offset": offset}

    # Full-text search
    if q:
        params["$q"] = q

    # WHERE clause filters
    where_clauses = []
    if entidad:
        where_clauses.append(f"entidad_nombre='{entidad}'")
    if modalidad:
        where_clauses.append(f"modalidad_de_contratacion='{modalidad}'")
    if fecha_desde:
        where_clauses.append(f"fecha_de_publicacion_del_proceso>='{fecha_desde}T00:00:00'")
    if fecha_hasta:
        where_clauses.append(f"fecha_de_publicacion_del_proceso<='{fecha_hasta}T23:59:59'")
    if where_clauses:
        params["$where"] = " AND ".join(where_clauses)

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(SECOP_BASE_URL, params=params)
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="SECOP no disponible en este momento")

    return {
        "page": page,
        "limit": limit,
        "results": data,
        "count": len(data),
    }
