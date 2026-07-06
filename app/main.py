"""main.py — Punto de entrada FastAPI."""
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import init_db
from app.routers import auth, convocatorias, bookmarks, searches

app = FastAPI(
    title="Portal de Convocatorias Públicas",
    version="1.0.0",
    description="API para buscar y gestionar convocatorias públicas colombianas (SECOP II)",
)

# Inicializar DB al arrancar
@app.on_event("startup")
def on_startup():
    init_db()

# Registrar routers
app.include_router(auth.router)
app.include_router(convocatorias.router)
app.include_router(bookmarks.router)
app.include_router(searches.router)

# Health check
@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok"}

# Servir frontend estático
static_dir = os.path.join(os.path.dirname(__file__), "..", "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", include_in_schema=False)
def root():
    return FileResponse(os.path.join(static_dir, "index.html"))
