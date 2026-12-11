import React, { useEffect, useRef, useState } from 'react';
import { get, post, patch, del, subir } from '../../servicios/api.js';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import SelectorUbigeo from '../../componentes/ubigeo/SelectorUbigeo.jsx';
import CamaraFoto from '../../componentes/alojamientos/CamaraFoto.jsx';
import { useCatalogosAlojamiento } from '../../servicios/catalogos.js';
import { precio, nombreTipo } from '../../servicios/formato.js';

const inicial = {
  titulo: '',
  descripcion: '',
  precio: '',
  direccion: '',
  departamento_id: '',
  provincia_id: '',
  distrito_id: '',
  tipo_id: '',
  estado: 'activo',
  genero_aceptado: 'indiferente',
  publico_objetivo: 'todos',
  capacidad_max: '',
  edad_min: '',
  edad_max: '',
  acepta_parejas: '',
  acepta_mascotas: '',
  normas: '',
  comodidad_ids: [],
};

const GENERO_TEXTO = {
  femenino: 'Solo damas',
  masculino: 'Solo varones',
  mixto: 'Damas y varones',
  indiferente: '',
};

const PUBLICO_TEXTO = {
  estudiantes: 'Estudiantes',
  trabajadores: 'Trabajadores',
  familias: 'Familias',
  todos: '',
};

function resumenPoliticas(item) {
  const resumen = [];
  if (GENERO_TEXTO[item.genero_aceptado]) resumen.push(GENERO_TEXTO[item.genero_aceptado]);
  if (PUBLICO_TEXTO[item.publico_objetivo]) resumen.push(PUBLICO_TEXTO[item.publico_objetivo]);
  if (item.capacidad_max) resumen.push(`Hasta ${item.capacidad_max} personas`);
  if (item.acepta_mascotas === true) resumen.push('Acepta mascotas');
  return resumen;
}

function soloDosDigitos(valor) {
  return valor.replace(/\D/g, '').slice(0, 2);
}

const CAMPOS = [
  {
    clave: 'titulo',
    etiqueta: 'Título',
    tipo: 'text',
    ayuda: 'Entre 5 y 150 caracteres.',
    maxLength: 150,
    autoComplete: 'off',
  },
  {
    clave: 'descripcion',
    etiqueta: 'Descripción',
    tipo: 'text',
    ayuda: 'Describe el alojamiento, los servicios y las condiciones (mínimo 20 caracteres).',
    multilinea: true,
  },
  {
    clave: 'precio',
    etiqueta: 'Precio S/',
    tipo: 'number',
    ayuda: 'Monto mensual en soles, mayor que cero.',
  },
  {
    clave: 'direccion',
    etiqueta: 'Dirección',
    tipo: 'text',
    ayuda: 'Calle, número y referencia.',
    maxLength: 250,
    autoComplete: 'street-address',
  },
];

const ESTADOS = {
  activo: { texto: '✓ Activa', clase: 'activo' },
  inactivo: { texto: '— Inactiva', clase: 'inactivo' },
  alquilado: { texto: '✓ Alquilado', clase: 'activo' },
};

function comparacionPrecio(publicacion) {
  const promedio = Number(publicacion.precio_promedio_zona);
  if (!Number.isFinite(promedio) || promedio <= 0) return null;
  const diferencia = ((Number(publicacion.precio) - promedio) / promedio) * 100;
  if (diferencia > 10) {
    return { texto: `${Math.round(diferencia)}% sobre la zona`, clase: 'alto' };
  }
  if (diferencia < -10) {
    return { texto: `${Math.abs(Math.round(diferencia))}% bajo la zona`, clase: 'bajo' };
  }
  return { texto: 'En línea con la zona', clase: 'medio' };
}

