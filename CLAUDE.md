# CLAUDE.md — Portal de Convocatorias Públicas

> Contrato del agente para este subproyecto.
> Leer antes de tocar cualquier archivo.

---

## Contexto

Subproyecto del **Reto AI-First Fase 1 — Track DEV**.
Construimos el Portal de Convocatorias Públicas: auth + backend REST + DB + integración
live con datos.gov.co (SECOP II).

**Regla absoluta:** cero código manual. Todo código es generado por Hermes + LLM.

---

## Stack

| Capa | Tecnología |
|------|-----------|
| Backend | Python 3.11 + FastAPI |
| DB | SQLite (archivo `portal.db` en raíz del proyecto) |
| Auth | JWT con `python-jose` + `bcrypt` (directo, sin passlib) |
| HTTP cliente | `httpx` (llamadas a datos.gov.co) |
| Frontend | Vanilla JS + HTML (carpeta `static/`) |
| Contenedor | Docker + docker-compose |

---

## Estructura de carpetas

```
portal-convocatorias/
  app/
    __init__.py
    main.py           ← punto de entrada FastAPI
    database.py       ← conexión SQLite + init schema
    models.py         ← SQLAlchemy models (users, bookmarks, saved_searches)
    schemas.py        ← Pydantic schemas (request/response)
    auth.py           ← JWT utils + password hashing
    routers/
      auth.py         ← POST /api/auth/register, /login
      convocatorias.py← GET /api/convocatorias (proxy SECOP)
      bookmarks.py    ← CRUD bookmarks
      searches.py     ← CRUD saved_searches
  static/
    index.html        ← SPA frontend (Vanilla JS, sin build)
  migrations/         ← scripts SQL manuales si aplica
  CLAUDE.md           ← este archivo
  SPEC.md             ← spec del producto
  SOUL.md             ← log del proceso (actualizar cada día)
  README.md           ← cómo correr + arquitectura
  requirements.txt
  Dockerfile
  docker-compose.yml
  .gitignore
  portal.db           ← generado en runtime (no commitear)
```

---

## Entidades de base de datos

```sql
-- users
id INTEGER PK AUTOINCREMENT
email TEXT UNIQUE NOT NULL
password_hash TEXT NOT NULL
created_at TEXT NOT NULL  -- ISO 8601 UTC

-- bookmarks
id INTEGER PK AUTOINCREMENT
user_id INTEGER NOT NULL FK → users.id
process_id TEXT NOT NULL        -- ID de la convocatoria en SECOP
title TEXT
entity TEXT
amount_cents INTEGER
url TEXT
saved_at TEXT NOT NULL  -- ISO 8601 UTC

-- saved_searches
id INTEGER PK AUTOINCREMENT
user_id INTEGER NOT NULL FK → users.id
name TEXT NOT NULL
filters TEXT NOT NULL   -- JSON serializado (q, entidad, modalidad, fechas)
created_at TEXT NOT NULL  -- ISO 8601 UTC
```

---

## Integración SECOP / datos.gov.co

- **Dataset SECOP II:** `https://www.datos.gov.co/resource/p6dx-8zbt.json`
- **Sin API key** para lectura pública
- Protocolo: Socrata SODA — parámetros `$q`, `$limit`, `$offset`, `$where`
- El backend actúa como proxy: normaliza y reenvía los resultados
- Si datos.gov.co no responde, retornar 503 con `{"detail": "SECOP no disponible"}`

---

## Convenciones

- **Contraseñas:** bcrypt, nunca en plano, nunca en logs
- **JWT:** HS256, 24h expiración, header `Authorization: Bearer <token>`
- **Timestamps:** UTC, formato ISO 8601
- **Errores:** `{"detail": "mensaje"}` (FastAPI default)
- **IDs:** enteros autoincrementales
- **Rutas:** prefijo `/api/` para todo el backend

---

## Safe zones — NUNCA tocar

- `../../4-internal/` — directorio restringido
- `../gestor-inventario/` — SUT del track QA, no modificar
- `portal.db` no se commitea (está en `.gitignore`)
- Credenciales hardcoded: **prohibido**. Usar variables de entorno

---

## Variables de entorno

| Variable | Default | Descripción |
|----------|---------|-------------|
| `PORTAL_SIGN_VAL` | `changeme-dev-only-not-prod` | Llave JWT (cambiar en producción) |
| `DATABASE_URL` | `sqlite:///./portal.db` | URL de conexión DB |
| `SECOP_BASE_URL` | `https://www.datos.gov.co/resource/p6dx-8zbt.json` | Endpoint SECOP |

---

## Comandos clave

```bash
# Desarrollo local
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Docker
docker compose up --build

# App en: http://localhost:8000
# Docs API: http://localhost:8000/docs
```
