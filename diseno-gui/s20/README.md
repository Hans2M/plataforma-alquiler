# Sesión 20 — Diseño responsive de AlojaRed

## 1. Objetivo

Documentar y validar el diseño responsive del flujo:
- CU-06: Buscar alojamientos.
- CU-07: Consultar alojamiento.

## 2. Requisitos previos

- Docker Desktop en ejecución.
- Proyecto AlojaRed disponible localmente.
- Google Chrome.
- Chrome DevTools.

## 3. Ejecución del proyecto

Desde la raíz del repositorio, iniciar los servicios mediante el comando `docker compose up -d`.

Verificar el estado de los contenedores con `docker compose ps`.

Direcciones locales:
- Frontend: http://localhost:5173
- Backend: http://localhost:8000

## 4. Reproducción de las pruebas

1. Abrir http://localhost:5173.
2. Abrir Chrome DevTools con F12.
3. Activar el modo dispositivo.
4. Configurar los anchos de 320, 390, 768 y 1280 píxeles.
5. En cada ancho, abrir la consola y ejecutar la siguiente comprobación:

   `({ anchoViewport: window.innerWidth, anchoDocumento: document.documentElement.scrollWidth, desbordamientoHorizontal: document.documentElement.scrollWidth > window.innerWidth })`

6. Repetir la comprobación en la pantalla de detalle de un alojamiento.
7. Comparar los resultados con `MATRIZ-PRUEBAS-RESPONSIVE.md`.

## 5. Estructura de la entrega

- `ADR-020.md`: decisiones de diseño responsive.
- `MATRIZ-PRUEBAS-RESPONSIVE.md`: resultados de las pruebas.
- `MATRIZ-TRAZABILIDAD.md`: relación entre requisitos, pantallas y pruebas.
- `REVISION-PARES.md`: registro para la revisión por otro integrante.
- `capturas/`: evidencias visuales de las pantallas.

## 6. Consideraciones

- Las pruebas registradas comprueban el desbordamiento horizontal, no todas las funcionalidades.
- La revisión por pares debe completarse con información de un integrante real.
- Antes de compartir las capturas, verificar que no expongan datos personales de terceros.
