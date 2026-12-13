import React, { useEffect, useState } from 'react';
import GraficoBarras from '../../componentes/administrador/GraficoBarras.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import { descargar, get } from '../../servicios/api.js';

const TIPOS = [
  ['oferta', 'Oferta de alojamientos'],
  ['demanda', 'Demanda y conversión'],
  ['usuarios', 'Usuarios por rol y estado'],
  ['actividad', 'Actividad de la plataforma'],
];

function iso(fecha) {
  return fecha.toISOString().slice(0, 10);
}

const ESTADOS = new Set([
  'activo', 'inactivo', 'alquilado',
  'verificada', 'pendiente', 'suspendida',
]);

function valorNumerico(fila) {
  for (let indice = 1; indice < fila.length; indice += 1) {
    if (typeof fila[indice] === 'number') return fila[indice];
  }
  return 0;
}

function etiquetaFila(fila) {
  return typeof fila[1] === 'string' && ESTADOS.has(fila[1])
    ? `${fila[0]} · ${fila[1]}`
    : String(fila[0]);
}

export default function ReportesAdmin() {
  const [tipo, setTipo] = useState('oferta');
  const [desde, setDesde] = useState(iso(new Date(Date.now() - 30 * 86400000)));
  const [hasta, setHasta] = useState(iso(new Date()));
  const [reporte, setReporte] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');

  async function cargar(evento) {
    evento?.preventDefault();
    setCargando(true);
    setError('');
    try {
      const params = new URLSearchParams({ desde, hasta });
      setReporte(await get(`/administracion/reportes/${tipo}?${params}`));
    } catch (e) {
      setError(e.message);
      setReporte(null);
    } finally {
      setCargando(false);
    }
  }

  useEffect(() => { cargar(); }, [tipo]);

  useEffect(() => {
    if (!mensaje) return undefined;
    const temporizador = setTimeout(() => setMensaje(''), 4000);
    return () => clearTimeout(temporizador);
  }, [mensaje]);

  async function bajar(formato) {
    setError('');
    setMensaje('');
    try {
      const params = new URLSearchParams({ desde, hasta });
      await descargar(`/administracion/reportes/${tipo}/${formato}?${params}`);
      setMensaje(`Reporte ${formato.toUpperCase()} descargado.`);
    } catch (e) {
      setError(e.message);
    }
  }

  async function bajarCompleto() {
    setError('');
    setMensaje('');
    try {
      const params = new URLSearchParams({ desde, hasta });
      await descargar(`/administracion/reporte-completo/pdf?${params}`);
      setMensaje('Reporte general descargado.');
    } catch (e) {
      setError(e.message);
    }
  }

  const grafico = (reporte?.filas || [])
    .map((fila) => ({
      etiqueta: etiquetaFila(fila),
      valor: valorNumerico(fila),
    }))
    .sort((a, b) => b.valor - a.valor)
    .slice(0, 8);

  return <>
    <Mensaje error={error} correcto={mensaje} />

    <section className="reporteCompletoTarjeta">
      <div className="reporteCompletoTexto">
        <p className="etiqueta">REPORTE GENERAL</p>
        <h2>Informe completo de AlojaRed</h2>
        <p>
          Un solo PDF con portada, logo, indicadores, oferta, demanda,
          usuarios, actividad, auditoría y soporte. Incluye tablas y gráficos.
        </p>
      </div>
      <button className="btn reporteCompletoBoton" type="button" onClick={bajarCompleto}>
        Descargar PDF completo
      </button>
    </section>

    <form className="panel panelAdmin filtrosReporte" onSubmit={cargar}>
      <div className="filtrosReporteCampos">
        <label>Reporte
          <select value={tipo} onChange={(e) => setTipo(e.target.value)}>
            {TIPOS.map(([valor, etiqueta]) => <option key={valor} value={valor}>{etiqueta}</option>)}
          </select>
        </label>
        <label>Desde
          <input type="date" value={desde} max={hasta} onChange={(e) => setDesde(e.target.value)} />
        </label>
        <label>Hasta
          <input type="date" value={hasta} min={desde} onChange={(e) => setHasta(e.target.value)} />
        </label>
      </div>
      <div className="filtrosReporteAcciones">
        <button className="btn" type="submit" disabled={cargando}>
          {cargando ? 'Actualizando…' : 'Actualizar datos'}
        </button>
        <div className="descargasReporte">
          <button className="btn secundario" type="button" onClick={() => bajar('csv')}>
            Descargar CSV
          </button>
          <button className="btn secundario" type="button" onClick={() => bajar('pdf')}>
            Descargar PDF
          </button>
        </div>
      </div>
    </form>

    {cargando && <p>Cargando reporte…</p>}

    {!cargando && reporte && <>
      <section className="panel panelAdmin">
        <div className="seccionTitulo">
          <div>
            <p className="etiqueta">REPORTE</p>
            <h2>{reporte.titulo}</h2>
            <p className="textoPequeno">Periodo: {reporte.periodo}</p>
          </div>
        </div>

        <div className="resumenReporte">
          {Object.entries(reporte.resumen).map(([clave, valor]) => <div className="metricaAdmin" key={clave}>
            <span>{clave}</span>
            <strong>{valor}</strong>
          </div>)}
        </div>

        {grafico.length > 0 && <GraficoBarras datos={grafico} />}
      </section>

      <section className="panel panelAdmin">
        <h2>Detalle</h2>
        <div className="tablaAdminMarco">
          <table className="tablaAdmin">
            <thead>
              <tr>{reporte.columnas.map((columna) => <th key={columna}>{columna}</th>)}</tr>
            </thead>
            <tbody>
              {reporte.filas.map((fila, indice) => <tr key={indice}>
                {fila.map((valor, columna) => <td key={columna}>{valor}</td>)}
              </tr>)}
            </tbody>
          </table>
          {!reporte.filas.length && <p className="tablaAdminEstado">Sin datos para el periodo seleccionado.</p>}
        </div>
      </section>
    </>}
  </>;
}
