package edu.unas.fiis.mesati.domain;
import java.time.Instant;
public record Incidencia(long id, String titulo, String descripcion, Categoria categoria,
                         String estado, Instant creadoEn) {
    public Incidencia {
        if (id < 1 || titulo == null || titulo.isBlank() || descripcion == null ||
            categoria == null || estado == null || creadoEn == null)
            throw new IllegalArgumentException("Entidad de incidencia inválida");
    }
}
