# Validaciones observadas

Fecha: 2 de diciembre de 2026. Estos resultados fueron observados en la sesión de trabajo; no son capturas de pantalla.

- `docker compose config --quiet`: sintaxis aceptada.
- `docker compose exec -T web python manage.py showmigrations api`: migración `0001_initial` aplicada.
- Se detuvo temporalmente `db` y una petición a `/health/` respondió HTTP 503. Se inició `db` de nuevo.
- Se reiniciaron las dos instancias web. La consulta ORM posterior informó backend `postgresql` y 5 productos, conservados después del reinicio de PostgreSQL.
- Dos instancias web respondieron HTTP 200 en `/health/`, en puertos locales 8000 y 8001.
- El contenedor PostgreSQL no publicó ningún puerto al host.
- La imagen `product-service:1.0` se ejecutó con UID 999 (`app`), Python 3.11.18 y `pip check` sin incompatibilidades.
- El historial local inicial contenía un commit; se revisaron sus rutas, los valores de las credenciales actuales y patrones comunes de tokens y claves privadas. No se encontraron coincidencias. Esta revisión no garantiza la detección de todos los tipos posibles de secreto.
