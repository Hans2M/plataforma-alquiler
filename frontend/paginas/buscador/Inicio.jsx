import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Tarjeta from '../../componentes/alojamientos/Tarjeta.jsx';
import HeroSecuencia from '../../componentes/inicio/HeroSecuencia.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import IconoPanel from '../../componentes/comunes/IconosPanel.jsx';
import SelectorUbigeo from '../../componentes/ubigeo/SelectorUbigeo.jsx';
import { get } from '../../servicios/api.js';
import { useCatalogosAlojamiento } from '../../servicios/catalogos.js';
import { useI18n } from '../../i18n/I18nContexto.jsx';

const VACIO = {
  departamento_id: '',
  provincia_id: '',
  distrito_id: '',
  tipo: '',
  precio_min: '',
  precio_max: '',
  dias: '',
  orden: 'recientes',
  genero_aceptado: '',
  publico_objetivo: '',
  comodidad_id: '',
};

const FECHAS = [
  ['', 'Cualquier fecha'],
  ['1', 'Últimas 24 h'],
  ['7', 'Última semana'],
  ['30', 'Último mes'],
];

const ORDENES = [
  ['recientes', 'Más recientes'],
  ['precio_asc', 'Menor precio'],
  ['precio_desc', 'Mayor precio'],
];

const LIMITE_PAGINA = 12;

function parametros(filtros) {
  const params = new URLSearchParams();
  Object.entries(filtros).forEach(([clave, valor]) => {
    if (valor === '' || valor === null || valor === undefined) return;
    // La API espera comodidad_ids como parámetro repetible.
    if (clave === 'comodidad_id') {
      params.set('comodidad_ids', valor);
      return;
    }
    params.set(clave, valor);
  });
  return params;
}

