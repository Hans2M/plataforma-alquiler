import React, { useEffect, useState } from 'react';
import ModalAdmin from '../../componentes/administrador/ModalAdmin.jsx';
import PaginacionAdmin from '../../componentes/administrador/PaginacionAdmin.jsx';
import TablaAdmin from '../../componentes/administrador/TablaAdmin.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import { get, patch } from '../../servicios/api.js';

const LIMITE = 12;
const INICIAL = { buscar: '', rol: '', estado: '' };

const ETIQUETA_ESTADO = {
  pendiente: 'Pendiente',
  verificada: 'Verificada',
  suspendida: 'Suspendida',
};

function fecha(valor) {
  if (!valor) return '—';
  return new Date(valor).toLocaleDateString('es-PE');
}

function ruta(consulta, pagina) {
  const params = new URLSearchParams();
  if (consulta.buscar) params.set('buscar', consulta.buscar);
  if (consulta.rol) params.set('rol', consulta.rol);
  if (consulta.estado) params.set('estado', consulta.estado);
  params.set('pagina', String(pagina));
  params.set('limite', String(LIMITE));
  return '/administracion/usuarios/buscar?' + params;
}

export default function UsuariosAdmin() {
  const [filtros, setFiltros] = useState(INICIAL);
  const [aplicados, setAplicados] = useState(INICIAL);
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState({ items: [], total: 0 });
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');
  const [detalle, setDetalle] = useState(null);
  const [editando, setEditando] = useState(null);
  const [form, setForm] = useState({ nombre_completo: '', telefono: '' });
  const [cambiando, setCambiando] = useState(null);
  const [estadoForm, setEstadoForm] = useState({ estado_cuenta: '', motivo: '' });

  async function cargar() {
    setCargando(true);
    setError('');
    try {
      setDatos(await get(ruta(aplicados, pagina)));
    } catch (e) {
      setError(e.message);
    } finally {
      setCargando(false);
    }
  }

  useEffect(() => { cargar(); }, [pagina, aplicados]);

  useEffect(() => {
    if (!mensaje) return undefined;
    const temporizador = setTimeout(() => setMensaje(''), 4000);
    return () => clearTimeout(temporizador);
  }, [mensaje]);

  function aplicar(evento) {
    evento?.preventDefault();
    setPagina(1);
    setAplicados({ ...filtros });
  }

  function limpiar() {
    setFiltros(INICIAL);
    setAplicados(INICIAL);
    setPagina(1);
  }

  async function verDetalle(uid) {
    setError('');
    try {
      setDetalle(await get(`/administracion/usuarios/${uid}`));
    } catch (e) {
      setError(e.message);
    }
  }

  function abrirEdicion(usuario) {
    setEditando(usuario);
    setForm({
      nombre_completo: usuario.nombre_completo,
      telefono: usuario.telefono || '',
    });
  }

  async function guardarEdicion(evento) {
    evento.preventDefault();
    setError('');
    try {
      await patch(`/administracion/usuarios/${editando.usuario_id}`, form);
      setEditando(null);
      setMensaje('Datos de la cuenta actualizados.');
      await cargar();
    } catch (e) {
      setError(e.message);
    }
  }

  function abrirEstado(usuario) {
    setCambiando(usuario);
    setEstadoForm({
      estado_cuenta: usuario.estado_cuenta,
      motivo: '',
    });
  }

  async function guardarEstado(evento) {
    evento.preventDefault();
    if (estadoForm.estado_cuenta === 'suspendida' && !estadoForm.motivo.trim()) {
      return setError('Indica el motivo de la suspensión.');
    }
    setError('');
    try {
      await patch(
        `/administracion/usuarios/${cambiando.usuario_id}/estado`,
        estadoForm,
      );
      setCambiando(null);
      setMensaje('Estado de la cuenta actualizado.');
      await cargar();
    } catch (e) {
      setError(e.message);
    }
  }

  return <>
    <Mensaje error={error} correcto={mensaje} />

    <form className="panel panelAdmin filtrosAdmin" onSubmit={aplicar}>
      <label>Buscar
        <input
          type="search"
          placeholder="Nombre, correo o documento"
          value={filtros.buscar}
          onChange={(e) => setFiltros({ ...filtros, buscar: e.target.value })}
        />
      </label>
      <label>Rol
        <select
          value={filtros.rol}
          onChange={(e) => setFiltros({ ...filtros, rol: e.target.value })}
        >
          <option value="">Todos</option>
          <option value="buscador">Buscador</option>
          <option value="arrendador">Arrendador</option>
          <option value="administrador">Administrador</option>
        </select>
      </label>
      <label>Estado
        <select
          value={filtros.estado}
          onChange={(e) => setFiltros({ ...filtros, estado: e.target.value })}
        >
          <option value="">Todos</option>
          <option value="pendiente">Pendiente</option>
          <option value="verificada">Verificada</option>
          <option value="suspendida">Suspendida</option>
        </select>
      </label>
      <div className="acciones">
        <button className="btn" type="submit">Aplicar filtros</button>
        <button className="btn texto" type="button" onClick={limpiar}>Limpiar</button>
      </div>
    </form>

    <TablaAdmin
      columnas={['Cuenta', 'Rol', 'Estado', 'Registro', 'Acciones']}
      cargando={cargando}
      vacio={!datos.items.length ? 'No hay cuentas con esos filtros.' : ''}
    >
      {datos.items.map((usuario) => <tr key={usuario.usuario_id}>
        <td>
          <strong>{usuario.nombre_completo}</strong>
          <span className="textoPequeno">{usuario.correo}</span>
        </td>
        <td>{usuario.rol}</td>
        <td>
          <span className={`chipEstado ${usuario.estado_cuenta}`}>
            {ETIQUETA_ESTADO[usuario.estado_cuenta] || usuario.estado_cuenta}
          </span>
        </td>
        <td>{fecha(usuario.fecha_registro)}</td>
        <td>
          <div className="accionesFila">
            <button className="btn secundario miniBoton" type="button" onClick={() => verDetalle(usuario.usuario_id)}>
              Ver
            </button>
            <button className="btn secundario miniBoton" type="button" onClick={() => abrirEdicion(usuario)}>
              Editar
            </button>
            <button className="btn secundario miniBoton" type="button" onClick={() => abrirEstado(usuario)}>
              Estado
            </button>
          </div>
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
      titulo="Detalle de la cuenta"
      onCerrar={() => setDetalle(null)}
      pie={<>
        <button className="btn secundario" type="button" onClick={() => { setDetalle(null); abrirEdicion(detalle.usuario); }}>
          Editar datos
        </button>
        <button className="btn" type="button" onClick={() => { setDetalle(null); abrirEstado(detalle.usuario); }}>
          Cambiar estado
        </button>
      </>}
    >
      <p><strong>{detalle.usuario.nombre_completo}</strong></p>
      <p className="textoPequeno">{detalle.usuario.correo} · {detalle.usuario.rol}</p>
      <div className="detalleMetricas">
        {Object.entries(detalle.metricas).map(([clave, valor]) => <div className="metricaAdmin" key={clave}>
          <span>{clave.replace('_', ' ')}</span>
          <strong>{clave === 'ultimo_acceso' && valor ? new Date(valor).toLocaleString('es-PE') : (valor ?? '—')}</strong>
        </div>)}
      </div>
      <p className="textoPequeno">
        Documento: {detalle.documento ? `${detalle.tipo_documento || 'DNI'} ${detalle.documento}` : 'No registrado'} ·
        Teléfono: {detalle.usuario.telefono || 'No registrado'}
      </p>
    </ModalAdmin>}

    {editando && <ModalAdmin
      titulo="Editar cuenta"
      onCerrar={() => setEditando(null)}
      pie={<>
        <button className="btn texto" type="button" onClick={() => setEditando(null)}>Cancelar</button>
        <button className="btn" type="submit" form="formEditarUsuario">Guardar cambios</button>
      </>}
    >
      <form id="formEditarUsuario" className="formAdmin" onSubmit={guardarEdicion}>
        <label>Nombre completo
          <input
            required
            minLength={2}
            maxLength={150}
            value={form.nombre_completo}
            onChange={(e) => setForm({ ...form, nombre_completo: e.target.value })}
          />
        </label>
        <label>Teléfono
          <input
            maxLength={25}
            value={form.telefono}
            onChange={(e) => setForm({ ...form, telefono: e.target.value })}
          />
        </label>
        <p className="textoPequeno">El rol y el correo no se modifican desde aquí.</p>
      </form>
    </ModalAdmin>}

    {cambiando && <ModalAdmin
      titulo="Cambiar estado de la cuenta"
      onCerrar={() => setCambiando(null)}
      pie={<>
        <button className="btn texto" type="button" onClick={() => setCambiando(null)}>Cancelar</button>
        <button className="btn" type="submit" form="formEstadoUsuario">Guardar estado</button>
      </>}
    >
      <form id="formEstadoUsuario" className="formAdmin" onSubmit={guardarEstado}>
        <p><strong>{cambiando.nombre_completo}</strong> · {cambiando.correo}</p>
        <label>Estado
          <select
            value={estadoForm.estado_cuenta}
            onChange={(e) => setEstadoForm({ ...estadoForm, estado_cuenta: e.target.value })}
          >
            <option value="pendiente">Pendiente</option>
            <option value="verificada">Verificada</option>
            <option value="suspendida">Suspendida</option>
          </select>
        </label>
        <label>Motivo {estadoForm.estado_cuenta === 'suspendida' ? '(obligatorio)' : '(opcional)'}
          <textarea
            rows={3}
            maxLength={300}
            value={estadoForm.motivo}
            onChange={(e) => setEstadoForm({ ...estadoForm, motivo: e.target.value })}
          />
        </label>
      </form>
    </ModalAdmin>}
  </>;
}
