import React, { useEffect, useState } from 'react';
import IconoWhatsApp from '../../componentes/comunes/IconoWhatsApp.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import SelectorUbigeo from '../../componentes/ubigeo/SelectorUbigeo.jsx';
import { get, put } from '../../servicios/api.js';
import { useCatalogosAlojamiento } from '../../servicios/catalogos.js';
import { enlaceWhatsApp, mensajeCompanero } from '../../servicios/whatsapp.js';
import { precio } from '../../servicios/formato.js';
import { useI18n } from '../../i18n/I18nContexto.jsx';

const ETIQUETAS_ESTADO = {
  activo: '✓ Activo',
  inactivo: '— Inactivo',
  pendiente: '◷ Pendiente',
};

const OPCIONES_VACIAS = {
  horarios: [],
  ocupaciones: [],
  generos: [],
  generos_preferidos: [],
};

const FILTROS_VACIOS = {
  edad_min: '',
  edad_max: '',
  genero: '',
  genero_preferido: '',
};

function soloDosDigitos(valor) {
  return valor.replace(/\D/g, '').slice(0, 2);
}

const vacio = {
  presupuesto_min: '0',
  presupuesto_max: '500',
  habito_ids: [],
  preferencia_ids: [],
  fuma: '',
  tiene_mascotas: '',
  horario: '',
  nivel_orden: '',
  ocupacion: '',
  genero: '',
  genero_preferido: '',
  edad: '',
  departamento_id: '',
  provincia_id: '',
  distrito_id: '',
  descripcion: '',
  estado: 'activo',
};

function aFormulario(perfil) {
  return {
    presupuesto_min: String(perfil.presupuesto_min ?? ''),
    presupuesto_max: String(perfil.presupuesto_max ?? ''),
    habito_ids: perfil.habito_ids ?? [],
    preferencia_ids: perfil.preferencia_ids ?? [],
    fuma: perfil.fuma === true ? 'si' : perfil.fuma === false ? 'no' : '',
    tiene_mascotas:
      perfil.tiene_mascotas === true ? 'si' : perfil.tiene_mascotas === false ? 'no' : '',
    horario: perfil.horario ?? '',
    nivel_orden: perfil.nivel_orden == null ? '' : String(perfil.nivel_orden),
    ocupacion: perfil.ocupacion ?? '',
    genero: perfil.genero ?? '',
    genero_preferido: perfil.genero_preferido ?? '',
    edad: perfil.edad == null ? '' : String(perfil.edad),
    departamento_id: '',
    provincia_id: '',
    distrito_id: perfil.distrito_id ?? '',
    descripcion: perfil.descripcion ?? '',
    estado: perfil.estado ?? 'activo',
  };
}

function aCuerpo(f) {
  return {
    presupuesto_min: Number(f.presupuesto_min),
    presupuesto_max: Number(f.presupuesto_max),
    habito_ids: f.habito_ids,
    preferencia_ids: f.preferencia_ids,
    fuma: f.fuma === '' ? null : f.fuma === 'si',
    tiene_mascotas: f.tiene_mascotas === '' ? null : f.tiene_mascotas === 'si',
    horario: f.horario || null,
    nivel_orden: f.nivel_orden === '' ? null : Number(f.nivel_orden),
    ocupacion: f.ocupacion || null,
    genero: f.genero || null,
    genero_preferido: f.genero_preferido || null,
    edad: f.edad === '' ? null : Number(f.edad),
    distrito_id: f.distrito_id === '' ? null : Number(f.distrito_id),
    descripcion: f.descripcion.trim() || null,
    estado: f.estado,
  };
}

function consultaCoincidencias(filtros) {
  const params = new URLSearchParams();
  if (filtros.edad_min !== '') params.set('edad_min', filtros.edad_min);
  if (filtros.edad_max !== '') params.set('edad_max', filtros.edad_max);
  if (filtros.genero) params.set('genero', filtros.genero);
  if (filtros.genero_preferido) params.set('genero_preferido', filtros.genero_preferido);
  const texto = params.toString();
  return texto ? `?${texto}` : '';
}

function etiquetaOpcion(lista, valor) {
  if (!valor) return '';
  return lista?.find((opcion) => opcion.valor === valor)?.etiqueta || valor;
}

