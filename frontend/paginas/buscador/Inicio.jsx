import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Tarjeta from '../../componentes/alojamientos/Tarjeta.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import IconoPanel from '../../componentes/comunes/IconosPanel.jsx';
import SelectorUbigeo from '../../componentes/ubigeo/SelectorUbigeo.jsx';
import { get } from '../../servicios/api.js';
import { useCatalogosAlojamiento } from '../../servicios/catalogos.js';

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
  personas: '',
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
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(false);
  const [filtrosAbiertos, setFiltrosAbiertos] = useState(false);
  const [paraTi, setParaTi] = useState(null);
  const [cargandoParaTi, setCargandoParaTi] = useState(false);
  const catalogos = useCatalogosAlojamiento();

  async function buscar(evento, filtros = f) {
    evento?.preventDefault();
    setError('');

    const minimo = Number(filtros.precio_min);
    const maximo = Number(filtros.precio_max);
    if (filtros.precio_min !== '' && filtros.precio_max !== '' && minimo > maximo) {
      return setError('El precio mínimo no puede superar al precio máximo.');
    }

    setCargando(true);
    try {
      setItems(await get('/alojamientos?' + parametros(filtros)));
    } catch (e) {
      setError(e.message);
      setItems([]);
    } finally {
      setCargando(false);
    }
  }

  useEffect(() => { buscar(); }, []);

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
    || f.publico_objetivo !== '' || f.personas !== '' || f.comodidad_id !== '';

  const filtrosActivos = [
    f.tipo,
    f.departamento_id || f.provincia_id || f.distrito_id ? 'ubicacion' : '',
    f.precio_min,
    f.precio_max,
    f.dias,
    f.orden === 'recientes' ? '' : f.orden,
    f.genero_aceptado,
    f.publico_objetivo,
    f.personas,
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
    <section className="hero"><div className="contenedor">
      <div className="etiqueta">Encuentra tu próximo espacio</div>
      <h1>Tu nuevo alojamiento, <em>más cerca.</em></h1>
      <p>Busca habitaciones, departamentos y casas, sin importar tu ocupación.</p>

      <form
        className={`buscador ${filtrosAbiertos ? 'filtrosAbiertos' : ''}`}
        onSubmit={buscar}
        role="search"
        aria-label="Buscar alojamientos"
      >
        <div className="buscadorCampos">
          <label className="campoBuscador campoCompleto">
            <span>Tipo de alojamiento</span>
            <select
              aria-label="Tipo de alojamiento"
              value={f.tipo}
              onChange={e => aplicar({ tipo: e.target.value })}
            >
              <option value="">Todos los tipos</option>
              <option value="habitacion">Cuartos</option>
              {catalogos.tipos.filter(tipo => tipo.codigo !== 'habitacion').map((tipo) => (
                <option key={tipo.tipo_id} value={tipo.codigo}>{tipo.nombre}</option>
              ))}
            </select>
          </label>

          <div className="buscadorAcciones">
            <button className="btn buscadorBoton" type="submit">Buscar</button>
            <button
              type="button"
              className="buscadorToggle"
              aria-expanded={filtrosAbiertos}
              aria-controls="filtrosBuscador"
              onClick={() => setFiltrosAbiertos(abiertos => !abiertos)}
            >
              <IconoPanel nombre="ajustes" tamano={17} />
              Filtros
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
          <div className="filtroGrupo filtroPrecios">
            <span className="buscadorEtiqueta">Precio (S/)</span>
            <div className="preciosCampos">
              <input
                className="campoFiltro"
                aria-label="Precio mínimo"
                type="number"
                inputMode="decimal"
                min="0"
                placeholder="Mín."
                value={f.precio_min}
                onChange={e => cambiar('precio_min', e.target.value)}
              />
              <span className="guionPrecio" aria-hidden="true">–</span>
              <input
                className="campoFiltro"
                aria-label="Precio máximo"
                type="number"
                inputMode="decimal"
                min="0"
                placeholder="Máx."
                value={f.precio_max}
                onChange={e => cambiar('precio_max', e.target.value)}
              />
            </div>
          </div>

          <div className="filtroGrupo filtroUbigeo">
            <span className="buscadorEtiqueta">Ubicación</span>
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
            <span className="buscadorEtiqueta">Género aceptado</span>
            <select
              aria-label="Género aceptado"
              value={f.genero_aceptado}
              onChange={e => aplicar({ genero_aceptado: e.target.value })}
            >
              <option value="">Cualquiera</option>
              <option value="femenino">Acepta damas</option>
              <option value="masculino">Acepta varones</option>
              <option value="mixto">Mixto</option>
            </select>
          </label>

          <label className="filtroGrupo filtroPublico">
            <span className="buscadorEtiqueta">Público</span>
            <select
              aria-label="Público objetivo"
              value={f.publico_objetivo}
              onChange={e => aplicar({ publico_objetivo: e.target.value })}
            >
              <option value="">Todos</option>
              <option value="estudiantes">Estudiantes</option>
              <option value="trabajadores">Trabajadores</option>
              <option value="familias">Familias</option>
            </select>
          </label>

          <div className="filtroGrupo filtroPersonas">
            <label className="buscadorEtiqueta" htmlFor="filtro-personas">Personas</label>
            <input
              id="filtro-personas"
              className="campoFiltro"
              type="number"
              inputMode="numeric"
              min="1"
              max="20"
              placeholder="N.º"
              value={f.personas}
              onChange={e => cambiar('personas', e.target.value)}
              onBlur={e => aplicar({ personas: e.target.value })}
            />
          </div>

          <label className="filtroGrupo filtroComodidad">
            <span className="buscadorEtiqueta">Comodidad</span>
            <select
              aria-label="Comodidad"
              value={f.comodidad_id}
              onChange={e => aplicar({ comodidad_id: e.target.value })}
            >
              <option value="">Cualquiera</option>
              {catalogos.comodidades.map((comodidad) => (
                <option key={comodidad.comodidad_id} value={comodidad.comodidad_id}>
                  {comodidad.nombre}
                </option>
              ))}
            </select>
          </label>

          <div className="filtroGrupo filtroPublicado">
            <span className="buscadorEtiqueta" id="etiquetaPublicado">Publicado</span>
            <div className="chipsFecha" role="group" aria-labelledby="etiquetaPublicado">
              {FECHAS.map(([valor, etiqueta]) => <button
                key={valor || 'todas'}
                type="button"
                className={`chipFiltro ${f.dias === valor ? 'activo' : ''}`}
                aria-pressed={f.dias === valor}
                onClick={() => aplicar({ dias: valor })}
              >{etiqueta}</button>)}
            </div>
          </div>

          <label className="filtroGrupo filtroOrden">
            <span className="buscadorEtiqueta">Ordenar por</span>
            <select
              aria-label="Ordenar por"
              value={f.orden}
              onChange={e => aplicar({ orden: e.target.value })}
            >
              {ORDENES.map(([valor, etiqueta]) => (
                <option key={valor} value={valor}>{etiqueta}</option>
              ))}
            </select>
          </label>

          <button type="button" className="limpiarFiltros" onClick={limpiar}>
            Limpiar filtros
          </button>
        </div>
      </form>
    </div></section>

    {usuario?.rol === 'buscador' && (cargandoParaTi || paraTi) && (
      <section className="contenedor seccionParaTi">
        <div className="seccionTitulo">
          <div>
            <p className="etiqueta">PARA TI</p>
            <h2>Recomendado según tu perfil</h2>
          </div>
          {paraTi?.personalizado && (
            <Link className="enlacePerfil" to="/companeros">Editar mi perfil</Link>
          )}
        </div>

        {cargandoParaTi
          ? <p>Cargando recomendaciones…</p>
          : paraTi.personalizado
            ? paraTi.recomendaciones.length
              ? <div className="rejilla">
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
                <p>Todavía no hay publicaciones compatibles con tu perfil. El catálogo completo sigue abajo para que lo explores.</p>
              </div>
            : <div className="avisoCatalogo">
              <div>
                <strong>Completa tu perfil de convivencia</strong>
                <p>Con tu presupuesto, distrito y preferencias ordenamos las publicaciones según lo que buscas.</p>
              </div>
              <Link className="btn secundario" to="/companeros">Completar perfil</Link>
            </div>}
      </section>
    )}

    <section className="contenedor seccion">
      <div className="seccionTitulo">
        <div>
          <p className="etiqueta">ALOJAMIENTOS</p>
          <h2>{hayFiltros ? 'Resultados de tu búsqueda' : 'Espacios disponibles'}</h2>
        </div>
        <p className="resultadosConteo" aria-live="polite">
          {cargando
            ? 'Buscando…'
            : <><strong>{items.length}</strong> {items.length === 1 ? 'espacio' : 'espacios'}</>}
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
      {cargando
        ? <p>Cargando alojamientos…</p>
        : items.length
          ? <div className="rejilla">{items.map(i => <Tarjeta key={i.alojamiento_id} item={i} />)}</div>
          : <div className="vacio">
            {hayFiltros
              ? <>
                <p>No encontramos alojamientos con esos filtros. Prueba cambiando la ubicación o ampliando el precio.</p>
                <button className="btn secundario" type="button" onClick={limpiar}>Limpiar filtros</button>
              </>
              : 'Aún no hay alojamientos publicados. Los arrendadores pueden crear el primero.'}
          </div>}
    </section>
  </>;
}
