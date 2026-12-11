import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import { get, post } from '../../servicios/api.js';
import { precio, nombreTipo } from '../../servicios/formato.js';

function fechaCorta(fecha) {
  if (!fecha) return '';
  const valor = new Date(fecha);
  if (Number.isNaN(valor.getTime())) return '';
  return valor.toLocaleDateString('es-PE', {
    day: '2-digit', month: 'short', year: 'numeric',
  });
}

export default function Alertas() {
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(true);
  const [procesando, setProcesando] = useState(null);

  async function cargar() {
    try {
      setDatos(await get('/alojamientos/alertas?limite=30'));
      setError('');
    } catch (e) {
      setError(e.message);
    } finally {
      setCargando(false);
    }
  }

  useEffect(() => { cargar(); }, []);

  function avisarCambio() {
    window.dispatchEvent(new Event('alertasActualizadas'));
  }

  async function marcar(alerta) {
    setProcesando(alerta.alerta_id);
    setError('');
    try {
      await post(`/alojamientos/alertas/${alerta.alerta_id}/leida`, {});
      await cargar();
      avisarCambio();
    } catch (e) {
      setError(e.message);
    } finally {
      setProcesando(null);
    }
  }

  async function marcarTodas() {
    setProcesando('todas');
    setError('');
    try {
      await post('/alojamientos/alertas/leidas', {});
      await cargar();
      avisarCambio();
    } catch (e) {
      setError(e.message);
    } finally {
      setProcesando(null);
    }
  }

  return <main className="contenedor seccion alertasPagina">
    <p className="etiqueta">AVISOS</p>
    <div className="seccionTitulo">
      <div>
        <h1>Alertas de alojamientos</h1>
        <p>Publicaciones nuevas que encajan con tu perfil de convivencia y presupuesto.</p>
      </div>
      {datos && datos.no_leidas > 0 && <button
        type="button"
        className="btn secundario"
        onClick={marcarTodas}
        disabled={procesando === 'todas'}
      >
        {procesando === 'todas' ? 'Marcando…' : 'Marcar todas como leídas'}
      </button>}
    </div>

    <Mensaje error={error} />

    {cargando && <p>Cargando alertas…</p>}

    {!cargando && datos && <>
      <div className="alertasResumen">
        <span><strong>{datos.no_leidas}</strong> sin leer</span>
        <span><strong>{datos.total}</strong> en total</span>
      </div>

      {datos.items.length === 0
        ? <div className="vacio">
          <p>
            Aún no tienes alertas. Cuando aparezca una publicación compatible con
            tu perfil, la verás aquí.
          </p>
          <div className="alertasVacioAcciones">
            <Link className="btn secundario" to="/companeros">Revisar mi perfil</Link>
            <Link className="btn" to="/">Explorar catálogo</Link>
          </div>
        </div>
        : <div className="alertasLista">
          {datos.items.map((alerta) => {
            const item = alerta.alojamiento;
            const imagen = item.imagen_principal_id
              ? `/api/alojamientos/imagenes/${item.imagen_principal_id}`
              : null;
            return <article
              className={`panel alertaItem ${alerta.leida ? 'leida' : 'nueva'}`}
              key={alerta.alerta_id}
            >
              <div className="alertaFoto">
                {imagen
                  ? <img src={imagen} alt={`Foto de ${item.titulo}`} loading="lazy" />
                  : <span aria-hidden="true">⌂</span>}
              </div>
              <div className="alertaContenido">
                <div className="alertaCabecera">
                  <span className={`chipEstado ${alerta.leida ? 'inactivo' : 'activo'}`}>
                    {alerta.leida ? 'Leída' : 'Nueva'}
                  </span>
                  <span className="alertaPuntaje">{alerta.puntaje}/100 de afinidad</span>
                </div>
                <h2>
                  <Link to={`/alojamientos/${item.alojamiento_id}`}>{item.titulo}</Link>
                </h2>
                <p className="alertaMeta">
                  {item.distrito_completo || item.distrito} · {nombreTipo(item)} ·{' '}
                  {precio(item.precio)} <small>/ mes</small>
                </p>
                {alerta.motivos.length > 0 && <ul className="motivosTarjeta">
                  {alerta.motivos.map((motivo) => <li key={motivo}>{motivo}</li>)}
                </ul>}
                <div className="alertaPie">
                  <span className="textoPequeno">
                    Recibida el {fechaCorta(alerta.creada_en)}
                  </span>
                  <div className="acciones">
                    {!alerta.leida && <button
                      type="button"
                      className="btn secundario"
                      onClick={() => marcar(alerta)}
                      disabled={procesando === alerta.alerta_id}
                    >
                      {procesando === alerta.alerta_id ? 'Marcando…' : 'Marcar leída'}
                    </button>}
                    <Link className="btn" to={`/alojamientos/${item.alojamiento_id}`}>
                      Ver publicación
                    </Link>
                  </div>
                </div>
              </div>
            </article>;
          })}
        </div>}
    </>}
  </main>;
}
