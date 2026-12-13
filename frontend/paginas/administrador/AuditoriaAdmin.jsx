import React, { useEffect, useState } from 'react';
import PaginacionAdmin from '../../componentes/administrador/PaginacionAdmin.jsx';
import TablaAdmin from '../../componentes/administrador/TablaAdmin.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import { get } from '../../servicios/api.js';

const LIMITE = 15;

function fecha(valor) {
  if (!valor) return '—';
  return new Date(valor).toLocaleString('es-PE');
}

export default function AuditoriaAdmin() {
  const [entidad, setEntidad] = useState('');
  const [adminId, setAdminId] = useState('');
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState({ items: [], total: 0 });
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');

  async function cargar() {
    setCargando(true);
    setError('');
    try {
      const params = new URLSearchParams();
      if (entidad) params.set('entidad', entidad);
      if (adminId) params.set('admin_id', adminId);
      params.set('pagina', String(pagina));
      params.set('limite', String(LIMITE));
      setDatos(await get('/administracion/auditoria?' + params));
    } catch (e) {
      setError(e.message);
    } finally {
      setCargando(false);
    }
  }

  useEffect(() => { cargar(); }, [pagina, entidad, adminId]);

  return <>
    <Mensaje error={error} />

    <form className="panel panelAdmin filtrosAdmin" onSubmit={(e) => { e.preventDefault(); setPagina(1); cargar(); }}>
      <label>Entidad
        <select value={entidad} onChange={(e) => { setEntidad(e.target.value); setPagina(1); }}>
          <option value="">Todas</option>
          <option value="usuario">Usuarios</option>
          <option value="alojamiento">Alojamientos</option>
        </select>
      </label>
      <label>ID del administrador
        <input
          type="number"
          min="1"
          placeholder="Opcional"
          value={adminId}
          onChange={(e) => { setAdminId(e.target.value); setPagina(1); }}
        />
      </label>
      <div className="acciones">
        <button className="btn" type="submit">Filtrar</button>
        <button className="btn texto" type="button" onClick={() => { setEntidad(''); setAdminId(''); setPagina(1); }}>
          Limpiar
        </button>
      </div>
    </form>

    <TablaAdmin
      columnas={['Fecha', 'Administrador', 'Acción', 'Entidad', 'Detalle', 'Motivo', 'IP']}
      cargando={cargando}
      vacio={!datos.items.length ? 'Todavía no hay acciones administrativas registradas.' : ''}
    >
      {datos.items.map((item) => <tr key={item.auditoria_id}>
        <td>{fecha(item.fecha_hora)}</td>
        <td>
          <span>{item.admin_nombre || `Usuario #${item.admin_id}`}</span>
          <span className="textoPequeno">ID {item.admin_id}</span>
        </td>
        <td>{item.accion}</td>
        <td>
          <span>{item.entidad}</span>
          <span className="textoPequeno">{item.entidad_id ? `#${item.entidad_id}` : '—'}</span>
        </td>
        <td>{item.detalle || '—'}</td>
        <td>{item.motivo || '—'}</td>
        <td>{item.ip || '—'}</td>
      </tr>)}
    </TablaAdmin>

    <PaginacionAdmin
      pagina={pagina}
      limite={LIMITE}
      total={datos.total}
      onCambiar={setPagina}
    />
  </>;
}