function PanelDemanda({ panel, cargando }) {
  if (cargando) return <section className="panel panelDemanda">
    <p>Cargando demanda de tus publicaciones…</p>
  </section>;

  if (!panel) return null;

  return <section className="panel panelDemanda">
    <div className="demandaCabecera">
      <div>
        <p className="etiqueta">DEMANDA</p>
        <h2>Cómo responde tu catálogo</h2>
        <p className="ayudaCampo">
          Actividad real registrada por la plataforma. Solo se muestran conteos
          agregados, sin datos personales de los buscadores.
        </p>
      </div>
      <span className="demandaPeriodo">Últimos 7 días</span>
    </div>

    <div className="demandaResumen">
      <article>
        <strong>{panel.publicaciones_activas}</strong>
        <span>publicaciones activas</span>
      </article>
      <article>
        <strong>{panel.total_vistas_recientes}</strong>
        <span>vistas</span>
      </article>
      <article>
        <strong>{panel.total_contactos_recientes}</strong>
        <span>contactos</span>
      </article>
      <article>
        <strong>{panel.total_buscadores_compatibles}</strong>
        <span>buscadores compatibles</span>
      </article>
    </div>

    {panel.publicaciones.length === 0
      ? <p className="ayudaCampo">
        Publica un alojamiento para empezar a medir su demanda.
      </p>
      : <ul className="demandaLista">
        {panel.publicaciones.map((publicacion) => {
          const comparacion = comparacionPrecio(publicacion);
          const activa = publicacion.estado === 'activo';
          return <li className="demandaItem" key={publicacion.alojamiento_id}>
            <div className="demandaItemPrincipal">
              <strong>{publicacion.titulo}</strong>
              <span className={`chipEstado ${activa ? 'activo' : 'inactivo'}`}>
                {activa ? 'Activa' : 'Inactiva'}
              </span>
            </div>
            <div className="demandaMetricas">
              <span>
                <strong>{publicacion.vistas_recientes}</strong> vistas
                <small>{publicacion.vistas} en total</small>
              </span>
              <span>
                <strong>{publicacion.contactos_recientes}</strong> contactos
                <small>{publicacion.contactos} en total</small>
              </span>
              <span>
                <strong>{publicacion.buscadores_compatibles}</strong> buscadores
                compatibles
              </span>
            </div>
            <div className="demandaPrecio">
              <span className="demandaPrecioValor">
                {precio(publicacion.precio)} <small>/ mes</small>
              </span>
              {comparacion
                ? <span className={`comparacionPrecio ${comparacion.clase}`}>
                  {comparacion.texto} · promedio {precio(publicacion.precio_promedio_zona)}
                </span>
                : <span className="comparacionPrecio sinDatos">
                  Sin referencias comparables en la zona
                </span>}
            </div>
          </li>;
        })}
      </ul>}
  </section>;
}

function validarPublicacion(f, fotos) {
  const errores = {};
  if (f.titulo.trim().length < 5) {
    errores.titulo = 'Escribe un título de al menos 5 caracteres.';
  }
  if (f.descripcion.trim().length < 20) {
    errores.descripcion = 'Describe el alojamiento con al menos 20 caracteres.';
  }
  const monto = Number(f.precio);
  if (!Number.isFinite(monto) || monto <= 0) {
    errores.precio = 'Ingresa un precio mayor que cero.';
  }
  if (f.direccion.trim().length < 5) {
    errores.direccion = 'Ingresa la dirección del alojamiento.';
  }
  if (!f.distrito_id) {
    errores.ubicacion = 'Selecciona departamento, provincia y distrito.';
  }
  if (!f.tipo_id) {
    errores.tipo = 'Selecciona el tipo de alojamiento.';
  }
  if (f.capacidad_max !== '') {
    const capacidad = Number(f.capacidad_max);
    if (!Number.isInteger(capacidad) || capacidad < 1 || capacidad > 20) {
      errores.capacidad_max = 'Indica una capacidad entre 1 y 20 personas.';
    }
  }
  const validarEdad = (clave, etiqueta) => {
    if (f[clave] === '') return;
    const valor = Number(f[clave]);
    if (!Number.isInteger(valor) || valor < 18 || valor > 99) {
      errores[clave] = `${etiqueta} debe estar entre 18 y 99 años.`;
    }
  };
  validarEdad('edad_min', 'La edad mínima');
  validarEdad('edad_max', 'La edad máxima');
  if (
    !errores.edad_min
    && !errores.edad_max
    && f.edad_min !== ''
    && f.edad_max !== ''
    && Number(f.edad_min) > Number(f.edad_max)
  ) {
    errores.edad_max = 'La edad máxima debe ser mayor o igual a la mínima.';
  }
  if (f.normas.trim().length > 500) {
    errores.normas = 'Las normas no pueden superar los 500 caracteres.';
  }
  if (!fotos.length) {
    errores.foto = 'Selecciona al menos una foto de la habitación.';
  }
  return errores;
}

