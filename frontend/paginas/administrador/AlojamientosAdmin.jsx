import React, { useEffect, useState } from 'react';
import ModalAdmin from '../../componentes/administrador/ModalAdmin.jsx';
import PaginacionAdmin from '../../componentes/administrador/PaginacionAdmin.jsx';
import TablaAdmin from '../../componentes/administrador/TablaAdmin.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import { get, patch } from '../../servicios/api.js';

const LIMITE = 12;
const INICIAL = { buscar: '', estado: '', tipo: '' };

const TIPOS = [
  ['', 'Todos los tipos'],
  ['habitacion', 'Habitación'],
  ['departamento', 'Departamento'],
  ['casa', 'Casa'],
  ['compartido', 'Compartido'],
];

const ESTADOS = {
  activo: 'Activo',
  inactivo: 'Inactivo',
  alquilado: 'Alquilado',
};

function precio(valor) {
  return 'S/ ' + Number(valor || 0).toLocaleString('es-PE', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

function ruta(consulta, pagina) {
  const params = new URLSearchParams();
  if (consulta.buscar) params.set('buscar', consulta.buscar);
  if (consulta.estado) params.set('estado', consulta.estado);
  if (consulta.tipo) params.set('tipo', consulta.tipo);
  params.set('pagina', String(pagina));
  params.set('limite', String(LIMITE));
  return '/administracion/alojamientos?' + params;
}

export default function AlojamientosAdmin() {
  const [filtros, setFiltros] = useState(INICIAL);
  const [aplicados, setAplicados] = useState(INICIAL);
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState({ items: [], total: 0 });
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');
  const [detalle, setDetalle] = useState(null);
  const [editando, setEditando] = useState(null);
  const [form, setForm] = useState(null);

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

  async function verDetalle(aid) {
    setError('');
    try {
      setDetalle(await get(`/administracion/alojamientos/${aid}`));
    } catch (e) {
      setError(e.message);
    }
  }

  function abrirEdicion(item) {
    setEditando(item);
    setForm({
      titulo: item.titulo,
      precio: String(item.precio),
      estado: item.estado,
      destacado: Boolean(item.destacado),
      capacidad_max: item.capacidad_max ?? '',
      genero_aceptado: item.genero_aceptado || 'indiferente',
      publico_objetivo: item.publico_objetivo || 'todos',
      acepta_mascotas: Boolean(item.acepta_mascotas),
      normas: item.normas || '',
    });
  }

  async function guardarEdicion(evento) {
    evento.preventDefault();
    setError('');
    const cuerpo = {
      ...form,
      precio: Number(form.precio),
      capacidad_max: form.capacidad_max === '' ? null : Number(form.capacidad_max),
    };
    try {
      await patch(`/administracion/alojamientos/${editando.alojamiento_id}`, cuerpo);
      setEditando(null);
      setMensaje('Publicación actualizada.');
      await cargar();
      if (detalle) {
        setDetalle(await get(`/administracion/alojamientos/${editando.alojamiento_id}`));
      }
    } catch (e) {
      setError(e.message);
    }
  }

  async function alternarDestacado(item) {
    setError('');
    try {
      await patch(`/administracion/alojamientos/${item.alojamiento_id}`, {
        destacado: !item.destacado,
      });
      setMensaje(item.destacado ? 'Publicación ya no está destacada.' : 'Publicación destacada.');
      await cargar();
      if (detalle?.alojamiento.alojamiento_id === item.alojamiento_id) {
        setDetalle(await get(`/administracion/alojamientos/${item.alojamiento_id}`));
      }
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
          placeholder="Título, distrito o dirección"
          value={filtros.buscar}
          onChange={(e) => setFiltros({ ...filtros, buscar: e.target.value })}
        />
      </label>
      <label>Estado
        <select
          value={filtros.estado}
          onChange={(e) => setFiltros({ ...filtros, estado: e.target.value })}
        >
          <option value="">Todos</option>
          <option value="activo">Activo</option>
          <option value="inactivo">Inactivo</option>
          <option value="alquilado">Alquilado</option>
        </select>
      </label>
      <label>Tipo
        <select
          value={filtros.tipo}
          onChange={(e) => setFiltros({ ...filtros, tipo: e.target.value })}
        >
          {TIPOS.map(([valor, etiqueta]) => <option key={valor} value={valor}>{etiqueta}</option>)}
        </select>
      </label>
      <div className="acciones">
        <button className="btn" type="submit">Aplicar filtros</button>
        <button className="btn texto" type="button" onClick={limpiar}>Limpiar</button>
      </div>
    </form>

    <TablaAdmin
      columnas={['Publicación', 'Arrendador', 'Precio', 'Estado', 'Destacado', 'Acciones']}
      cargando={cargando}
      vacio={!datos.items.length ? 'No hay publicaciones con esos filtros.' : ''}
    >
      {datos.items.map((item) => <tr key={item.alojamiento_id}>
        <td>
          <strong>{item.titulo}</strong>
          <span className="textoPequeno">{item.distrito_completo || item.distrito}</span>
        </td>
        <td>
          <span>{item.arrendador_nombre || `Usuario #${item.arrendador_id}`}</span>
          <span className="textoPequeno">{item.arrendador_correo}</span>
        </td>
        <td>{precio(item.precio)}</td>
        <td><span className={`chipEstado ${item.estado}`}>{ESTADOS[item.estado] || item.estado}</span></td>
        <td>
          <button
            type="button"
            className="btn secundario miniBoton"
            onClick={() => alternarDestacado(item)}
          >
            {item.destacado ? 'Quitar' : 'Destacar'}
          </button>
        </td>
        <td>
          <div className="accionesFila">
            <button className="btn secundario miniBoton" type="button" onClick={() => verDetalle(item.alojamiento_id)}>
              Ver
            </button>
            <button className="btn secundario miniBoton" type="button" onClick={() => abrirEdicion(item)}>
              Editar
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
      titulo="Detalle de la publicación"
      onCerrar={() => setDetalle(null)}
      pie={<>
        <button
          className="btn secundario"
          type="button"
          onClick={() => alternarDestacado(detalle.alojamiento)}
        >
          {detalle.alojamiento.destacado ? 'Quitar destacado' : 'Destacar'}
        </button>
        <button className="btn" type="button" onClick={() => { setDetalle(null); abrirEdicion(detalle.alojamiento); }}>
          Editar publicación
        </button>
      </>}
    >
      <h3>{detalle.alojamiento.titulo}</h3>
      <p className="textoPequeno">
        {detalle.alojamiento.distrito_completo || detalle.alojamiento.distrito} ·
        {' '}{detalle.alojamiento.tipo_nombre || detalle.alojamiento.tipo} ·
        {' '}{precio(detalle.alojamiento.precio)}
      </p>
      <p>{detalle.alojamiento.descripcion}</p>
      <div className="detalleMetricas">
        {Object.entries(detalle.metricas).map(([clave, valor]) => <div className="metricaAdmin" key={clave}>
          <span>{clave}</span>
          <strong>{valor}</strong>
        </div>)}
      </div>
      <p className="textoPequeno">
        Arrendador: {detalle.alojamiento.arrendador_nombre || `Usuario #${detalle.alojamiento.arrendador_id}`}
        {' '}· {detalle.alojamiento.arrendador_correo || 'sin correo'}
      </p>
      <p className="textoPequeno">
        Políticas: {detalle.alojamiento.genero_aceptado || 'indiferente'} ·
        {' '}{detalle.alojamiento.publico_objetivo || 'todos'} ·
        {' '}{detalle.alojamiento.capacidad_max ? `hasta ${detalle.alojamiento.capacidad_max} personas` : 'sin capacidad declarada'}
      </p>
    </ModalAdmin>}

    {editando && form && <ModalAdmin
      titulo="Editar publicación"
      onCerrar={() => setEditando(null)}
      pie={<>
        <button className="btn texto" type="button" onClick={() => setEditando(null)}>Cancelar</button>
        <button className="btn" type="submit" form="formEditarAlojamiento">Guardar cambios</button>
      </>}
    >
      <form id="formEditarAlojamiento" className="formAdmin" onSubmit={guardarEdicion}>
        <label>Título
          <input
            required
            minLength={3}
            maxLength={150}
            value={form.titulo}
            onChange={(e) => setForm({ ...form, titulo: e.target.value })}
          />
        </label>
        <div className="filaAdmin">
          <label>Precio (S/)
            <input
              required
              type="number"
              min="1"
              step="0.01"
              value={form.precio}
              onChange={(e) => setForm({ ...form, precio: e.target.value })}
            />
          </label>
          <label>Estado
            <select
              value={form.estado}
              onChange={(e) => setForm({ ...form, estado: e.target.value })}
            >
              <option value="activo">Activo</option>
              <option value="inactivo">Inactivo</option>
              <option value="alquilado">Alquilado</option>
            </select>
          </label>
        </div>
        <div className="filaAdmin">
          <label>Género aceptado
            <select
              value={form.genero_aceptado}
              onChange={(e) => setForm({ ...form, genero_aceptado: e.target.value })}
            >
              <option value="indiferente">Indiferente</option>
              <option value="femenino">Solo damas</option>
              <option value="masculino">Solo varones</option>
              <option value="mixto">Damas y varones</option>
            </select>
          </label>
          <label>Público objetivo
            <select
              value={form.publico_objetivo}
              onChange={(e) => setForm({ ...form, publico_objetivo: e.target.value })}
            >
              <option value="todos">Todos</option>
              <option value="estudiantes">Estudiantes</option>
              <option value="trabajadores">Trabajadores</option>
              <option value="familias">Familias</option>
            </select>
          </label>
        </div>
        <label>Capacidad máxima
          <input
            type="number"
            min="1"
            max="20"
            value={form.capacidad_max}
            onChange={(e) => setForm({ ...form, capacidad_max: e.target.value })}
          />
        </label>
        <div className="casillasAdmin">
          <label className="casillaFiltro">
            <input
              type="checkbox"
              checked={form.destacado}
              onChange={(e) => setForm({ ...form, destacado: e.target.checked })}
            />
            Destacada
          </label>
          <label className="casillaFiltro">
            <input
              type="checkbox"
              checked={form.acepta_mascotas}
              onChange={(e) => setForm({ ...form, acepta_mascotas: e.target.checked })}
            />
            Acepta mascotas
          </label>
        </div>
        <label>Normas
          <textarea
            rows={3}
            maxLength={500}
            value={form.normas}
            onChange={(e) => setForm({ ...form, normas: e.target.value })}
          />
        </label>
      </form>
    </ModalAdmin>}
  </>;
}