function resumenTipado(persona, opciones, t) {
  const partes = [];
  if (persona.fuma === true) partes.push(t('Fuma'));
  if (persona.fuma === false) partes.push(t('No fuma'));
  if (persona.tiene_mascotas === true) partes.push(t('Con mascotas'));
  if (persona.tiene_mascotas === false) partes.push(t('Sin mascotas'));
  if (persona.horario) partes.push(t(etiquetaOpcion(opciones.horarios, persona.horario)));
  if (persona.nivel_orden) partes.push(t('Nivel de orden') + ` ${persona.nivel_orden}/5`);
  if (persona.ocupacion) partes.push(t(etiquetaOpcion(opciones.ocupaciones, persona.ocupacion)));
  if (persona.edad) partes.push(t('{edad} años', { edad: persona.edad }));
  if (persona.genero) partes.push(t(etiquetaOpcion(opciones.generos, persona.genero)));
  if (persona.genero_preferido) {
    partes.push(t('Convive con: {genero}', { genero: t(etiquetaOpcion(opciones.generos_preferidos, persona.genero_preferido)) }));
  }
  if (persona.distrito_completo) partes.push(persona.distrito_completo);
  return partes.join(' · ');
}

function montos(valor) {
  return precio(valor);
}

function EtiquetasCatalogo({ nombres, legado }) {
  const { t } = useI18n();
  if (nombres?.length) {
    return (
      <div className="etiquetasPerfil">
        {nombres.map((nombre) => <span key={nombre}>{t(nombre)}</span>)}
      </div>
    );
  }
  return <>{legado ? t(legado) : t('Sin especificar')}</>;
}

function AvatarPersona({ persona }) {
  const [fallo, setFallo] = useState(false);
  const inicial = (persona.nombre_completo || '?').charAt(0).toUpperCase();

  if (!persona.foto_url || fallo) {
    return <span className="avatarContacto" aria-hidden="true">{inicial}</span>;
  }

  return <span className="avatarContacto" aria-hidden="true">
    <img
      src={persona.foto_url}
      alt=""
      loading="lazy"
      onError={() => setFallo(true)}
    />
  </span>;
}

