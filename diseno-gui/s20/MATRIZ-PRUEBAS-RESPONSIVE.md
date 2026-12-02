# Matriz de pruebas responsive — AlojaRed

**Sesión:** 20
**Flujo:** CU-06 Buscar alojamientos y CU-07 Consultar alojamiento
**Entorno:** Chrome DevTools — modo dispositivo
**Fecha de comprobación:** 29 de noviembre de 2026

## 1. Pruebas de ancho y desbordamiento

| ID | Ancho CSS | Pantalla de referencia | Ancho del documento | Desbordamiento horizontal | Resultado |
|---|---:|---|---:|---|---|
| PR-01 | 320 px | Móvil pequeño | 320 px | No | Aprobado |
| PR-02 | 390 px | Móvil estándar | 390 px | No | Aprobado |
| PR-03 | 768 px | Tablet | 768 px | No | Aprobado |
| PR-04 | 1280 px | Escritorio | 1280 px | No | Aprobado |

## 2. Procedimiento de comprobación

En Chrome DevTools se configuró cada ancho y se ejecutó en la consola:

\`\`\`javascript
({
  anchoViewport: window.innerWidth,
  anchoDocumento: document.documentElement.scrollWidth,
  desbordamientoHorizontal:
    document.documentElement.scrollWidth > window.innerWidth
})
\`\`\`

## 3. Evidencias visuales

| Evidencia | Archivo |
|---|---|
| Inicio escritorio | escritorio-1280.png |
| Inicio móvil | movil-390.png |
| Inicio móvil pequeño | inicio-movil-320.png |
| Inicio tablet | inicio-tablet-768.png |
| Detalle móvil | detalle-movil-390.png |
| Detalle escritorio | detalle-escritorio-1280.png |

Ubicación: `diseno-gui/s20/capturas/`

## 4. Alcance y observaciones

- Las cuatro pruebas técnicas corresponden a la página de inicio `/`.
- Se obtuvieron capturas visuales de la pantalla de detalle `/alojamientos/1` en 390 y 1280 px.
- En la pantalla de detalle se comprobó el ancho de 390 px: documento de 390 px, sin desbordamiento horizontal.
- En la pantalla de detalle se comprobó el ancho de 1280 px: documento de 1280 px, sin desbordamiento horizontal.
- Las seis comprobaciones registradas no sustituyen las pruebas funcionales de todos los componentes.
