package edu.unas.fiis.mesati.infrastructure;
import edu.unas.fiis.mesati.application.port.IdGenerator;
import java.util.concurrent.atomic.AtomicLong;
public final class SecuencialIdGenerator implements IdGenerator {
    private final AtomicLong secuencia = new AtomicLong(0);
    @Override public long siguiente() { return secuencia.incrementAndGet(); }
}
