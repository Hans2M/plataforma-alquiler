import React, { useEffect, useState } from 'react';
import ModalAdmin from '../../componentes/administrador/ModalAdmin.jsx';
import PaginacionAdmin from '../../componentes/administrador/PaginacionAdmin.jsx';
import TablaAdmin from '../../componentes/administrador/TablaAdmin.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import { get, patch } from '../../servicios/api.js';

const LIMITE = 12;
const ESTADOS = {
  nuevo: 'Nuevo',
  en_revision: 'En revisión',
  atendido: 'Atendido',
  cerrado: 'Cerrado',
};
const CATEGORIAS = {
  cuenta: 'Cuenta',
  busqueda: 'Búsqueda',
  publicaciones: 'Publicaciones',
  seguridad: 'Seguridad',
  tecnico: 'Técnico',
  sugerencia: 'Sugerencia',
  otro: 'Otro',
};

function fecha(valor) {
  if (!valor) return '—';
  return new Date(valor).toLocaleString('es-PE');
}

export default function SoporteAdmin() {
  const [estado, setEstado] = useState('');
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState({ items: [], total: 0 });
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');
  const [detalle, setDetalle] = useState(null);
  const [form, setForm] = useState({ estado: 'nuevo', respuesta: '' });
  const [guardando, setGuardando] = useState(false);

  async function cargar() {
    setCargando(true);
    setError('');
    try {
      const params = new URLSearchParams();
      if (estado) params.set('estado', estado);
      params.set('pagina', String(pagina));
      params.set('limite', String(LIMITE));
      setDatos(await get('/administracion/soporte?' + params));
    } catch (e) {
      setError(e.message);
    } finally {
      setCargando(false);
    }
  }

  useEffect(() => { cargar(); }, [pagina, estado]);

  useEffect(() => {
    if (!mensaje) return undefined;
    const temporizador = setTimeout(() => setMensaje(''), 4000);
    return () => clearTimeout(temporizador);
  }, [mensaje]);

  function abrir(item) {
    setDetalle(item);
    setForm({ estado: item.estado, respuesta: item.respuesta || '' });
  }

  async function guardar(evento) {
    evento.preventDefault();
    setError('');
    setGuardando(true);
    try {
      const actualizado = await patch(
        `/administracion/soporte/${detalle.mensaje_id}`,
        form,
      );
      setDetalle(actualizado);
      setMensaje('Seguimiento de soporte actualizado.');
      await cargar();
    } catch (e) {
      setError(e.message);
    } finally {
      setGuardando(false);
    }
  }

  return <>
    <Mensaje error={error} correcto={mensaje} />

    <form className="panel panelAdmin filtrosAdmin" onSubmit={(e) => { e.preventDefault(); setPagina(1); cargar(); }}>
      <label>Estado
        <select value={estado} onChange={(e) => { setEstado(e.target.value); setPagina(1); }}>
          <option value="">Todos</option>
          <option value="nuevo">Nuevos</option>
          <option value="en_revision">En revisión</option>
          <option value="atendido">Atendidos</option>
          <option value="cerrado">Cerrados</option>
        </select>
      </label>
      <div className="acciones">
        <button className="btn" type="submit">Filtrar</button>
        <button className="btn texto" type="button" onClick={() => { setEstado(''); setPagina(1); }}>
          Limpiar
        </button>
      </div>
    </form>

    <TablaAdmin
      columnas={['Código', 'Persona', 'Categoría', 'Asunto', 'Recibido', 'Estado', 'Acciones']}
      cargando={cargando}
      vacio={!datos.items.length ? 'No hay mensajes de soporte con ese filtro.' : ''}
    >
      {datos.items.map((item) => <tr key={item.mensaje_id}>
        <td><strong>{item.codigo}</strong></td>
        <td>
          <span>{item.nombre}</span>
          <span className="textoPequeno">{item.correo}</span>
        </td>
        <td>{CATEGORIAS[item.categoria] || item.categoria}</td>
        <td>{item.asunto}</td>
        <td>{fecha(item.creado_en)}</td>
        <td><span className={`chipEstado ${item.estado}`}>{ESTADOS[item.estado] || item.estado}</span></td>
        <td>
          <button className="btn secundario miniBoton" type="button" onClick={() => abrir(item)}>
            Revisar
          </button>
        </td>
      </tr>)}
    </TablaAdmin>

    <PaginacionAdmin
      pagina={pagina}
      limite={LIMITE}
      total={datos.total}
      onCambiar={setPagina}
    />

    {detalle && <ModalAdmin
      titulo={`Soporte ${detalle.codigo}`}
      onCerrar={() => setDetalle(null)}
      pie={<>
        <button className="btn texto" type="button" onClick={() => setDetalle(null)}>Cerrar</button>
        <button className="btn" type="submit" form="formSoporteAdmin" disabled={guardando}>
          {guardando ? 'Guardando…' : 'Guardar seguimiento'}
        </button>
      </>}
    >
      <div className="soporteDetalleCabecera">
        <div>
          <strong>{detalle.nombre}</strong>
          <span className="textoPequeno">{detalle.correo}</span>
        </div>
        <span className={`chipEstado ${detalle.estado}`}>{ESTADOS[detalle.estado] || detalle.estado}</span>
      </div>
      <p className="textoPequeno">
        {CATEGORIAS[detalle.categoria] || detalle.categoria} · {fecha(detalle.creado_en)}
        {detalle.usuario_id ? ` · Usuario #${detalle.usuario_id}` : ' · Sin sesión'}
      </p>
      <div className="soporteDetalleMensaje">
        <strong>{detalle.asunto}</strong>
        <p>{detalle.mensaje}</p>
      </div>
      <form id="formSoporteAdmin" className="formAdmin" onSubmit={guardar}>
        <label>Estado
          <select
            value={form.estado}
            onChange={(e) => setForm({ ...form, estado: e.target.value })}
          >
            <option value="nuevo">Nuevo</option>
            <option value="en_revision">En revisión</option>
            <option value="atendido">Atendido</option>
            <option value="cerrado">Cerrado</option>
          </select>
        </label>
        <label>Respuesta o nota interna
          <textarea
            rows={4}
            maxLength={2000}
            placeholder="Registra la respuesta enviada o una nota de seguimiento."
            value={form.respuesta}
            onChange={(e) => setForm({ ...form, respuesta: e.target.value })}
          />
        </label>
      </form>
    </ModalAdmin>}
  </>;
}
