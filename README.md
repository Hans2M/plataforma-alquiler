# Plataforma Web de Gestión y Búsqueda de Alojamientos

Proyecto académico de **Diseño Detallado de Software — 2026-II**. La plataforma permite publicar alojamientos, buscar inmuebles y encontrar personas compatibles para compartir vivienda.

**Stack:** React + Vite · FastAPI + SQLAlchemy · PostgreSQL 17 · Docker Compose.

---

## Descripción

La aplicación centraliza la oferta y demanda de alojamientos en una sola plataforma. Los arrendadores publican sus inmuebles y los interesados pueden buscar por ubicación, precio, tipo y características. Además, los buscadores pueden crear un perfil de convivencia y recibir coincidencias según sus hábitos, preferencias y presupuesto.

El sistema se organiza en un **monolito modular en capas**: presentación → API → servicios → repositorios → modelos → PostgreSQL.

---

## Roles

- **Visitante:** consulta el catálogo público de alojamientos activos sin registrarse.
- **Buscador:** gestiona su perfil, busca alojamiento, recibe coincidencias de convivencia y solicita verificación de identidad.
- **Arrendador:** publica y administra sus inmuebles, imágenes y disponibilidad.
- **Administrador:** gestiona cuentas, revisiones de identidad y catálogos del sistema.

---

## Requisitos

- Docker Desktop con Docker Compose habilitado.
- No es necesario instalar Python, Node ni PostgreSQL en el equipo.

---

## Instalación

1. Crea un archivo `.env` en la raíz del proyecto (no debe subirse al repositorio):

   ```dotenv
   POSTGRES_DB=alquiler_db
   POSTGRES_USER=alquiler_app
   POSTGRES_PASSWORD=una_clave_fuerte
   SECRET_KEY=una_cadena_aleatoria_larga
   ```

   Opcionalmente se pueden ajustar `ACCESS_TOKEN_MINUTES` (60), `CORS_ORIGINS` (`http://localhost:5173`) y `MAX_UPLOAD_MB` (5).

2. Levanta los servicios:

   ```bash
   docker compose up --build -d
   docker compose ps
   ```

3. Accede a la aplicación:

   | Servicio | URL |
   |---|---|
   | Frontend | http://localhost:5173 |
   | Documentación de la API | http://localhost:8000/docs |
   | Estado del backend | http://localhost:8000/api/salud |

La base de datos se inicializa automáticamente en el primer arranque con el esquema `alquiler` y las migraciones incluidas.

---

## Primer administrador

El administrador se crea con un asistente interactivo:

```bash
docker compose exec backend python -m scripts.crear_admin
```

El asistente solicita correo, nombre y una contraseña de al menos 10 caracteres.

---

## Funcionalidades

- Búsqueda pública con filtros por texto, tipo, precio, fechas y ubicación (departamento, provincia y distrito).
- Publicación de alojamientos con imágenes, comodidades y disponibilidad.
- Perfil de convivencia con hábitos, preferencias y datos tipados.
- Coincidencias ordenadas por compatibilidad, filtrables por edad, género y distrito.
- Contacto con el arrendador por WhatsApp para usuarios buscadores.
- Verificación de identidad con documentos privados revisados por el administrador.
- Panel de administración con gestión de cuentas y catálogos editables.

---

## Base de datos

El esquema `alquiler` incluye las entidades del diseño académico y las mejoras posteriores:

- Usuarios, buscadores, arrendadores y perfiles de convivencia.
- Alojamientos, comodidades, imágenes y tipos de alojamiento.
- UBIGEO (departamentos, provincias y distritos).
- Verificaciones de identidad y registros de acceso.
- Catálogos de estados, hábitos y preferencias.

Los scripts de `sql/` son aditivos e idempotentes y se aplican automáticamente al crear un volumen nuevo.

---

## Detener la aplicación

```bash
docker compose down
```

> **Importante:** no uses `docker compose down -v`; elimina los volúmenes de base de datos y archivos.

---

## Alcance

Esta versión es una base funcional para el desarrollo del informe académico. No incluye pagos, reservas ni contratos digitales. Antes de un uso real se deben reforzar la seguridad, los respaldos, el despliegue con HTTPS y las políticas de privacidad.
