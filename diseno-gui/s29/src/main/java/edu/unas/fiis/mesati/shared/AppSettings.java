package edu.unas.fiis.mesati.shared;
import java.util.Map;
import java.util.Set;
public record AppSettings(String ambiente, int maxTitulo, int maxDescripcion) {
    public static AppSettings from(Map<String, String> props) {
        String ambiente = props.getOrDefault("APP_AMBIENTE", "DEV").strip().toUpperCase();
        if (!Set.of("DEV", "TEST", "PROD").contains(ambiente))
            throw new IllegalArgumentException("APP_AMBIENTE debe ser DEV, TEST o PROD");
        int titulo = rango(props.getOrDefault("APP_MAX_TITULO", "80"), "APP_MAX_TITULO", 20, 120);
        int desc = rango(props.getOrDefault("APP_MAX_DESCRIPCION", "500"), "APP_MAX_DESCRIPCION", 20, 2000);
        return new AppSettings(ambiente, titulo, desc);
    }
    private static int rango(String valor, String clave, int minimo, int maximo) {
        final int n;
        try { n = Integer.parseInt(valor); }
        catch (NumberFormatException ex) { throw new IllegalArgumentException(clave + " no es entero válido"); }
        if (n < minimo || n > maximo) throw new IllegalArgumentException(clave + " fuera de rango");
        return n;
    }
}
