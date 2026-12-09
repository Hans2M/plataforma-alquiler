package edu.unas.fiis.mesati;
import edu.unas.fiis.mesati.application.*;
import edu.unas.fiis.mesati.domain.*;
import edu.unas.fiis.mesati.infrastructure.*;
import edu.unas.fiis.mesati.presentation.*;
import edu.unas.fiis.mesati.shared.*;
import java.time.*;
import java.util.*;
public class PruebasS29 {
    private static int total = 0;
    private static void check(boolean condicion, String nombre) { total++; if (!condicion) throw new AssertionError(nombre); }
    private static IncidenciaController controller(InMemoryIncidenciaRepository r) {
        var service = new RegistrarIncidenciaService(r, new SecuencialIdGenerator(),
                Clock.fixed(Instant.parse("2026-12-08T12:00:00Z"), ZoneOffset.UTC), AppSettings.from(Map.of()));
        return new IncidenciaController(service);
    }
    private static RegistrarIncidenciaRequest ok() {
        return new RegistrarIncidenciaRequest(" Falla de red ", "Sin conexión en pabellón de laboratorios", "RED");
    }
    public static void main(String[] args) {
        var r = new InMemoryIncidenciaRepository(); var c = controller(r);
        ApiResult aceptada = c.registrar(ok());
        check(aceptada.status()==201, "Código de creación");
        check(aceptada.body() instanceof IncidenciaResponse, "DTO de salida");
        var d = (IncidenciaResponse) aceptada.body();
        check(d.id()==1, "Identificador asignado");
        check(d.titulo().equals("Falla de red"), "Normalización del título");
        check(d.estado().equals("REGISTRADA"), "Estado inicial");
        check(d.categoria().equals("RED"), "Conversión de categoría");
        check(d.creadoEn().equals("2026-12-08T12:00:00Z"), "Reloj inyectado");
        check(r.contar()==1, "Persistencia de la entidad");
        check(r.buscarPorId(1).isPresent(), "Búsqueda por contrato");
        check(c.registrar(null).status()==422, "Solicitud nula");
        check(c.registrar(new RegistrarIncidenciaRequest("  ", "desc", "RED")).status()==422, "Título vacío");
        check(c.registrar(new RegistrarIncidenciaRequest("x", " ", "RED")).status()==422, "Descripción vacía");
        check(c.registrar(new RegistrarIncidenciaRequest("x", "texto", "NO_EXISTE")).status()==422, "Categoría no válida");
        check(c.registrar(new RegistrarIncidenciaRequest("x", "texto", null)).status()==422, "Categoría nula");
        check(c.registrar(new RegistrarIncidenciaRequest("x".repeat(81), "texto", "RED")).status()==422, "Límite de título");
        check(c.registrar(new RegistrarIncidenciaRequest("x", "y".repeat(501), "RED")).status()==422, "Límite de descripción");
        check(r.contar()==1, "No guardar solicitudes inválidas");
        check(((ErrorResponse)c.registrar(null).body()).codigo().equals("VALIDATION_ERROR"), "Contrato de error estable");
        check(((ErrorResponse)c.registrar(null).body()).campo().equals("solicitud"), "Error identifica campo");
        check(AppSettings.from(Map.of()).ambiente().equals("DEV"), "Configuración por defecto");
        check(AppSettings.from(Map.of("APP_AMBIENTE", "test")).ambiente().equals("TEST"), "Perfiles normalizados");
        boolean rejected=false; try{ AppSettings.from(Map.of("APP_MAX_TITULO", "abc")); }catch(IllegalArgumentException e){ rejected=true; }
        check(rejected, "Rechazo no numérico");
        rejected=false; try{ AppSettings.from(Map.of("APP_MAX_TITULO", "5000")); }catch(IllegalArgumentException e){ rejected=true; }
        check(rejected, "Rechazo fuera de rango");
        rejected=false; try{ AppSettings.from(Map.of("APP_AMBIENTE", "HACK")); }catch(IllegalArgumentException e){ rejected=true; }
        check(rejected, "Rechazo de perfil desconocido");
        ApiResult errorDependencia = new IncidenciaController(cmd -> {throw new IllegalStateException("secreto en BD");}).registrar(ok());
        check(errorDependencia.status()==500, "Error de dependencia controlado");
        check(!errorDependencia.body().toString().contains("secreto"), "No revela detalles internos");
        check(c.registrar(new RegistrarIncidenciaRequest("  Red ", "  caída ", " hardware ")).status()==201, "Trim general");
        check(r.contar()==2, "Dos registros correctos");
        check(r.buscarPorId(2).orElseThrow().categoria()==Categoria.HARDWARE, "Entidad sin DTO de transporte");
        check(r.buscarPorId(1).orElseThrow().descripcion().contains("Sin conexión"), "Persistir descripción");
        System.out.println("PRUEBAS SATISFACTORIAS: " + total);
    }
}
