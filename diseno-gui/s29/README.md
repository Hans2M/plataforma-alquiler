# Sesión 29 – Mesa de Atención de Incidencias TI

**Curso:** Diseño Detallado de Software
**Unidad:** IV – Diseño de aplicación
**Tecnología:** Java 17
**Caso académico:** Registro de incidencias TI

## 1. Objetivo

Implementar y documentar un caso de uso para registrar incidencias TI mediante una arquitectura organizada por responsabilidades, contratos explícitos, DTO, validaciones y trazabilidad.

La demostración utiliza persistencia en memoria. No constituye un servidor HTTP desplegado ni una aplicación institucional.

## 2. Estructura de paquetes

- App.java: punto de entrada.
- application: lógica del caso de uso y validaciones.
- application/port: contratos de repositorio e identificadores.
- domain: entidad Incidencia y categoría.
- infrastructure: adaptadores en memoria.
- presentation: controlador y DTO de entrada, salida y error.
- shared: configuración de la aplicación.
- src/test: pruebas automatizadas.

## 3. Responsabilidades

| Paquete | Responsabilidad |
|---|---|
| domain | Entidad Incidencia y categorías permitidas. |
| application | Orquestar el registro y aplicar reglas de negocio. |
| application.port | Definir contratos de persistencia e identificadores. |
| infrastructure | Implementar los adaptadores en memoria. |
| presentation | Recibir solicitudes e intercambiar DTO. |
| shared | Validar y proporcionar configuración. |

El dominio no depende de presentación ni infraestructura. La aplicación utiliza contratos y no depende de una implementación concreta del repositorio.

## 4. DTO y contratos

### DTO de entrada

RegistrarIncidenciaRequest:
- titulo: String.
- descripcion: String.
- categoria: String.

### Comando de aplicación

RegistrarIncidenciaCommand transporta los datos necesarios para ejecutar el caso de uso.

### DTO de salida

IncidenciaResponse:
- id: long.
- titulo: String.
- categoria: String.
- estado: String.
- creadoEn: String.

### DTO de error

ErrorResponse:
- codigo: String.
- campo: String.
- detalle: String.

ApiResult representa el código de resultado y el cuerpo de respuesta de la demostración.

## 5. Reglas de validación

| Campo | Regla |
|---|---|
| titulo | Obligatorio, no nulo ni blanco; máximo 80 caracteres por defecto. |
| descripcion | Obligatoria, no nula ni blanca; máximo 500 caracteres por defecto. |
| categoria | Solo acepta HARDWARE, SOFTWARE o RED. |
| textos | Se eliminan espacios exteriores. |
| estado | Se establece inicialmente como REGISTRADA. |
| identificador | Se genera mediante IdGenerator. |
| fecha | Se obtiene mediante el Clock inyectado. |

Los límites se obtienen de AppSettings.

## 6. Configuración externa

Variables de entorno:

| Variable | Valor predeterminado |
|---|---|
| APP_AMBIENTE | DEV |
| APP_MAX_TITULO | 80 |
| APP_MAX_DESCRIPCION | 500 |

Perfiles admitidos: DEV, TEST y PROD.

Rangos permitidos:
- APP_MAX_TITULO: 20 a 120.
- APP_MAX_DESCRIPCION: 20 a 2000.

La configuración se obtiene mediante System.getenv(). El archivo config/app.properties.example documenta valores de ejemplo; no se carga automáticamente.

No incluir credenciales ni secretos reales en el repositorio.

## 7. Manejo de errores

| Situación | Resultado de demostración |
|---|---|
| Registro correcto | 201 |
| Error de validación | 422 |
| Error interno | 500 |

Los errores internos no exponen trazas ni detalles de infraestructura.

Estos códigos se representan mediante ApiResult. No son respuestas de un servidor HTTP desplegado.

## 8. Ejecución

Requisito: JDK 17 o superior.

Desde esta carpeta, ejecutar:

    bash ejecutar.sh

El script compila los archivos Java, ejecuta la aplicación de demostración y después ejecuta las pruebas automatizadas.

Ejecución manual:

    mkdir -p out
    javac -encoding UTF-8 -d out $(find src/main/java src/test/java -name "*.java" | sort)
    java -cp out edu.unas.fiis.mesati.App
    java -cp out edu.unas.fiis.mesati.PruebasS29

## 9. Evidencias de verificación

### Compilación

Comando ejecutado:

    javac -encoding UTF-8 -d out $(find src/main/java src/test/java -name "*.java")

Resultado observado: compilación satisfactoria, sin errores.

### Pruebas automatizadas

Comando:

    java -cp out edu.unas.fiis.mesati.PruebasS29

Resultado observado:

    PRUEBAS SATISFACTORIAS: 30

### Demostración

Comando:

    java -cp out edu.unas.fiis.mesati.App

Resultado observado:

    Resultado de demostración 201 -> IncidenciaResponse[id=1, titulo=Equipo no enciende, categoria=HARDWARE, estado=REGISTRADA, creadoEn=2026-12-09T04:35:39.097364002Z]
    Incidencias guardadas: 1

La fecha corresponde al reloj UTC del entorno de ejecución.

## 10. Límites de la demostración

- La persistencia se realiza en memoria y se pierde al finalizar el proceso.
- No existe conexión con una base de datos real.
- No se ha desplegado un servidor HTTP.
- ApiResult simula códigos de resultado.
- La aplicación permite verificar el caso de uso y sus contratos localmente.

## 11. Entregables relacionados

- Diagrama de dependencias: docs/estructura.mmd.
- Matriz de trazabilidad: docs/trazabilidad.csv.
- Decisión técnica: docs/adr-029.md.
- Configuración de ejemplo: config/app.properties.example.
- Ficha de revisión por pares: pendiente de completar con un revisor y fecha reales.
