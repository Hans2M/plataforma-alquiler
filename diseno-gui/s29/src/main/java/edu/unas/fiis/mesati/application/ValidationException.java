package edu.unas.fiis.mesati.application;
public class ValidationException extends RuntimeException {
    private final String campo;
    public ValidationException(String campo, String mensaje) { super(mensaje); this.campo = campo; }
    public String campo() { return campo; }
}
