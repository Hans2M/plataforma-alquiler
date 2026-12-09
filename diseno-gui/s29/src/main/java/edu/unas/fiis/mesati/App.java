package edu.unas.fiis.mesati;
import edu.unas.fiis.mesati.application.RegistrarIncidenciaService;
import edu.unas.fiis.mesati.infrastructure.InMemoryIncidenciaRepository;
import edu.unas.fiis.mesati.infrastructure.SecuencialIdGenerator;
import edu.unas.fiis.mesati.presentation.IncidenciaController;
import edu.unas.fiis.mesati.presentation.RegistrarIncidenciaRequest;
import edu.unas.fiis.mesati.shared.AppSettings;
import java.time.Clock;
import java.util.Map;
public class App {
    public static void main(String[] args) {
        AppSettings config = AppSettings.from(System.getenv());
        var repo = new InMemoryIncidenciaRepository();
        var useCase = new RegistrarIncidenciaService(repo, new SecuencialIdGenerator(), Clock.systemUTC(), config);
        var controller = new IncidenciaController(useCase);
        var result = controller.registrar(new RegistrarIncidenciaRequest(" Equipo no enciende ",
                "La computadora del laboratorio no inicia", "hardware"));
        System.out.println("Resultado de demostración " + result.status() + " -> " + result.body());
        System.out.println("Incidencias guardadas: " + repo.contar());
    }
}
