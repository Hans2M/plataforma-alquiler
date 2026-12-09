package edu.unas.fiis.mesati.application;

import edu.unas.fiis.mesati.application.port.IdGenerator;
import edu.unas.fiis.mesati.application.port.IncidenciaRepository;
import edu.unas.fiis.mesati.domain.Categoria;
import edu.unas.fiis.mesati.domain.Incidencia;
import edu.unas.fiis.mesati.shared.AppSettings;

import java.time.Clock;
import java.time.Instant;
import java.util.Locale;
import java.util.Objects;

public final class RegistrarIncidenciaService implements RegistrarIncidenciaUseCase {

    private final IncidenciaRepository repository;
    private final IdGenerator ids;
    private final Clock clock;
    private final AppSettings settings;

    public RegistrarIncidenciaService(
            IncidenciaRepository repository,
            IdGenerator ids,
            Clock clock,
            AppSettings settings) {

        this.repository = Objects.requireNonNull(repository);
        this.ids = Objects.requireNonNull(ids);
        this.clock = Objects.requireNonNull(clock);
        this.settings = Objects.requireNonNull(settings);
    }

    @Override
    public Incidencia registrar(RegistrarIncidenciaCommand command) {

        if (command == null) {
            throw new ValidationException("solicitud", "La solicitud es obligatoria");
        }

        // Validar y normalizar título.
        String titulo = command.titulo();

        if (titulo == null || titulo.isBlank()) {
            throw new ValidationException("titulo", "El título es obligatorio");
        }

        titulo = titulo.strip();

        if (titulo.length() > settings.maxTitulo()) {
            throw new ValidationException("titulo", "El título supera el límite permitido");
        }

        // Validar y normalizar descripción.
        String descripcion = command.descripcion();

        if (descripcion == null || descripcion.isBlank()) {
            throw new ValidationException("descripcion", "La descripción es obligatoria");
        }

        descripcion = descripcion.strip();

        if (descripcion.length() > settings.maxDescripcion()) {
            throw new ValidationException("descripcion", "La descripción supera el límite permitido");
        }

        // Validar y convertir categoría.
        String categoriaTexto = command.categoria();

        if (categoriaTexto == null || categoriaTexto.isBlank()) {
            throw new ValidationException("categoria", "La categoría es obligatoria");
        }

        Categoria categoria;

        try {
            categoria = Categoria.valueOf(
                    categoriaTexto.strip().toUpperCase(Locale.ROOT)
            );
        } catch (IllegalArgumentException ex) {
            throw new ValidationException(
                    "categoria",
                    "La categoría debe ser HARDWARE, SOFTWARE o RED"
            );
        }

        // Construir la entidad utilizando dependencias inyectadas.
        long id = ids.siguiente();
        Instant creadoEn = clock.instant();

        Incidencia incidencia = new Incidencia(
                id,
                titulo,
                descripcion,
                categoria,
                "REGISTRADA",
                creadoEn
        );

        // Persistir mediante el puerto del repositorio.
        repository.guardar(incidencia);

        return incidencia;
    }
}
