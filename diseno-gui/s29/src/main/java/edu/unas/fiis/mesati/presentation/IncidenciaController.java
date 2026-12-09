package edu.unas.fiis.mesati.presentation;
import edu.unas.fiis.mesati.application.RegistrarIncidenciaCommand;
import edu.unas.fiis.mesati.application.RegistrarIncidenciaUseCase;
import edu.unas.fiis.mesati.application.ValidationException;
import edu.unas.fiis.mesati.domain.Incidencia;
import java.util.Objects;

// Adaptador de presentación para la demostración: no es un servidor HTTP desplegado.
public final class IncidenciaController {
    private final RegistrarIncidenciaUseCase useCase;
    public IncidenciaController(RegistrarIncidenciaUseCase useCase) { this.useCase = Objects.requireNonNull(useCase); }
    public ApiResult registrar(RegistrarIncidenciaRequest request) {
        try {
            RegistrarIncidenciaCommand command = request == null ? null :
                new RegistrarIncidenciaCommand(request.titulo(), request.descripcion(), request.categoria());
            Incidencia creada = useCase.registrar(command);
            return new ApiResult(201, new IncidenciaResponse(creada.id(), creada.titulo(),
                creada.categoria().name(), creada.estado(), creada.creadoEn().toString()));
        } catch (ValidationException ex) {
            return new ApiResult(422, new ErrorResponse("VALIDATION_ERROR", ex.campo(), ex.getMessage()));
        } catch (RuntimeException ex) {
            // No revelar detalles internos ni trazas de excepciones al cliente.
            return new ApiResult(500, new ErrorResponse("INTERNAL_ERROR", "general", "Error interno al registrar incidencia"));
        }
    }
}
