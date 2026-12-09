package edu.unas.fiis.mesati.infrastructure;
import edu.unas.fiis.mesati.application.port.IncidenciaRepository;
import edu.unas.fiis.mesati.domain.Incidencia;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
public final class InMemoryIncidenciaRepository implements IncidenciaRepository {
    private final Map<Long, Incidencia> datos = new ConcurrentHashMap<>();
    @Override public void guardar(Incidencia incidencia) {
        if (datos.putIfAbsent(incidencia.id(), incidencia) != null)
            throw new IllegalStateException("Identificador duplicado");
    }
    @Override public Optional<Incidencia> buscarPorId(long id) { return Optional.ofNullable(datos.get(id)); }
    @Override public long contar() { return datos.size(); }
}
