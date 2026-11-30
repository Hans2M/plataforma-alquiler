# Matriz de trazabilidad — AlojaRed

**Sesión:** 20
**Flujo:** CU-06 Buscar alojamientos y CU-07 Consultar alojamiento
**Fecha:** 29 de noviembre de 2026

| ID | Requisito o comportamiento | Pantalla o componente | Regla responsive | Evidencia o prueba |
|---|---|---|---|---|
| RT-01 | Buscar alojamientos mediante filtros | Inicio (`/`) | Buscador en dos columnas hasta 900 px y filtros avanzados desplegables hasta 650 px | Capturas de inicio y pruebas 320, 390, 768 y 1280 px |
| RT-02 | Mostrar resultados de búsqueda | Inicio y componente Tarjeta | Tres columnas en escritorio, dos hasta 900 px y una hasta 650 px | Capturas de inicio |
| RT-03 | Consultar información de un alojamiento | Detalle (`/alojamientos/:id`) | Dos columnas en escritorio y una hasta 900 px | Capturas de detalle a 390 y 1280 px |
| RT-04 | Mostrar información de contacto | Detalle y panel de contacto | Panel de contacto deja de ser fijo hasta 900 px; botones ocupan el ancho disponible hasta 650 px | Capturas de detalle y pruebas responsive |
| RT-05 | Adaptar la interfaz a móviles pequeños | Inicio y detalle | Ajustes específicos hasta 380 px | Captura de inicio a 320 px y prueba de desbordamiento |
| RT-06 | Adaptar la interfaz a tabletas | Inicio y detalle | Reorganización de cuadrículas y columnas hasta 900 px | Captura de inicio a 768 px y prueba de desbordamiento |

## Observaciones

- Las reglas responsive se identificaron en `frontend/recursos/estilos.css`.
- Las pruebas técnicas de desbordamiento están registradas en `MATRIZ-PRUEBAS-RESPONSIVE.md`.
- Las capturas se encuentran en `capturas/`.
- Esta matriz relaciona los comportamientos identificados; no sustituye las pruebas funcionales de cada requisito.
