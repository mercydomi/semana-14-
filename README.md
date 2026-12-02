# Product Service

Repositorio: https://github.com/mercydomi/semana-14-

API de productos con Django REST Framework, PostgreSQL y Gunicorn. Los archivos Compose y de salud fueron implementados con asistencia automatizada; no se afirma autoría manual.

## Arquitectura prevista

```mermaid
flowchart LR
    Client[Cliente en Windows] -->|HTTP 8000| Web[Web: Django + Gunicorn]
    Web -->|red interna| DB[(PostgreSQL 15)]
    Migrate[Migración única] -->|bloqueo y migraciones| DB
    DB --> Volume[Volumen persistente]
```

La imagen usa dos etapas, dependencias instaladas en un entorno virtual y el usuario no-root `app`. PostgreSQL solo pertenece a la red interna, mientras web también se conecta a una red de entrada. La orden `python manage.py migrate_locked` serializa las migraciones mediante un bloqueo consultivo de PostgreSQL; todos los procesos que ejecuten migraciones deben utilizar dicha orden para respetar ese bloqueo.

## Requisitos

- Docker Desktop con motor Linux y Docker Compose.
- Python 3.12 para el entorno local existente; la imagen usa Python 3.11.

## Configuración local

El archivo `.env.example` describe las variables necesarias para PostgreSQL y Django. Para un nuevo entorno, copia ese archivo a `.env` y establece valores aleatorios propios para `DJANGO_SECRET_KEY` y `POSTGRES_PASSWORD`; no compartas ni subas `.env`. El archivo existente `.env` contiene valores locales generados para este entorno.

`DB_BACKEND=postgresql` selecciona PostgreSQL y requiere `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` y `POSTGRES_HOST`. Para desarrollo local sin PostgreSQL, `DB_BACKEND=sqlite` o su ausencia selecciona SQLite. `DJANGO_DEBUG`, `DJANGO_SECRET_KEY` y `DJANGO_ALLOWED_HOSTS` configuran Django; si `DEBUG` está desactivado, la clave es obligatoria.

Para las pruebas locales en PowerShell, desde la raíz:

```powershell
$env:DJANGO_DEBUG = 'true'
.\.venv\Scripts\python.exe manage.py test api -v 2
```

## Despliegue

Valida la sintaxis sin mostrar secretos y despliega:

```powershell
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose up -d --scale web=2
```

Las dos instancias publican puertos del rango 8000-8001 en localhost; consulta `docker compose ps` para ver su asignación. No uses `docker compose down -v` si necesitas conservar los datos. Si cambias la contraseña en `.env` después de crear el volumen, PostgreSQL no cambia automáticamente la contraseña almacenada.

## API

La colección está en `/api/products/` y el detalle en `/api/products/<id>/`. Admite GET, POST, PUT, PATCH y DELETE según corresponda. Campos: `name`, `price`, `stock` y `category`. Ejemplo:

```json
{"name":"Producto de ejemplo","price":"25.90","stock":10,"category":"General"}
```

`GET /health/` responde JSON con HTTP 200 cuando una consulta a PostgreSQL tiene éxito y HTTP 503 ante un error o un backend diferente. El Dockerfile comprueba periódicamente ese endpoint.

## Estado y seguridad

Verificado el 2 de diciembre de 2026: PostgreSQL 15.20, migraciones aplicadas, cuatro pruebas correctas sobre PostgreSQL, cinco productos persistentes después de reiniciar la base de datos y las dos instancias web, HTTP 200 con base activa y 503 durante su detención, y dos instancias accesibles en localhost. `docker stats` mostró aproximadamente 56 MiB por instancia web y 19 MiB para PostgreSQL en una instantánea. Son resultados locales, no garantías de rendimiento.

La configuración es de desarrollo: antes de un despliegue público deben revisarse HTTPS, cookies seguras, hosts permitidos, autenticación de la API y gestión de secretos. No expongas el contenido de `.env` ni la salida completa de `docker compose config`.