export default function Inicio({ usuario }) {
  const [f, setF] = useState(VACIO);
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [pagina, setPagina] = useState(1);
  const [hayMas, setHayMas] = useState(false);
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(false);
  const [cargandoMas, setCargandoMas] = useState(false);
  const [filtrosAbiertos, setFiltrosAbiertos] = useState(false);
  const [filtrosAplicados, setFiltrosAplicados] = useState(VACIO);
  const [paraTi, setParaTi] = useState(null);
  const [cargandoParaTi, setCargandoParaTi] = useState(false);
  const catalogos = useCatalogosAlojamiento();
  const { t } = useI18n();

  async function buscar(evento, filtros = f, paginaSolicitada = 1) {
    evento?.preventDefault();
    setError('');

    const minimo = Number(filtros.precio_min);
    const maximo = Number(filtros.precio_max);
    if (filtros.precio_min !== '' && filtros.precio_max !== '' && minimo > maximo) {
      return setError('El precio mínimo no puede superar al precio máximo.');
    }

    const primeraPagina = paginaSolicitada === 1;
    if (primeraPagina) {
      setFiltrosAplicados(filtros);
      setCargando(true);
    } else {
      setCargandoMas(true);
    }
    try {
      const params = parametros(filtros);
      params.set('limite', String(LIMITE_PAGINA));
      params.set('pagina', String(paginaSolicitada));
      const datos = await get('/alojamientos/catalogo?' + params);
      setItems((previos) => (
        primeraPagina ? datos.items : [...previos, ...datos.items]
      ));
      setTotal(datos.total);
      setPagina(datos.pagina);
      setHayMas(datos.hay_mas);
    } catch (e) {
      setError(e.message);
      if (primeraPagina) {
        setItems([]);
        setTotal(0);
        setHayMas(false);
      }
    } finally {
      setCargando(false);
      setCargandoMas(false);
    }
  }

  function cargarMas() {
    if (cargandoMas || !hayMas) return;
    buscar(null, filtrosAplicados, pagina + 1);
  }

  useEffect(() => { buscar(); }, []);

  useEffect(() => {
    if (!filtrosAbiertos) return undefined;
    const anterior = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    function alPresionar(evento) {
      if (evento.key === 'Escape') setFiltrosAbiertos(false);
    }
    document.addEventListener('keydown', alPresionar);
    return () => {
      document.body.style.overflow = anterior;
      document.removeEventListener('keydown', alPresionar);
    };
  }, [filtrosAbiertos]);

  useEffect(() => {
    const escritorio = window.matchMedia?.('(min-width: 651px)');
    if (!escritorio) return undefined;
    function alCambiar(evento) {
      if (evento.matches) setFiltrosAbiertos(false);
    }
    escritorio.addEventListener?.('change', alCambiar);
    return () => escritorio.removeEventListener?.('change', alCambiar);
  }, []);

  useEffect(() => {
    const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)');
    if (reduce?.matches) return undefined;
    const nodos = document.querySelectorAll('.revelarInicio');
    if (!nodos.length) return undefined;
    if (!('IntersectionObserver' in window)) {
      nodos.forEach((nodo) => nodo.classList.add('visible'));
      return undefined;
    }
    const observador = new IntersectionObserver((entradas) => {
      entradas.forEach((entrada) => {
        if (entrada.isIntersecting) {
          entrada.target.classList.add('visible');
          observador.unobserve(entrada.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -30px' });
    nodos.forEach((nodo) => observador.observe(nodo));
    return () => observador.disconnect();
  }, [paraTi, items.length]);

  function moverHero(evento) {
    if (evento.pointerType && evento.pointerType !== 'mouse') return;
    if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return;
    const rect = evento.currentTarget.getBoundingClientRect();
    const x = ((evento.clientX - rect.left) / rect.width - 0.5).toFixed(3);
    const y = ((evento.clientY - rect.top) / rect.height - 0.5).toFixed(3);
    evento.currentTarget.style.setProperty('--hero-x', x);
    evento.currentTarget.style.setProperty('--hero-y', y);
  }

  function salirHero(evento) {
    evento.currentTarget.style.setProperty('--hero-x', '0');
    evento.currentTarget.style.setProperty('--hero-y', '0');
  }

  useEffect(() => {
    if (usuario?.rol !== 'buscador') {
      setParaTi(null);
      return undefined;
    }
    let vigente = true;
    setCargandoParaTi(true);
    get('/alojamientos/recomendados?limite=3')
      .then((datos) => { if (vigente) setParaTi(datos); })
      .catch(() => { if (vigente) setParaTi(null); })
      .finally(() => { if (vigente) setCargandoParaTi(false); });
    return () => { vigente = false; };
  }, [usuario?.usuario_id, usuario?.rol]);

  function cambiar(campo, valor) {
    if (error) setError('');
    setF({ ...f, [campo]: valor });
  }

  function aplicar(cambios) {
    const siguientes = { ...f, ...cambios };
    setF(siguientes);
    buscar(null, siguientes);
  }

  function limpiar() {
    setF(VACIO);
    buscar(null, VACIO);
  }

  const hayFiltros = f.departamento_id !== '' || f.provincia_id !== '' || f.distrito_id !== ''
    || f.tipo !== '' || f.precio_min !== '' || f.precio_max !== '' || f.dias !== ''
    || f.orden !== 'recientes' || f.genero_aceptado !== ''
    || f.publico_objetivo !== '' || f.comodidad_id !== '';

  const filtrosActivos = [
    f.tipo,
    f.departamento_id || f.provincia_id || f.distrito_id ? 'ubicacion' : '',
    f.precio_min,
    f.precio_max,
    f.dias,
    f.orden === 'recientes' ? '' : f.orden,
    f.genero_aceptado,
    f.publico_objetivo,
    f.comodidad_id,
  ].filter(Boolean).length;

  function cambiarUbigeo(ubicacion) {
    aplicar({
      departamento_id: ubicacion.departamentoId,
      provincia_id: ubicacion.provinciaId,
      distrito_id: ubicacion.distritoId,
    });
  }

  return <>
    <section
      className={`hero ${filtrosAbiertos ? 'heroFiltrosAbiertos' : ''}`}
      onPointerMove={moverHero}
      onPointerLeave={salirHero}
    >
      <HeroSecuencia />
      <div className="heroFondo" aria-hidden="true">
        <span className="heroOrbe heroOrbeA" />
        <span className="heroOrbe heroOrbeB" />
        <span className="heroOrbe heroOrbeC" />
      </div>
      <div className="contenedor">
      <div className="etiqueta heroEntrada heroEntrada1">{t('Encuentra tu próximo espacio')}</div>
      <h1 className="heroEntrada heroEntrada2">{t('Tu nuevo alojamiento,')} <em>{t('más cerca.')}</em></h1>
      <p className="heroEntrada heroEntrada3">{t('Busca habitaciones, departamentos y casas, sin importar tu ocupación.')}</p>

      {filtrosAbiertos && <div
        className="fondoFiltros"
        aria-hidden="true"
        onClick={() => setFiltrosAbiertos(false)}
      />}

      <form
        className={`buscador heroEntrada heroEntrada4 ${filtrosAbiertos ? 'filtrosAbiertos' : ''}`}
        onSubmit={buscar}
        role="search"
        aria-label={t('Buscar alojamientos')}
      >
        <div className="buscadorCampos">
          <label className="campoBuscador campoCompleto">
            <span>{t('Tipo de alojamiento')}</span>
            <select
              aria-label={t('Tipo de alojamiento')}
              value={f.tipo}
              onChange={e => aplicar({ tipo: e.target.value })}
            >
              <option value="">{t('Todos los tipos')}</option>
              <option value="habitacion">{t('Cuartos')}</option>
              {catalogos.tipos.filter(tipo => tipo.codigo !== 'habitacion').map((tipo) => (
                <option key={tipo.tipo_id} value={tipo.codigo}>{t(tipo.nombre)}</option>
              ))}
            </select>
          </label>

          <div className="buscadorAcciones">
            <button className="btn buscadorBoton" type="submit">{t('Buscar')}</button>
            <button
              type="button"
              className="buscadorToggle"
              aria-expanded={filtrosAbiertos}
              aria-controls="filtrosBuscador"
              onClick={() => setFiltrosAbiertos(abiertos => !abiertos)}
            >
              <IconoPanel nombre="ajustes" tamano={17} />
              {t('Filtros')}
              {filtrosActivos > 0 && <span className="contadorFiltros">{filtrosActivos}</span>}
              <svg
                className="chevronFiltros"
                viewBox="0 0 24 24"
                width="16"
                height="16"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
                aria-hidden="true"
              >
                <path d="m6 9 6 6 6-6" />
              </svg>
            </button>
          </div>
        </div>

        <div className="buscadorFiltros" id="filtrosBuscador">
          <div className="filtrosCabecera">
            <strong>{t('Filtros')}</strong>
            <button
              type="button"
              className="cerrarFiltros"
              aria-label={t('Cerrar filtros')}
              onClick={() => setFiltrosAbiertos(false)}
            >×</button>
          </div>

          <div className="filtroGrupo filtroPrecios">
            <span className="buscadorEtiqueta">{t('Precio (S/)')}</span>
            <div className="preciosCampos">
              <input
                className="campoFiltro"
                aria-label={t('Precio mínimo')}
                type="number"
                inputMode="decimal"
                min="0"
                placeholder={t('Mín.')}
                value={f.precio_min}
                onChange={e => cambiar('precio_min', e.target.value)}
              />
              <span className="guionPrecio" aria-hidden="true">–</span>
              <input
                className="campoFiltro"
                aria-label={t('Precio máximo')}
                type="number"
                inputMode="decimal"
                min="0"
                placeholder={t('Máx.')}
                value={f.precio_max}
                onChange={e => cambiar('precio_max', e.target.value)}
              />
            </div>
          </div>

          <div className="filtroGrupo filtroUbigeo">
            <span className="buscadorEtiqueta">{t('Ubicación')}</span>
            <SelectorUbigeo
              variante="buscador"
              compacto
              departamentos={catalogos.departamentos}
              departamentoId={f.departamento_id}
              provinciaId={f.provincia_id}
              distritoId={f.distrito_id}
              onCambio={cambiarUbigeo}
            />
          </div>

          <label className="filtroGrupo filtroGenero">
            <span className="buscadorEtiqueta">{t('Género aceptado')}</span>
            <select
              aria-label={t('Género aceptado')}
              value={f.genero_aceptado}
              onChange={e => aplicar({ genero_aceptado: e.target.value })}
            >
              <option value="">{t('Cualquiera')}</option>
              <option value="femenino">{t('Acepta damas')}</option>
              <option value="masculino">{t('Acepta varones')}</option>
              <option value="mixto">{t('Mixto')}</option>
            </select>
          </label>

          <label className="filtroGrupo filtroPublico">
            <span className="buscadorEtiqueta">{t('Público')}</span>
            <select
              aria-label={t('Público objetivo')}
              value={f.publico_objetivo}
              onChange={e => aplicar({ publico_objetivo: e.target.value })}
            >
              <option value="">{t('Todos')}</option>
              <option value="estudiantes">{t('Estudiantes')}</option>
              <option value="trabajadores">{t('Trabajadores')}</option>
              <option value="familias">{t('Familias')}</option>
            </select>
          </label>

          <label className="filtroGrupo filtroComodidad">
            <span className="buscadorEtiqueta">{t('Comodidad')}</span>
            <select
              aria-label={t('Comodidad')}
              value={f.comodidad_id}
              onChange={e => aplicar({ comodidad_id: e.target.value })}
            >
              <option value="">{t('Cualquiera')}</option>
              {catalogos.comodidades.map((comodidad) => (
                <option key={comodidad.comodidad_id} value={comodidad.comodidad_id}>
                  {t(comodidad.nombre)}
                </option>
              ))}
            </select>
          </label>

          <div className="filtroGrupo filtroPublicado">
            <span className="buscadorEtiqueta" id="etiquetaPublicado">{t('Publicado')}</span>
            <div className="chipsFecha" role="group" aria-labelledby="etiquetaPublicado">
              {FECHAS.map(([valor, etiqueta]) => <button
                key={valor || 'todas'}
                type="button"
                className={`chipFiltro ${f.dias === valor ? 'activo' : ''}`}
                aria-pressed={f.dias === valor}
                onClick={() => aplicar({ dias: valor })}
              >{t(etiqueta)}</button>)}
            </div>
          </div>

          <label className="filtroGrupo filtroOrden">
            <span className="buscadorEtiqueta">{t('Ordenar por')}</span>
            <select
              aria-label={t('Ordenar por')}
              value={f.orden}
              onChange={e => aplicar({ orden: e.target.value })}
            >
              {ORDENES.map(([valor, etiqueta]) => (
                <option key={valor} value={valor}>{t(etiqueta)}</option>
              ))}
            </select>
          </label>

          <button type="button" className="limpiarFiltros" onClick={limpiar}>
            {t('Limpiar filtros')}
          </button>

          <div className="pieFiltros">
            <button
              type="button"
              className="btn ancho aplicarFiltros"
              onClick={() => setFiltrosAbiertos(false)}
            >
              {t('Ver resultados')}
            </button>
          </div>
        </div>
      </form>
    </div></section>

    {usuario?.rol === 'buscador' && (cargandoParaTi || paraTi) && (
      <section className="contenedor seccionParaTi revelarInicio">
        <div className="seccionTitulo">
          <div>
            <p className="etiqueta">{t('PARA TI')}</p>
            <h2>{t('Recomendado según tu perfil')}</h2>
          </div>
          {paraTi?.personalizado && (
            <Link className="enlacePerfil" to="/companeros">{t('Editar mi perfil')}</Link>
          )}
        </div>

        {cargandoParaTi
          ? <p>{t('Cargando recomendaciones…')}</p>
          : paraTi.personalizado
            ? paraTi.recomendaciones.length
              ? <div className="rejilla rejillaAnimada">
                {paraTi.recomendaciones.map(r => (
                  <Tarjeta
                    key={`para-ti-${r.alojamiento.alojamiento_id}`}
                    item={r.alojamiento}
                    puntaje={r.puntaje}
                    motivos={r.motivos}
                  />
                ))}
              </div>
              : <div className="vacio">
                <p>{t('Todavía no hay publicaciones compatibles con tu perfil. El catálogo completo sigue abajo para que lo explores.')}</p>
              </div>
            : <div className="avisoCatalogo">
              <div>
                <strong>{t('Completa tu perfil de convivencia')}</strong>
                <p>{t('Con tu presupuesto, distrito y preferencias ordenamos las publicaciones según lo que buscas.')}</p>
              </div>
              <Link className="btn secundario" to="/companeros">{t('Completar perfil')}</Link>
            </div>}
      </section>
    )}

    <section className="contenedor seccion revelarInicio">
      <div className="seccionTitulo">
        <div>
          <p className="etiqueta">{t('ALOJAMIENTOS')}</p>
          <h2>{t(hayFiltros ? 'Resultados de tu búsqueda' : 'Espacios disponibles')}</h2>
        </div>
        <p className="resultadosConteo" aria-live="polite">
          {cargando && !items.length
            ? t('Buscando…')
            : <><strong>{total}</strong> {t(total === 1 ? 'espacio' : 'espacios')}</>}
        </p>
      </div>

      {usuario?.rol === 'arrendador' && <div className="avisoCatalogo">
        <div>
          <strong>Estás explorando el catálogo público</strong>
          <p>Compara precios y características de otras publicaciones. El contacto directo está reservado a cuentas de buscador.</p>
        </div>
        <Link className="btn secundario" to="/mis-alojamientos">Mis alojamientos</Link>
      </div>}

      <Mensaje error={error} />
      {cargando && !items.length
        ? <p>{t('Cargando alojamientos…')}</p>
        : items.length
          ? <>
            <div className="rejilla rejillaAnimada">{items.map(i => <Tarjeta key={i.alojamiento_id} item={i} />)}</div>
            <div className="piePaginaCatalogo">
              <p className="textoPequeno">
                {t('Mostrando {n} de {total}', { n: items.length, total })}
              </p>
              {hayMas && <button
                className="btn secundario"
                type="button"
                onClick={cargarMas}
                disabled={cargandoMas}
              >
                {t(cargandoMas ? 'Cargando…' : 'Cargar más')}
              </button>}
            </div>
          </>
          : <div className="vacio">
            {hayFiltros
              ? <>
                <p>{t('No encontramos alojamientos con esos filtros. Prueba cambiando la ubicación o ampliando el precio.')}</p>
                <button className="btn secundario" type="button" onClick={limpiar}>{t('Limpiar filtros')}</button>
              </>
              : t('Aún no hay alojamientos publicados. Los arrendadores pueden crear el primero.')}
          </div>}
    </section>
  </>;
}