export default function MisAlojamientos() {
  const [f, setF] = useState(inicial);
  const [items, setItems] = useState([]);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');
  const [errores, setErrores] = useState({});
  const [intento, setIntento] = useState(0);
  const [fotos, setFotos] = useState([]);
  const [vistas, setVistas] = useState([]);
  const [demanda, setDemanda] = useState(null);
  const [cargandoDemanda, setCargandoDemanda] = useState(true);
  const [enviando, setEnviando] = useState(false);
  const [camaraAbierta, setCamaraAbierta] = useState(false);
  const refResumen = useRef(null);
  const urlsFotos = useRef([]);
  const catalogos = useCatalogosAlojamiento();

  async function cargar() {
    try {
      setItems(await get('/alojamientos/mis-publicaciones'));
    } catch (e) {
      setError(e.message);
    }
    await cargarDemanda();
  }

  async function cargarDemanda() {
    setCargandoDemanda(true);
    try {
      setDemanda(await get('/alojamientos/mis-publicaciones/demanda'));
    } catch {
      setDemanda(null);
    } finally {
      setCargandoDemanda(false);
    }
  }

  useEffect(() => { cargar(); }, []);

  useEffect(() => {
    if (!mensaje) return undefined;
    const temporizador = setTimeout(() => setMensaje(''), 4500);
    return () => clearTimeout(temporizador);
  }, [mensaje]);

  useEffect(() => {
    if (Object.keys(errores).length) refResumen.current?.focus();
  }, [intento]);

  useEffect(() => () => {
    urlsFotos.current.forEach((url) => URL.revokeObjectURL(url));
    urlsFotos.current = [];
  }, []);

  function elegirFotos(lista) {
    const archivos = Array.from(lista || []).slice(0, 4);
    urlsFotos.current.forEach((url) => URL.revokeObjectURL(url));
    const nuevas = archivos.map((archivo) => URL.createObjectURL(archivo));
    urlsFotos.current = nuevas;
    setFotos(archivos);
    setVistas(nuevas);
    setErrores((actual) => {
      if (!actual.foto) return actual;
      const { foto: _, ...resto } = actual;
      return resto;
    });
  }

  function quitarFoto(indice) {
    const url = vistas[indice];
    if (url) {
      URL.revokeObjectURL(url);
      urlsFotos.current = urlsFotos.current.filter((actual) => actual !== url);
    }
    setFotos((actual) => actual.filter((_, i) => i !== indice));
    setVistas((actual) => actual.filter((_, i) => i !== indice));
  }

  function agregarFotos(lista) {
    const nuevas = Array.from(lista || []);
    if (!nuevas.length) return;
    const espacio = 4 - fotos.length;
    if (espacio <= 0) return;
    const aceptadas = nuevas.slice(0, espacio);
    const urls = aceptadas.map((archivo) => URL.createObjectURL(archivo));
    urlsFotos.current = [...urlsFotos.current, ...urls];
    setFotos((actual) => [...actual, ...aceptadas]);
    setVistas((actual) => [...actual, ...urls]);
    setErrores((actual) => {
      if (!actual.foto) return actual;
      const { foto: _, ...resto } = actual;
      return resto;
    });
  }

  function actualizar(clave, valor) {
    setF((actual) => ({ ...actual, [clave]: valor }));
    setErrores((actual) => {
      if (!actual[clave]) return actual;
      const { [clave]: _, ...resto } = actual;
      return resto;
    });
  }

  function alternarComodidad(comodidadId) {
    setF((actual) => ({
      ...actual,
      comodidad_ids: actual.comodidad_ids.includes(comodidadId)
        ? actual.comodidad_ids.filter((id) => id !== comodidadId)
        : [...actual.comodidad_ids, comodidadId],
    }));
  }

  async function crear(e) {
    e.preventDefault();
    setError('');
    setMensaje('');
    const nuevos = validarPublicacion(f, fotos);
    setErrores(nuevos);
    setIntento((n) => n + 1);
    if (Object.keys(nuevos).length) return;

    setEnviando(true);
    try {
      const item = await post('/alojamientos', {
        titulo: f.titulo.trim(),
        descripcion: f.descripcion.trim(),
        precio: Number(f.precio),
        direccion: f.direccion.trim(),
        distrito_id: Number(f.distrito_id),
        ...(f.tipo_id === 'habitacion'
          ? { tipo: 'habitacion' }
          : { tipo_id: Number(f.tipo_id) }),
        estado: f.estado,
        genero_aceptado: f.genero_aceptado,
        publico_objetivo: f.publico_objetivo,
        capacidad_max: f.capacidad_max === '' ? null : Number(f.capacidad_max),
        edad_min: f.edad_min === '' ? null : Number(f.edad_min),
        edad_max: f.edad_max === '' ? null : Number(f.edad_max),
        acepta_parejas: f.acepta_parejas === '' ? null : f.acepta_parejas === 'si',
        acepta_mascotas: f.acepta_mascotas === '' ? null : f.acepta_mascotas === 'si',
        normas: f.normas.trim() || null,
        comodidad_ids: f.comodidad_ids,
      });
      for (const foto of fotos) {
        await subir(`/alojamientos/${item.alojamiento_id}/imagenes`, foto);
      }
      setMensaje(`Publicación guardada con ${fotos.length} ${fotos.length === 1 ? 'foto' : 'fotos'}. Ya aparece en el catálogo.`);
      setF(inicial);
      setErrores({});
      elegirFotos([]);
      await cargar();
    } catch (err) {
      setError(err.message);
    } finally {
      setEnviando(false);
    }
  }

  async function cambiarEstado(item) {
    try {
      await patch('/alojamientos/' + item.alojamiento_id, {
        estado: item.estado === 'activo' ? 'inactivo' : 'activo',
      });
      await cargar();
    } catch (e) {
      setError(e.message);
    }
  }

  async function quitar(item) {
    if (!confirm('¿Desactivar esta publicación?')) return;
    try {
      await del('/alojamientos/' + item.alojamiento_id);
      await cargar();
    } catch (e) {
      setError(e.message);
    }
  }

  const listaErrores = Object.values(errores);

  return <main className="contenedor seccion">
    <p className="etiqueta">ARRENDADORES</p>
    <h1>Gestionar alojamientos</h1>
    <Mensaje error={error} correcto={mensaje} />
    <PanelDemanda panel={demanda} cargando={cargandoDemanda} />
    <div className="dosColumnas">
      <section className="panel">
        <h2>Nueva publicación</h2>
        <form onSubmit={crear} noValidate aria-describedby="ayuda-formulario">
          <p className="ayudaCampo" id="ayuda-formulario">
            Los campos marcados con <span className="req" aria-hidden="true">*</span> son obligatorios.
          </p>

          {listaErrores.length > 0 && <div
            className="resumenErrores"
            role="alert"
            tabIndex={-1}
            ref={refResumen}
          >
            <span aria-hidden="true">⚠</span>
            <div>
              <strong>Revisa los campos marcados</strong>
              <ul>
                {listaErrores.map((texto) => <li key={texto}>{texto}</li>)}
              </ul>
            </div>
          </div>}

          {CAMPOS.map(({ clave, etiqueta, tipo, ayuda, multilinea, maxLength, autoComplete }) => {
            const invalido = Boolean(errores[clave]);
            const descrito = `ayuda-${clave}${invalido ? ` error-${clave}` : ''}`;
            return <div className="campoFormulario" key={clave}>
              <label htmlFor={`pub-${clave}`}>
                {etiqueta} <span className="req" aria-hidden="true">*</span>
              </label>
              {multilinea
                ? <textarea
                  id={`pub-${clave}`}
                  required
                  maxLength={300}
                  value={f[clave]}
                  aria-invalid={invalido ? 'true' : undefined}
                  aria-describedby={descrito}
                  onChange={e => actualizar(clave, e.target.value)}
                />
                : <input
                  id={`pub-${clave}`}
                  required
                  value={f[clave]}
                  type={tipo}
                  maxLength={maxLength}
                  min={clave === 'precio' ? '0.01' : undefined}
                  step={clave === 'precio' ? '0.01' : undefined}
                  autoComplete={autoComplete}
                  aria-invalid={invalido ? 'true' : undefined}
                  aria-describedby={descrito}
                  onChange={e => actualizar(clave, e.target.value)}
                />}
              <span className="ayudaCampo" id={`ayuda-${clave}`}>{ayuda}</span>
              {invalido && <p className="mensajeError" id={`error-${clave}`}>{errores[clave]}</p>}
            </div>;
          })}

          <div className="campoFormulario">
            <SelectorUbigeo
              departamentos={catalogos.departamentos}
              departamentoId={f.departamento_id}
              provinciaId={f.provincia_id}
              distritoId={f.distrito_id}
              requerido
              invalido={Boolean(errores.ubicacion)}
              descritoPor={errores.ubicacion ? 'error-ubicacion' : undefined}
              onCambio={(ubicacion) => {
                setF((actual) => ({
                  ...actual,
                  departamento_id: ubicacion.departamentoId,
                  provincia_id: ubicacion.provinciaId,
                  distrito_id: ubicacion.distritoId,
                }));
                setErrores((actual) => {
                  if (!actual.ubicacion) return actual;
                  const { ubicacion: _, ...resto } = actual;
                  return resto;
                });
              }}
            />
            {errores.ubicacion && <p className="mensajeError" id="error-ubicacion">{errores.ubicacion}</p>}
          </div>

          <div className="campoFormulario">
            <label htmlFor="pub-tipo">
              Tipo de alojamiento <span className="req" aria-hidden="true">*</span>
            </label>
            <select
              id="pub-tipo"
              required
              value={f.tipo_id}
              aria-invalid={errores.tipo ? 'true' : undefined}
              aria-describedby={`ayuda-tipo${errores.tipo ? ' error-tipo' : ''}`}
              onChange={e => actualizar('tipo_id', e.target.value)}
            >
              <option value="">Selecciona un tipo</option>
              {catalogos.tipos.map((tipo) => (
                <option key={tipo.tipo_id} value={tipo.tipo_id}>{tipo.nombre}</option>
              ))}
              {!catalogos.tipos.some((tipo) => tipo.codigo === 'habitacion') && (
                <option value="habitacion">Cuartos</option>
              )}
            </select>
            <span className="ayudaCampo" id="ayuda-tipo">
              Los tipos disponibles los administra la plataforma y pueden cambiar con el tiempo.
            </span>
            {errores.tipo && <p className="mensajeError" id="error-tipo">{errores.tipo}</p>}
          </div>

          <h3 className="subtituloFormulario">Políticas y condiciones</h3>
          <p className="ayudaCampo">
            Son opcionales y se muestran como información para los buscadores.
            No impiden que la publicación aparezca en el catálogo.
          </p>
          <div className="camposPoliticas">
            <div className="campoFormulario">
              <label htmlFor="pub-genero">Género aceptado</label>
              <select
                id="pub-genero"
                value={f.genero_aceptado}
                onChange={e => actualizar('genero_aceptado', e.target.value)}
              >
                <option value="indiferente">Indiferente</option>
                <option value="femenino">Solo damas</option>
                <option value="masculino">Solo varones</option>
                <option value="mixto">Damas y varones</option>
              </select>
            </div>

            <div className="campoFormulario">
              <label htmlFor="pub-publico">Público objetivo</label>
              <select
                id="pub-publico"
                value={f.publico_objetivo}
                onChange={e => actualizar('publico_objetivo', e.target.value)}
              >
                <option value="todos">Todos</option>
                <option value="estudiantes">Estudiantes</option>
                <option value="trabajadores">Trabajadores</option>
                <option value="familias">Familias</option>
              </select>
            </div>

            <div className="campoFormulario">
              <label htmlFor="pub-capacidad">Capacidad máxima</label>
              <input
                id="pub-capacidad"
                type="number"
                inputMode="numeric"
                min="1"
                max="20"
                placeholder="N.º de personas"
                value={f.capacidad_max}
                aria-invalid={errores.capacidad_max ? 'true' : undefined}
                aria-describedby={errores.capacidad_max ? 'error-capacidad' : undefined}
                onChange={e => actualizar('capacidad_max', e.target.value)}
              />
              {errores.capacidad_max && <p className="mensajeError" id="error-capacidad">{errores.capacidad_max}</p>}
            </div>

            <div className="campoFormulario">
              <label htmlFor="pub-parejas">Acepta parejas</label>
              <select
                id="pub-parejas"
                value={f.acepta_parejas}
                onChange={e => actualizar('acepta_parejas', e.target.value)}
              >
                <option value="">No especificado</option>
                <option value="si">Sí acepta</option>
                <option value="no">No acepta</option>
              </select>
            </div>

            <div className="campoFormulario">
              <label htmlFor="pub-mascotas">Acepta mascotas</label>
              <select
                id="pub-mascotas"
                value={f.acepta_mascotas}
                onChange={e => actualizar('acepta_mascotas', e.target.value)}
              >
                <option value="">No especificado</option>
                <option value="si">Sí acepta</option>
                <option value="no">No acepta</option>
              </select>
            </div>

            <div className="campoFormulario">
              <label htmlFor="pub-edad-min">Edad mínima</label>
              <input
                id="pub-edad-min"
                type="text"
                inputMode="numeric"
                maxLength={2}
                pattern="[0-9]{0,2}"
                placeholder="18"
                autoComplete="off"
                value={f.edad_min}
                aria-invalid={errores.edad_min ? 'true' : undefined}
                aria-describedby={errores.edad_min ? 'error-edad-min' : undefined}
                onChange={e => actualizar('edad_min', soloDosDigitos(e.target.value))}
              />
              {errores.edad_min && <p className="mensajeError" id="error-edad-min">{errores.edad_min}</p>}
            </div>

            <div className="campoFormulario">
              <label htmlFor="pub-edad-max">Edad máxima</label>
              <input
                id="pub-edad-max"
                type="text"
                inputMode="numeric"
                maxLength={2}
                pattern="[0-9]{0,2}"
                placeholder="99"
                autoComplete="off"
                value={f.edad_max}
                aria-invalid={errores.edad_max ? 'true' : undefined}
                aria-describedby={errores.edad_max ? 'error-edad-max' : undefined}
                onChange={e => actualizar('edad_max', soloDosDigitos(e.target.value))}
              />
              {errores.edad_max && <p className="mensajeError" id="error-edad-max">{errores.edad_max}</p>}
            </div>

            <div className="campoFormulario campoCompleto">
              <label htmlFor="pub-normas">Normas del alojamiento</label>
              <textarea
                id="pub-normas"
                rows={3}
                maxLength={500}
                placeholder="Ej.: no fumar dentro de la habitación, respetar el descanso después de las 22:00."
                value={f.normas}
                aria-invalid={errores.normas ? 'true' : undefined}
                aria-describedby={errores.normas ? 'error-normas' : 'ayuda-normas'}
                onChange={e => actualizar('normas', e.target.value)}
              />
              <span className="ayudaCampo" id="ayuda-normas">
                Hasta 500 caracteres. Se muestran en el detalle de la publicación.
              </span>
              {errores.normas && <p className="mensajeError" id="error-normas">{errores.normas}</p>}
            </div>

            <div className="campoFormulario campoCompleto">
              <span className="campoEtiqueta">Comodidades reales</span>
              {catalogos.comodidades.length > 0
                ? <div className="rejillaComodidades" role="group" aria-label="Comodidades del alojamiento">
                  {catalogos.comodidades.map((comodidad) => {
                    const marcada = f.comodidad_ids.includes(comodidad.comodidad_id);
                    return <label
                      key={comodidad.comodidad_id}
                      className={`opcionComodidad${marcada ? ' marcada' : ''}`}
                    >
                      <input
                        type="checkbox"
                        checked={marcada}
                        onChange={() => alternarComodidad(comodidad.comodidad_id)}
                      />
                      <span>{comodidad.nombre}</span>
                    </label>;
                  })}
                </div>
                : <p className="ayudaCampo">
                  No se pudieron cargar las comodidades. Puedes publicar sin marcarlas.
                </p>}
              <span className="ayudaCampo">
                Marca baño privado, amoblado, cocina u otras condiciones reales del inmueble.
              </span>
            </div>
          </div>

          <div className="campoFormulario">
            <span className="campoEtiqueta">
              Fotos de la habitación <span className="req" aria-hidden="true">*</span>
            </span>
            <div
              className={`campoArchivo ${errores.foto ? 'campoArchivoInvalido' : ''}`.trim()}
            >
              <label className="campoArchivoSeleccion" htmlFor="pub-foto">
                <span className="campoArchivoBoton" aria-hidden="true">Seleccionar archivos</span>
                <span className="campoArchivoNombre">
                  {fotos.length
                    ? `${fotos.length} de 4 fotos seleccionadas`
                    : 'Ningún archivo seleccionado'}
                </span>
                <input
                  id="pub-foto"
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  multiple
                  required
                  aria-required="true"
                  aria-label="Fotos de la habitación"
                  aria-invalid={errores.foto ? 'true' : undefined}
                  aria-describedby={`ayuda-foto${errores.foto ? ' error-foto' : ''}`}
                  onChange={(e) => {
                    elegirFotos(e.target.files);
                    e.target.value = '';
                  }}
                />
              </label>
              <button
                type="button"
                className="campoArchivoCamara"
                onClick={() => setCamaraAbierta(true)}
                disabled={fotos.length >= 4}
                title={fotos.length >= 4 ? 'Ya seleccionaste 4 fotos' : 'Tomar una foto con la cámara'}
              >
                <span aria-hidden="true">📷</span> Tomar foto
              </button>
            </div>
            <span className="ayudaCampo" id="ayuda-foto">
              Obligatoria. De 1 a 4 fotos en JPG, PNG o WebP, hasta 5 MB cada una.
              Puedes seleccionarlas o tomarlas con la cámara.
            </span>
            {errores.foto && <p className="mensajeError" id="error-foto">{errores.foto}</p>}
          </div>
          {vistas.length > 0 && <div className="vistasPrevias">
            {vistas.map((url, indice) => (
              <div className="vistaPreviaItem" key={url}>
                <img
                  className="vistaPrevia"
                  src={url}
                  alt={`Vista previa ${indice + 1} de la foto`}
                />
                <button
                  type="button"
                  className="quitarVista"
                  title="Eliminar foto"
                  aria-label={`Eliminar foto ${indice + 1}`}
                  onClick={() => quitarFoto(indice)}
                >
                  <span aria-hidden="true">×</span>
                </button>
              </div>
            ))}
          </div>}
          <button
            className="btn"
            type="submit"
            disabled={enviando}
            aria-busy={enviando ? 'true' : undefined}
          >
            {enviando ? 'Publicando…' : 'Publicar alojamiento'}
          </button>
        </form>
      </section>

      <section>
        <h2>Mis publicaciones</h2>
        {items.length === 0
          ? <div className="vacio">No tienes publicaciones todavía. Crea la primera con una foto para que los buscadores puedan verla.</div>
          : <div className="listaPublicaciones">
            {items.map(item => {
              const estado = ESTADOS[item.estado] || { texto: item.estado, clase: '' };
              const condiciones = resumenPoliticas(item);
              return <article className="panel mini publicacionItem" key={item.alojamiento_id}>
                <div className="miniaturaPublicacion">
                  {item.imagen_principal_id
                    ? <img src={`/api/alojamientos/imagenes/${item.imagen_principal_id}`} alt={`Foto de ${item.titulo}`} loading="lazy" />
                    : <span aria-hidden="true">⌂</span>}
                </div>
                <div className="publicacionDatos">
                  <h3>{item.titulo}</h3>
                  <p className="publicacionMeta">
                    {item.distrito_completo || item.distrito} · {nombreTipo(item)}
                  </p>
                  {condiciones.length > 0 && <p className="publicacionMeta publicacionCondiciones">
                    {condiciones.join(' · ')}
                  </p>}
                  <div className="publicacionEstado">
                    <span className={`chipEstado ${estado.clase}`}>{estado.texto}</span>
                    <span className="publicacionPrecio">{precio(item.precio)} <small>/ mes</small></span>
                  </div>
                  <div className="acciones">
                    <button
                      onClick={() => cambiarEstado(item)}
                      className="btn secundario"
                      type="button"
                      aria-label={`${item.estado === 'activo' ? 'Desactivar' : 'Activar'} ${item.titulo}`}
                    >
                      {item.estado === 'activo' ? 'Desactivar' : 'Activar'}
                    </button>
                    <button
                      className="btn peligro"
                      onClick={() => quitar(item)}
                      type="button"
                      aria-label={`Retirar ${item.titulo}`}
                    >Retirar</button>
                  </div>
                </div>
              </article>;
            })}
          </div>}
      </section>
    </div>
    {camaraAbierta && <CamaraFoto
      onCapturar={(archivo) => agregarFotos([archivo])}
      onCerrar={() => setCamaraAbierta(false)}
    />}
  </main>;
}
