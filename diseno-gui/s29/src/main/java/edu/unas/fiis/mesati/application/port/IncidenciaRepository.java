package edu.unas.fiis.mesati.application.port;
import edu.unas.fiis.mesati.domain.Incidencia;
import java.util.Optional;
public interface IncidenciaRepository {
    void guardar(Incidencia incidencia);
    Optional<Incidencia> buscarPorId(long id);
    long contar();
}
