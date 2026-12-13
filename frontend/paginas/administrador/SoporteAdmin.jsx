import React, { useEffect, useState } from 'react';
import ModalAdmin from '../../componentes/administrador/ModalAdmin.jsx';
import PaginacionAdmin from '../../componentes/administrador/PaginacionAdmin.jsx';
import TablaAdmin from '../../componentes/administrador/TablaAdmin.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import { get, patch, post } from '../../servicios/api.js';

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

const FAQ_VACIA = {
  pregunta: '',
  respuesta: '',
  categoria: 'General',
  palabras: '',
  orden: 10,
  activo: true,
};

function fecha(valor) {
  if (!valor) return '—';
  return new Date(valor).toLocaleString('es-PE');
}

export default function SoporteAdmin() {
  const [vista, setVista] = useState('mensajes');

  // Mensajes
  const [estado, setEstado] = useState('');
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState({ items: [], total: 0 });
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');
  const [detalle, setDetalle] = useState(null);
  const [form, setForm] = useState({ estado: 'nuevo', respuesta: '' });
  const [guardando, setGuardando] = useState(false);

  // Preguntas del bot
  const [faqs, setFaqs] = useState([]);
  const [cargandoFaqs, setCargandoFaqs] = useState(false);
  const [errorFaqs, setErrorFaqs] = useState('');
  const [mensajeFaqs, setMensajeFaqs] = useState('');
  const [editandoFaq, setEditandoFaq] = useState(null);
  const [formFaq, setFormFaq] = useState(FAQ_VACIA);
  const [guardandoFaq, setGuardandoFaq] = useState(false);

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

  async function cargarFaqs() {
    setCargandoFaqs(true);
    setErrorFaqs('');
    try {
      setFaqs(await get('/administracion/soporte/faqs'));
    } catch (e) {
      setErrorFaqs(e.message);
    } finally {
      setCargandoFaqs(false);
    }
  }

  useEffect(() => { cargar(); }, [pagina, estado]);
  useEffect(() => {
    if (vista === 'faqs') cargarFaqs();
  }, [vista]);

  useEffect(() => {
    if (!mensaje) return undefined;
    const temporizador = setTimeout(() => setMensaje(''), 4000);
    return () => clearTimeout(temporizador);
  }, [mensaje]);

  useEffect(() => {
    if (!mensajeFaqs) return undefined;
    const temporizador = setTimeout(() => setMensajeFaqs(''), 4000);
    return () => clearTimeout(temporizador);
  }, [mensajeFaqs]);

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

  function abrirNuevaFaq() {
    setEditandoFaq({ nuevo: true });
    setFormFaq(FAQ_VACIA);
  }

  function abrirEdicionFaq(faq) {
    setEditandoFaq(faq);
    setFormFaq({
      pregunta: faq.pregunta,
      respuesta: faq.respuesta,
      categoria: faq.categoria,
      palabras: (faq.palabras || []).join(', '),
      orden: faq.orden,
      activo: faq.activo,
    });
  }

  async function guardarFaq(evento) {
    evento.preventDefault();
    setErrorFaqs('');
    setGuardandoFaq(true);
    const cuerpo = {
      pregunta: formFaq.pregunta,
      respuesta: formFaq.respuesta,
      categoria: formFaq.categoria,
      palabras: formFaq.palabras
        .split(',')
        .map((palabra) => palabra.trim())
        .filter(Boolean),
      orden: Number(formFaq.orden) || 0,
      activo: Boolean(formFaq.activo),
    };
    try {
      if (editandoFaq?.faq_id) {
        await patch(
          `/administracion/soporte/faqs/${editandoFaq.faq_id}`,
          cuerpo,
        );
      } else {
        await post('/administracion/soporte/faqs', cuerpo);
      }
      setEditandoFaq(null);
      setMensajeFaqs('Pregunta del bot guardada.');
      await cargarFaqs();
    } catch (e) {
      setErrorFaqs(e.message);
    } finally {
      setGuardandoFaq(false);
    }
  }

  async function alternarFaq(faq) {
    setErrorFaqs('');
    try {
      await patch(`/administracion/soporte/faqs/${faq.faq_id}`, {
        activo: !faq.activo,
      });
      setMensajeFaqs(faq.activo ? 'Pregunta desactivada.' : 'Pregunta activada.');
      await cargarFaqs();
    } catch (e) {
      setErrorFaqs(e.message);
    }
  }

  return <>
    <div className="adminSubTabs" role="tablist" aria-label="Secciones de soporte">
      <button
        type="button"
        role="tab"
        aria-selected={vista === 'mensajes'}
        className={vista === 'mensajes' ? 'activo' : ''}
        onClick={() => setVista('mensajes')}
      >Mensajes recibidos</button>
      <button
        type="button"
        role="tab"
        aria-selected={vista === 'faqs'}
        className={vista === 'faqs' ? 'activo' : ''}
        onClick={() => setVista('faqs')}
      >Preguntas del bot</button>
    </div>

    <Mensaje
      error={vista === 'mensajes' ? error : errorFaqs}
      correcto={vista === 'mensajes' ? mensaje : mensajeFaqs}
    />

    {vista === 'mensajes' && <>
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
    </>}

    {vista === 'faqs' && <>
      <div className="seccionTitulo soporteFaqTitulo">
        <div>
          <p className="etiqueta">ASISTENTE VIRTUAL</p>
          <h2>Preguntas y respuestas del bot</h2>
          <p className="textoPequeno">
            Lo que edites aquí se refleja en el chat público. Las preguntas
            inactivas dejan de responderse.
          </p>
        </div>
        <button className="btn" type="button" onClick={abrirNuevaFaq}>
          Nueva pregunta
        </button>
      </div>

      <TablaAdmin
        columnas={['Pregunta', 'Categoría', 'Palabras clave', 'Orden', 'Estado', 'Acciones']}
        cargando={cargandoFaqs}
        vacio={!faqs.length ? 'No hay preguntas configuradas.' : ''}
      >
        {faqs.map((faq) => <tr key={faq.faq_id}>
          <td>
            <strong>{faq.pregunta}</strong>
            <span className="textoPequeno">{faq.respuesta.slice(0, 110)}…</span>
          </td>
          <td>{faq.categoria}</td>
          <td className="soportePalabras">{(faq.palabras || []).join(', ') || '—'}</td>
          <td>{faq.orden}</td>
          <td><span className={`chipEstado ${faq.activo ? 'activo' : 'inactivo'}`}>{faq.activo ? 'Activa' : 'Inactiva'}</span></td>
          <td>
            <div className="accionesFila">
              <button className="btn secundario miniBoton" type="button" onClick={() => abrirEdicionFaq(faq)}>
                Editar
              </button>
              <button className="btn secundario miniBoton" type="button" onClick={() => alternarFaq(faq)}>
                {faq.activo ? 'Desactivar' : 'Activar'}
              </button>
            </div>
          </td>
        </tr>)}
      </TablaAdmin>
    </>}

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

    {editandoFaq && <ModalAdmin
      titulo={editandoFaq.faq_id ? 'Editar pregunta del bot' : 'Nueva pregunta del bot'}
      onCerrar={() => setEditandoFaq(null)}
      pie={<>
        <button className="btn texto" type="button" onClick={() => setEditandoFaq(null)}>Cancelar</button>
        <button className="btn" type="submit" form="formFaqAdmin" disabled={guardandoFaq}>
          {guardandoFaq ? 'Guardando…' : 'Guardar pregunta'}
        </button>
      </>}
    >
      <form id="formFaqAdmin" className="formAdmin" onSubmit={guardarFaq}>
        <label>Pregunta
          <input
            required
            minLength={5}
            maxLength={200}
            placeholder="¿Cómo busco un alojamiento?"
            value={formFaq.pregunta}
            onChange={(e) => setFormFaq({ ...formFaq, pregunta: e.target.value })}
          />
        </label>
        <label>Respuesta del bot
          <textarea
            required
            rows={5}
            minLength={10}
            maxLength={4000}
            value={formFaq.respuesta}
            onChange={(e) => setFormFaq({ ...formFaq, respuesta: e.target.value })}
          />
        </label>
        <div className="filaAdmin">
          <label>Categoría
            <input
              required
              minLength={2}
              maxLength={40}
              value={formFaq.categoria}
              onChange={(e) => setFormFaq({ ...formFaq, categoria: e.target.value })}
            />
          </label>
          <label>Orden
            <input
              type="number"
              min="0"
              max="999"
              value={formFaq.orden}
              onChange={(e) => setFormFaq({ ...formFaq, orden: e.target.value })}
            />
          </label>
        </div>
        <label>Palabras clave
          <input
            placeholder="buscar, alojamiento, filtros"
            value={formFaq.palabras}
            onChange={(e) => setFormFaq({ ...formFaq, palabras: e.target.value })}
          />
          <span className="textoPequeno">
            Sepáralas con comas. El bot las usa para reconocer la intención.
          </span>
        </label>
        <label className="casillaFiltro">
          <input
            type="checkbox"
            checked={formFaq.activo}
            onChange={(e) => setFormFaq({ ...formFaq, activo: e.target.checked })}
          />
          Pregunta activa en el chat
        </label>
      </form>
    </ModalAdmin>}
  </>;
}
