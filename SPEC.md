# Spec B — Portal de Convocatorias Públicas

> Versión: 1.0 · Autor: Hermes + Gabo · Fecha: 2026-06-25

---

## 1. Descripción del dominio

El **Portal de Convocatorias Públicas** es una aplicación web que permite a ciudadanos y
empresas consultar, explorar y guardar convocatorias públicas colombianas provenientes del
sistema SECOP (Sistema Electrónico de Contratación Pública), disponibles a través de la API
abierta de **datos.gov.co**.

El usuario puede registrarse, iniciar sesión, buscar convocatorias por término libre y
filtros, marcar favoritas (bookmarks) y guardar búsquedas frecuentes para consultarlas
después sin reescribirlas.

---

## 2. Alcance (IN SCOPE)

- Registro de usuarios (email + contraseña)
- Login con JWT (token bearer)
- Búsqueda de convocatorias en vivo desde datos.gov.co / SECOP II
- Paginación de resultados
- Filtros: entidad, modalidad, rango de fechas, valor estimado
- Bookmarks: guardar y eliminar convocatorias favoritas por usuario
- Búsquedas guardadas: guardar y listar búsquedas frecuentes por usuario
- Frontend funcional en Vanilla JS + HTML (sin build step)
- Backend REST en FastAPI + SQLite
- Dockerizado: Dockerfile + docker-compose.yml

## 3. Fuera de alcance (OUT OF SCOPE)

- Pagos o suscripciones
- Notificaciones push / emails
- Versión mobile nativa
- Administración de usuarios (panel admin)
- Scraping (todo vía API pública de datos.gov.co)

---

## 4. Entidades del dominio

| Entidad | Descripción |
|---------|-------------|
| `users` | Cuenta de usuario (email, password hash, timestamps) |
| `bookmarks` | Convocatoria favorita guardada por un usuario (process_id + metadata snapshot) |
| `saved_searches` | Búsqueda guardada por un usuario (término + filtros en JSON) |

---

## 5. Endpoints requeridos

### Auth
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/auth/register` | Crea usuario, devuelve JWT + user info |
| POST | `/api/auth/login` | Valida credenciales, devuelve JWT |

### Convocatorias (integración SECOP)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/convocatorias` | Busca en SECOP. Query params: `q`, `page`, `limit`, `entidad`, `modalidad`, `fecha_desde`, `fecha_hasta` |

### Bookmarks (protegido — bearer JWT)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/bookmarks` | Lista bookmarks del usuario autenticado |
| POST | `/api/bookmarks` | Guarda una convocatoria como bookmark |
| DELETE | `/api/bookmarks/{id}` | Elimina un bookmark |

### Búsquedas guardadas (protegido — bearer JWT)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/searches` | Lista búsquedas guardadas del usuario |
| POST | `/api/searches` | Guarda una búsqueda con nombre y filtros |
| DELETE | `/api/searches/{id}` | Elimina una búsqueda guardada |

### Utilidad
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/health` | `{"status": "ok"}` |

---

## 6. Integración datos.gov.co / SECOP II

- **Base URL:** `https://www.datos.gov.co/resource/p6dx-8zbt.json`
- **Protocolo:** Socrata Open Data API (SODA)
- **Autenticación:** ninguna requerida para lectura pública
- **Parámetros clave:** `$q` (full-text), `$limit`, `$offset`, `$where`
- Docs: https://dev.socrata.com/docs/queries/

El backend actúa como proxy enriquecido: recibe los parámetros del frontend, los traduce al
formato SODA, llama a datos.gov.co y devuelve los resultados normalizados al cliente.

---

## 7. Convenciones técnicas

- Contraseñas: hash con `bcrypt` (nunca almacenar en plano)
- JWT: firmado con `HS256`, expiración 24 horas
- Timestamps: UTC en todos los registros
- Montos: en centavos (integer) si se manejan valores monetarios
- IDs: enteros autoincrementales (SQLite)
- Errores: formato estándar `{"detail": "mensaje"}` (FastAPI default)

---

## 8. Criterios de aceptación

1. Un usuario nuevo puede registrarse y recibir un JWT funcional
2. Con el JWT puede guardar un bookmark y consultarlo luego
3. La búsqueda de convocatorias devuelve resultados reales de datos.gov.co
4. La app arranca con `docker compose up` sin configuración manual
5. El frontend permite completar el flujo: login → buscar → bookmarkear → ver mis bookmarks
