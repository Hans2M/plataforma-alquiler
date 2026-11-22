# Plataforma Web de Gestión y Búsqueda de Alojamientos

Proyecto académico de **Diseño Detallado de Software — 2026-II**. Es una demo funcional para buscar alojamientos, publicar inmuebles y encontrar compañeros de vivienda. No es un producto listo para producción.

**Stack:** React + Vite · FastAPI + SQLAlchemy · PostgreSQL 17 · Docker Compose.

---

## ¿Qué hace la plataforma?

- **Visitante:** busca y consulta alojamientos activos sin registrarse.
- **Buscador:** crea su perfil, recibe coincidencias de convivencia y solicita verificación de identidad.
- **Arrendador:** publica y administra sus alojamientos con fotos y comodidades.
- **Administrador:** gestiona cuentas, revisiones de identidad y catálogos del sistema.

---

## Requisitos

- Docker Desktop con Docker Compose.
- No hace falta instalar Python, Node ni PostgreSQL.

---

## Instalación

1. Crea un archivo `.env` en la raíz (no lo subas a Git):

   ```dotenv
   POSTGRES_DB=alquiler_db
   POSTGRES_USER=alquiler_app
   POSTGRES_PASSWORD=una_clave_fuerte
   SECRET_KEY=una_cadena_aleatoria_larga
   ```

2. Levanta los servicios:

   ```bash
   docker compose up --build -d
   docker compose ps
   ```

3. Abre las aplicaciones:

   | Servicio | URL |
   |---|---|
   | Frontend | http://localhost:5173 |
   | API (Swagger) | http://localhost:8000/docs |
   | Salud del backend | http://localhost:8000/api/salud |

La base de datos se crea sola la primera vez, con el esquema `alquiler` y las migraciones incluidas.

---

## Cuentas de demostración

Carga los datos de ejemplo (idempotente):

```bash
docker compose exec backend python -m scripts.crear_demo
```

| Cuenta | Correo | Contraseña |
|---|---|---|
| Arrendador | `arrendador.demo@example.com` | `DemoSegura123` |
| Buscador | `buscador.demo@example.com` | `DemoSegura123` |
| Compañero 1 | `companero1.demo@example.com` | `DemoSegura123` |
| Compañero 2 | `companero2.demo@example.com` | `DemoSegura123` |

Para crear un administrador, ejecuta el asistente:

```bash
docker compose exec backend python -m scripts.crear_admin
```

---

## Funciones principales

- Búsqueda pública con filtros por texto, tipo, precio, fechas y ubicación (departamento, provincia y distrito).
- Publicación de alojamientos con imágenes, comodidades y disponibilidad.
- Perfil de convivencia con hábitos, preferencias y datos tipados.
- Coincidencias ordenadas por compatibilidad, filtrables por edad, género y distrito.
- Contacto con el arrendador por WhatsApp solo para usuarios buscadores.
- Verificación de identidad con documentos privados revisados por el administrador.
- Panel de administración con gestión de cuentas y catálogos editables.

---

## Detener la aplicación

```bash
docker compose down
```

> **No uses `docker compose down -v`**: elimina la base de datos y los archivos subidos.

---

## Nota

Este repositorio es una base académica de demostración. Antes de usar datos reales se deben reforzar seguridad, respaldos, HTTPS, políticas de privacidad y pruebas de carga.