export default function Companeros() {
  const { t } = useI18n();
  const [f, setF] = useState(vacio);
  const [perfil, setPerfil] = useState(null);
  const [editando, setEditando] = useState(true);
  const [cargando, setCargando] = useState(true);
  const [coincidencias, setCoincidencias] = useState([]);
  const [buscando, setBuscando] = useState(false);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');
  const [catalogos, setCatalogos] = useState({ habitos: [], preferencias: [] });
  const [opciones, setOpciones] = useState(OPCIONES_VACIAS);
  const [filtros, setFiltros] = useState(FILTROS_VACIOS);
  const ubigeo = useCatalogosAlojamiento();

  useEffect(() => {
    let vigente = true;
    get('/companeros/catalogos')
      .then((datos) => {
        if (!vigente) return;
        setCatalogos({
          habitos: datos.habitos || [],
          preferencias: datos.preferencias || [],
        });
        setOpciones({ ...OPCIONES_VACIAS, ...(datos.opciones || {}) });
      })
      .catch(() => { /* El formulario sigue aceptando los campos tipados. */ });
    return () => { vigente = false; };
  }, []);

  useEffect(() => {
    let vigente = true;
    get('/companeros/mi-perfil')
      .then((datos) => {
        if (!vigente) return;
        setPerfil(datos);
        setF(aFormulario(datos));
        setEditando(false);
      })
      .catch(() => { if (vigente) setEditando(true); })
      .finally(() => { if (vigente) setCargando(false); });
    return () => { vigente = false; };
  }, []);

  useEffect(() => {
    if (!mensaje) return undefined;
    const temporizador = setTimeout(() => setMensaje(''), 4500);
    return () => clearTimeout(temporizador);
  }, [mensaje]);

  useEffect(() => {
    if (!perfil || perfil.estado !== 'activo') {
      setCoincidencias([]);
      return undefined;
    }
    buscarCoincidencias(FILTROS_VACIOS);
    return undefined;
  }, [perfil]);

  function alternarCatalogo(campo, identificador) {
    setF((actual) => {
      const seleccion = new Set(actual[campo]);
      if (seleccion.has(identificador)) seleccion.delete(identificador);
      else seleccion.add(identificador);
      return { ...actual, [campo]: [...seleccion] };
    });
  }

  async function guardar(e) {
    e.preventDefault();
    setError('');
    setMensaje('');
    const cuerpo = aCuerpo(f);
    if (!Number.isFinite(cuerpo.presupuesto_min) || !Number.isFinite(cuerpo.presupuesto_max)) {
      return setError(t('Ingresa un presupuesto válido.'));
    }
    if (cuerpo.presupuesto_max < cuerpo.presupuesto_min) {
      return setError(t('El presupuesto máximo debe ser mayor o igual al mínimo.'));
    }
    if (cuerpo.descripcion && cuerpo.descripcion.length < 10) {
      return setError(t('La descripción debe tener al menos 10 caracteres.'));
    }
    try {
      const guardado = await put('/companeros/mi-perfil', cuerpo);
      setPerfil(guardado);
      setF(aFormulario(guardado));
      setFiltros(FILTROS_VACIOS);
      setEditando(false);
      setMensaje(t(perfil ? 'Perfil actualizado correctamente.' : 'Perfil creado correctamente.'));
    } catch (err) {
      setError(err.message);
    }
  }

  function editar() {
    setMensaje('');
    setError('');
    setF(aFormulario(perfil));
    setEditando(true);
  }

  function cancelar() {
    setMensaje('');
    setError('');
    setF(aFormulario(perfil));
    setEditando(false);
  }

  async function buscarCoincidencias(criterios = filtros) {
    setError('');
    setBuscando(true);
    try {
      setCoincidencias(await get('/companeros/coincidencias' + consultaCoincidencias(criterios)));
    } catch (err) {
      setError(err.message);
    } finally {
      setBuscando(false);
    }
  }

  function aplicarFiltros(evento) {
    evento.preventDefault();
    if (
      filtros.edad_min !== ''
      && filtros.edad_max !== ''
      && Number(filtros.edad_min) > Number(filtros.edad_max)
    ) {
      return setError(t('La edad mínima no puede superar a la edad máxima.'));
    }
    buscarCoincidencias(filtros);
  }

  function limpiarFiltros() {
    setFiltros(FILTROS_VACIOS);
    buscarCoincidencias(FILTROS_VACIOS);
  }

  if (cargando) {
    return <main className="contenedor seccion"><p>{t('Cargando tu perfil de convivencia…')}</p></main>;
  }

  return <main className="contenedor seccion">
    <p className="etiqueta">{t('COMPARTIR VIVIENDA')}</p>
    <h1>{t('Mi perfil de convivencia')}</h1>
    <Mensaje error={error} correcto={mensaje} />

    <div className="perfilConvivencia">
      <section>
        {perfil && !editando
          ? <article className="panel resumenPerfil">
            <div className="resumenCabecera">
              <span className="resumenIcono" aria-hidden="true">✓</span>
              <div>
                <p className="etiqueta">{t('PERFIL GUARDADO')}</p>
                <h2>{t('Tu perfil de convivencia está listo')}</h2>
              </div>
              <span className={`chipEstado ${perfil.estado}`}>
                {t(ETIQUETAS_ESTADO[perfil.estado] || perfil.estado)}
              </span>
            </div>
            <dl className="resumenDatos">
              <div>
                <dt>{t('Presupuesto')}</dt>
                <dd>{montos(perfil.presupuesto_min)} — {montos(perfil.presupuesto_max)}</dd>
              </div>
              <div>
                <dt>{t('Hábitos y pasatiempos')}</dt>
                <dd><EtiquetasCatalogo nombres={perfil.habito_nombres} legado={perfil.habitos} /></dd>
              </div>
              <div>
                <dt>{t('Preferencias')}</dt>
                <dd><EtiquetasCatalogo nombres={perfil.preferencia_nombres} legado={perfil.preferencias} /></dd>
              </div>
              <div>
                <dt>{t('Estilo de vida')}</dt>
                <dd>{resumenTipado(perfil, opciones, t) || t('Sin especificar')}</dd>
              </div>
              <div>
                <dt>{t('Descripción')}</dt>
                <dd>{perfil.descripcion || t('Sin descripción')}</dd>
              </div>
            </dl>
            <div className="acciones">
              <button className="btn secundario" type="button" onClick={editar}>{t('Editar perfil')}</button>
              <button className="btn" type="button" onClick={buscarCoincidencias} disabled={buscando}>
                {t(buscando ? 'Buscando…' : 'Buscar coincidencias')}
              </button>
            </div>
          </article>
          : <article className="panel">
            <h2>{t(perfil ? 'Editar perfil de convivencia' : 'Crea tu perfil de convivencia')}</h2>
            <p>{t('Completa tus datos para encontrar personas con un presupuesto, hábitos y estilo de vida compatibles.')}</p>
            <form onSubmit={guardar}>
              <div className="camposPerfil">
                <label>{t('Presupuesto mínimo S/')}
                  <input
                    type="number"
                    inputMode="decimal"
                    min="0"
                    step="0.01"
                    required
                    value={f.presupuesto_min}
                    onChange={(e) => setF({ ...f, presupuesto_min: e.target.value })}
                  />
                </label>
                <label>{t('Presupuesto máximo S/')}
                  <input
                    type="number"
                    inputMode="decimal"
                    min="0"
                    step="0.01"
                    required
                    value={f.presupuesto_max}
                    onChange={(e) => setF({ ...f, presupuesto_max: e.target.value })}
                  />
                </label>
                <label>{t('¿Fumas?')}
                  <select value={f.fuma} onChange={(e) => setF({ ...f, fuma: e.target.value })}>
                    <option value="">{t('Sin especificar')}</option>
                    <option value="no">{t('No')}</option>
                    <option value="si">{t('Sí')}</option>
                  </select>
                </label>
                <label>{t('¿Tienes mascotas?')}
                  <select value={f.tiene_mascotas} onChange={(e) => setF({ ...f, tiene_mascotas: e.target.value })}>
                    <option value="">{t('Sin especificar')}</option>
                    <option value="no">{t('No')}</option>
                    <option value="si">{t('Sí')}</option>
                  </select>
                </label>
                <label>{t('Horario')}
                  <select value={f.horario} onChange={(e) => setF({ ...f, horario: e.target.value })}>
                    <option value="">{t('Sin especificar')}</option>
                    {opciones.horarios.map((o) => <option key={o.valor} value={o.valor}>{t(o.etiqueta)}</option>)}
                  </select>
                </label>
                <label>{t('Nivel de orden')}
                  <select value={f.nivel_orden} onChange={(e) => setF({ ...f, nivel_orden: e.target.value })}>
                    <option value="">{t('Sin especificar')}</option>
                    <option value="1">{t('1 · Muy flexible')}</option>
                    <option value="2">{t('2 · Relajado')}</option>
                    <option value="3">{t('3 · Equilibrado')}</option>
                    <option value="4">{t('4 · Ordenado')}</option>
                    <option value="5">{t('5 · Muy ordenado')}</option>
                  </select>
                </label>
                <label>{t('Ocupación')}
                  <select value={f.ocupacion} onChange={(e) => setF({ ...f, ocupacion: e.target.value })}>
                    <option value="">{t('Sin especificar')}</option>
                    {opciones.ocupaciones.map((o) => <option key={o.valor} value={o.valor}>{t(o.etiqueta)}</option>)}
                  </select>
                </label>
                <label>{t('Edad')}
                  <input
                    type="text"
                    inputMode="numeric"
                    maxLength={2}
                    pattern="[0-9]{0,2}"
                    autoComplete="off"
                    placeholder={t('Opcional')}
                    value={f.edad}
                    onChange={(e) => setF({ ...f, edad: soloDosDigitos(e.target.value) })}
                  />
                </label>
                <label>{t('Género')}
                  <select value={f.genero} onChange={(e) => setF({ ...f, genero: e.target.value })}>
                    <option value="">{t('Sin especificar')}</option>
                    {opciones.generos.map((o) => <option key={o.valor} value={o.valor}>{t(o.etiqueta)}</option>)}
                  </select>
                </label>
                <label>{t('Convivo mejor con')}
                  <select value={f.genero_preferido} onChange={(e) => setF({ ...f, genero_preferido: e.target.value })}>
                    <option value="">{t('Sin especificar')}</option>
                    {opciones.generos_preferidos.map((o) => <option key={o.valor} value={o.valor}>{t(o.etiqueta)}</option>)}
                  </select>
                </label>
                <SelectorUbigeo
                  departamentos={ubigeo.departamentos}
                  departamentoId={f.departamento_id}
                  provinciaId={f.provincia_id}
                  distritoId={f.distrito_id}
                  etiqueta={t('Distrito de referencia')}
                  onCambio={(ubicacion) => setF((actual) => ({
                    ...actual,
                    departamento_id: ubicacion.departamentoId,
                    provincia_id: ubicacion.provinciaId,
                    distrito_id: ubicacion.distritoId,
                  }))}
                />
              </div>

              <fieldset className="grupoPerfil">
                <legend>{t('Hábitos y pasatiempos')}</legend>
                <p className="textoPequeno">{t('Selecciona las opciones que describan tu día a día.')}</p>
                <div className="opcionesPerfil">
                  {catalogos.habitos.map((habito) => <label
                    key={habito.habito_id}
                    className={`opcionPerfil ${f.habito_ids.includes(habito.habito_id) ? 'activa' : ''}`}
                  >
                    <input
                      type="checkbox"
                      checked={f.habito_ids.includes(habito.habito_id)}
                      onChange={() => alternarCatalogo('habito_ids', habito.habito_id)}
                    />
                    <span>{t(habito.nombre)}</span>
                  </label>)}
                </div>
              </fieldset>

              <fieldset className="grupoPerfil">
                <legend>{t('Preferencias de convivencia')}</legend>
                <div className="opcionesPerfil">
                  {catalogos.preferencias.map((preferencia) => <label
                    key={preferencia.preferencia_id}
                    className={`opcionPerfil ${f.preferencia_ids.includes(preferencia.preferencia_id) ? 'activa' : ''}`}
                  >
                    <input
                      type="checkbox"
                      checked={f.preferencia_ids.includes(preferencia.preferencia_id)}
                      onChange={() => alternarCatalogo('preferencia_ids', preferencia.preferencia_id)}
                    />
                    <span>{t(preferencia.nombre)}</span>
                  </label>)}
                </div>
              </fieldset>

              <label>{t('Descripción')}
                <textarea
                  rows="4"
                  minLength={10}
                  maxLength={500}
                  value={f.descripcion}
                  onChange={(e) => setF({ ...f, descripcion: e.target.value })}
                  placeholder={t('Cuéntanos qué tipo de convivencia buscas (mínimo 10 caracteres).')}
                />
                <small className="contadorDescripcion">{f.descripcion.length}/500</small>
              </label>

              <label>{t('Estado')}
                <select value={f.estado} onChange={(e) => setF({ ...f, estado: e.target.value })}>
                  <option value="activo">{t('Activo')}</option>
                  <option value="inactivo">{t('Inactivo')}</option>
                </select>
              </label>

              <div className="acciones">
                <button className="btn" type="submit">{t('Guardar perfil')}</button>
                {perfil && <button className="btn secundario" type="button" onClick={cancelar}>{t('Cancelar')}</button>}
              </div>
            </form>
          </article>}

        {perfil && <section className="panel coincidenciasPanel">
          <div className="seccionTitulo">
            <div>
              <p className="etiqueta">{t('COINCIDENCIAS')}</p>
              <h2>{t('Personas compatibles')}</h2>
            </div>
            <span className="contadorCoincidencias" aria-label={t('{n} coincidencias', { n: coincidencias.length })}>
              {coincidencias.length}
            </span>
          </div>

          <form className="filtrosCoincidencias" onSubmit={aplicarFiltros}>
            <label>{t('Edad mínima')}
              <input
                type="text"
                inputMode="numeric"
                maxLength={2}
                pattern="[0-9]{0,2}"
                placeholder="18"
                value={filtros.edad_min}
                onChange={(e) => setFiltros({ ...filtros, edad_min: soloDosDigitos(e.target.value) })}
              />
            </label>
            <label>{t('Edad máxima')}
              <input
                type="text"
                inputMode="numeric"
                maxLength={2}
                pattern="[0-9]{0,2}"
                placeholder="99"
                value={filtros.edad_max}
                onChange={(e) => setFiltros({ ...filtros, edad_max: soloDosDigitos(e.target.value) })}
              />
            </label>
            <label>{t('Género')}
              <select
                value={filtros.genero}
                onChange={(e) => setFiltros({ ...filtros, genero: e.target.value })}
              >
                <option value="">{t('Cualquier género')}</option>
                {opciones.generos.map((o) => <option key={o.valor} value={o.valor}>{t(o.etiqueta)}</option>)}
              </select>
            </label>
            <label>{t('Busca convivir con')}
              <select
                value={filtros.genero_preferido}
                onChange={(e) => setFiltros({ ...filtros, genero_preferido: e.target.value })}
              >
                <option value="">{t('Cualquier preferencia')}</option>
                {opciones.generos_preferidos.map((o) => <option key={o.valor} value={o.valor}>{t(o.etiqueta)}</option>)}
              </select>
            </label>
            <div className="acciones">
              <button className="btn secundario" type="submit" disabled={buscando}>
                {t(buscando ? 'Buscando…' : 'Aplicar filtros')}
              </button>
              <button className="btn texto" type="button" onClick={limpiarFiltros}>{t('Limpiar filtros')}</button>
            </div>
          </form>

          {buscando && <p>{t('Buscando perfiles compatibles…')}</p>}
          {!buscando && coincidencias.length === 0
            ? <div className="vacio">
              <p><strong>{t('Aún no hay coincidencias.')}</strong></p>
              <p>{t('Cuando otro buscador registre un perfil con un presupuesto que se superponga al tuyo, aparecerá aquí con su perfil y su WhatsApp.')}</p>
            </div>
            : <div className="listaCoincidencias">
              {coincidencias.map((c) => {
                const enlace = c.telefono
                  ? enlaceWhatsApp(c.telefono, mensajeCompanero(c, perfil))
                  : null;
                const estiloVida = resumenTipado(c, opciones, t);
                return <article className="coincidencia" key={c.perfil_id}>
                  <div className="coincidenciaCabecera">
                    <AvatarPersona persona={c} />
                    <div>
                      <h3>{c.nombre_completo}</h3>
                      <p className="textoPequeno">
                        {montos(c.presupuesto_min)} — {montos(c.presupuesto_max)}
                        {c.distrito_completo ? ` · ${c.distrito_completo}` : ''}
                      </p>
                    </div>
                    <span className="nivelCompatibilidad" title={t('Afinidad por presupuesto, hábitos y preferencias')}>
                      {t('{n}% compatible', { n: c.compatibilidad })}
                    </span>
                  </div>
                  <div className="etiquetasPerfil">
                    {c.habito_nombres?.map((nombre) => <span key={nombre}>{t(nombre)}</span>)}
                    {c.preferencia_nombres?.map((nombre) => <span key={nombre}>{t('Prefiere: {nombre}', { nombre: t(nombre) })}</span>)}
                    {!c.habito_nombres?.length && c.habitos && <span>{t('Hábitos: {nombre}', { nombre: t(c.habitos) })}</span>}
                    {!c.preferencia_nombres?.length && c.preferencias && <span>{t('Prefiere: {nombre}', { nombre: t(c.preferencias) })}</span>}
                  </div>
                  {estiloVida && <p className="textoPequeno">{estiloVida}</p>}
                  {c.descripcion && <p className="textoCoincidencia">{c.descripcion}</p>}
                  {enlace
                    ? <a className="btn whatsapp" href={enlace} target="_blank" rel="noopener noreferrer">
                      <IconoWhatsApp /> {t('Contactar por WhatsApp')}
                    </a>
                    : <p className="aviso">{t('Esta persona aún no habilitó un número de contacto. Intenta más adelante.')}</p>}
                </article>;
              })}
            </div>}
        </section>}
      </section>
    </div>
  </main>;
}
