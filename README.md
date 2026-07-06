# Portal de Convocatorias Públicas 🏛️

> **Track DEV — Reto AI-First Fase 1**
> Portal web para consultar, buscar y guardar convocatorias públicas colombianas desde **SECOP II** (datos.gov.co) en tiempo real.

---

## Stack

| Capa | Tecnología |
|------|-----------|
| **Backend** | Python 3.11 + FastAPI |
| **Base de datos** | SQLite (auto-creada al primer arranque) |
| **Autenticación** | JWT (HS256) + bcrypt |
| **Frontend** | Vanilla JS + HTML (sin build step) |
| **Integración** | datos.gov.co / SECOP II (SODA API) |
| **Contenedores** | Docker + docker-compose |

---

## Inicio rápido

```bash
# Con Docker (recomendado)
docker compose up --build

# Sin Docker
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Luego abre **http://localhost:8000** en tu navegador.

---

## Funcionalidades

| Funcionalidad | Descripción |
|---------------|-------------|
| **Registro / Login** | Crea cuenta con email + contraseña. JWT de 24h. |
| **Buscar convocatorias** | Búsqueda libre + filtros por entidad y rango de fechas. Resultados en vivo desde SECOP. |
| **Bookmarks** | Guarda convocatorias como favoritas. Lista y elimina. |
| **Búsquedas guardadas** | Guarda filtros de búsqueda con nombre personalizado. Aplica y consulta después. |

---

## API Endpoints

### Auth
| Método | Ruta | Auth | Descripción |
|--------|------|------|-------------|
| POST | `/api/auth/register` | ❌ | Crear cuenta → JWT |
| POST | `/api/auth/login` | ❌ | Iniciar sesión → JWT |

### Convocatorias (SECOP live)
| Método | Ruta | Auth | Descripción |
|--------|------|------|-------------|
| GET | `/api/convocatorias?q=...&page=...&limit=...&entidad=...&fecha_desde=...&fecha_hasta=...` | ❌ | Busca en datos.gov.co / SECOP II |

### Bookmarks (requiere JWT)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/bookmarks` | Lista favoritos del usuario |
| POST | `/api/bookmarks` | Guardar bookmark |
| DELETE | `/api/bookmarks/{id}` | Eliminar bookmark |

### Búsquedas guardadas (requiere JWT)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/searches` | Lista búsquedas guardadas |
| POST | `/api/searches` | Guardar búsqueda |
| DELETE | `/api/searches/{id}` | Eliminar búsqueda |

### Health
| GET | `/api/health` | ❌ | `{"status": "ok"}` |

Documentación interactiva en **http://localhost:8000/docs**.

---

## Arquitectura

```
                    Browser (Vanilla JS SPA)
                          │
                     HTTP REST
                          │
                    ┌─────┴─────┐
                    │  FastAPI  │
                    │ Backend   │
                    └─────┬─────┘
                          │
              ┌───────────┴───────────┐
              │                       │
         SQLite DB            datos.gov.co
     (usuarios, bookmarks,    (SECOP II API)
      búsquedas guardadas)     ─ consulta
                                pública sin
                                API key
```

### Flujo de autenticación

1. Usuario se registra → backend hashea contraseña con bcrypt → guarda en SQLite
2. Backend genera JWT (HS256, 24h expiración) firmado con llave del entorno
3. Cliente almacena token en `localStorage`
4. Peticiones protegidas incluyen `Authorization: Bearer <token>`

### Integración SECOP

El backend actúa como **proxy** hacia la API SODA de datos.gov.co:

- **Dataset:** `p6dx-8zbt` (SECOP II - Procesos de Contratación Pública)
- **Parámetros:** `$q` (full-text), `$limit`, `$offset`, `$where`
- **Sin API key** para lecturas públicas
- Timeout de 10s. Si el origen no responde → 503.

---

## Variables de entorno

| Variable | Default | Descripción |
|----------|---------|-------------|
| `PORTAL_SIGN_VAL` | `changeme-dev-only-not-prod` | Llave para firmar JWT |
| `PORTAL_TTL_H` | `24` | Horas de expiración del JWT |
| `DATABASE_URL` | `sqlite:///./portal.db` | URL de conexión a DB |
| `SECOP_BASE_URL` | `https://www.datos.gov.co/resource/p6dx-8zbt.json` | Endpoint SECOP |

---

## Demo (5-7 min)

1. Abrir `http://localhost:8000`
2. **Registrar** nuevo usuario (email + contraseña)
3. **Login** automático post-registro
4. **Buscar** "obra" en el buscador → resultados SECOP en vivo
5. **Guardar bookmark** en una convocatoria
6. Ir a "⭐ Mis favoritos" y ver el bookmark guardado
7. **Guardar búsqueda** con nombre personalizado
8. Ir a "💾 Mis búsquedas" y aplicar una búsqueda guardada

---

## Estructura del proyecto

```
portal-convocatorias/
  app/
    main.py            ← Punto de entrada FastAPI
    database.py        ← SQLAlchemy + SQLite + init
    models.py          ← User, Bookmark, SavedSearch
    schemas.py         ← Pydantic request/response
    auth.py            ← JWT encode/decode + bcrypt
    routers/
      auth.py          ← POST /api/auth/register, /login
      convocatorias.py ← GET /api/convocatorias (proxy SECOP)
      bookmarks.py     ← CRUD bookmarks
      searches.py      ← CRUD saved searches
  static/
    index.html         ← SPA frontend (Vanilla JS)
  CLAUDE.md            ← Contrato del agente
  SPEC.md              ← Spec del producto
  SOUL.md              ← Log del proceso
  README.md            ← Este archivo
  Dockerfile
  docker-compose.yml
  requirements.txt
```

---

## Notas

- No requiere API key para datos.gov.co
- La DB se crea automáticamente al primer arranque
- La app es **stateless** (la DB vive dentro del contenedor en Docker)
- Sin password recovery — crear nuevo usuario si se olvida
- Los montos mostrados varían según los datos publicados en SECOP II
