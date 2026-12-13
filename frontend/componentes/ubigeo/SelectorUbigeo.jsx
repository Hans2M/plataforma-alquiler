import React, { useEffect, useMemo, useRef, useState } from 'react';
import { buscarDistrito } from '../../servicios/catalogos.js';
import { useI18n } from '../../i18n/I18nContexto.jsx';

/**
 * Campo desplegable propio para el buscador.
 *
 * El desplegable nativo se abre hacia arriba cuando no hay espacio suficiente
 * debajo (por ejemplo, con la lista de departamentos). Este campo siempre
 * muestra la lista hacia abajo, con scroll y navegación por teclado.
 */
function CampoUbigeo({
  etiqueta,
  valor,
  texto,
  opciones,
  vacio,
  deshabilitado,
  abierto,
  onAbrir,
  onCerrar,
  onElegir,
  invalido,
  descritoPor,
}) {
  const listaRef = useRef(null);
  const botonRef = useRef(null);

  useEffect(() => {
    if (!abierto) return;
    const seleccion = listaRef.current?.querySelector('[aria-selected="true"]')
      || listaRef.current?.querySelector('.ubigeoOpcion');
    seleccion?.focus();
  }, [abierto]);

  function cerrarConFoco() {
    onCerrar();
    botonRef.current?.focus();
  }

  function alTeclear(evento) {
    if (evento.key === 'Escape') {
      evento.stopPropagation();
      cerrarConFoco();
      return;
    }
    if (!['ArrowDown', 'ArrowUp', 'Home', 'End'].includes(evento.key)) return;
    evento.preventDefault();
    const botones = [...(listaRef.current?.querySelectorAll('.ubigeoOpcion') || [])];
    if (!botones.length) return;
    const actual = botones.indexOf(document.activeElement);
    let destino = 0;
    if (evento.key === 'End') destino = botones.length - 1;
    else if (evento.key === 'ArrowDown') destino = Math.min(actual + 1, botones.length - 1);
    else if (evento.key === 'ArrowUp') destino = Math.max(actual - 1, 0);
    botones[destino]?.focus();
  }

  return <div className="ubigeoSelect">
    <button
      ref={botonRef}
      type="button"
      className="ubigeoBoton"
      aria-haspopup="listbox"
      aria-expanded={abierto}
      aria-label={etiqueta}
      aria-invalid={invalido || undefined}
      aria-describedby={descritoPor}
      disabled={deshabilitado}
      onClick={() => (abierto ? onCerrar() : onAbrir())}
      onKeyDown={(evento) => {
        if (evento.key === 'Enter' || evento.key === ' ') {
          evento.preventDefault();
          if (abierto) onCerrar();
          else onAbrir();
          return;
        }
        if (evento.key === 'ArrowDown' || evento.key === 'ArrowUp') {
          evento.preventDefault();
          if (!abierto) onAbrir();
        }
      }}
    >
      <span className={`ubigeoTexto ${valor ? '' : 'ubigeoVacio'}`.trim()}>{texto}</span>
      <svg
        className="ubigeoFlecha"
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

    {abierto && <div className="ubigeoLista" role="listbox" aria-label={etiqueta} ref={listaRef} onKeyDown={alTeclear}>
      <button
        type="button"
        role="option"
        aria-selected={!valor}
        className={`ubigeoOpcion ${!valor ? 'activa' : ''}`.trim()}
        onClick={() => onElegir('')}
      >{vacio}</button>
      {opciones.map((opcion) => <button
        key={opcion.valor}
        type="button"
        role="option"
        aria-selected={valor === opcion.valor}
        className={`ubigeoOpcion ${valor === opcion.valor ? 'activa' : ''}`.trim()}
        onClick={() => onElegir(opcion.valor)}
      >{opcion.texto}</button>)}
    </div>}
  </div>;
}

/**
 * Selector en cascada de departamento, provincia y distrito.
 *
 * Está controlado por el formulario padre. Cuando solo llega `distritoId`,
 * deduce el departamento y la provincia para mostrar la selección completa.
 * `onCambio` recibe siempre los tres valores; el consumidor decide cuáles
 * envía a la API.
 *
 * En la variante `buscador` usa un desplegable propio que abre siempre hacia
 * abajo; en el formulario mantiene los `<select>` nativos.
 */
export default function SelectorUbigeo({
  departamentos = [],
  departamentoId = '',
  provinciaId = '',
  distritoId = '',
  onCambio,
  requerido = false,
  etiqueta = 'Ubicación',
  variante = 'formulario',
  compacto = false,
  invalido = false,
  descritoPor,
}) {
  const { t } = useI18n();
  const contenedorRef = useRef(null);
  const [abierto, setAbierto] = useState(null);

  const hallado = useMemo(
    () => buscarDistrito(departamentos, distritoId),
    [departamentos, distritoId],
  );

  const dep = String(departamentoId || hallado?.departamento.departamento_id || '');
  const prov = String(provinciaId || hallado?.provincia.provincia_id || '');

  const departamento = useMemo(
    () => departamentos.find((d) => String(d.departamento_id) === dep),
    [departamentos, dep],
  );
  const provincia = useMemo(
    () => (departamento?.provincias || []).find((p) => String(p.provincia_id) === prov),
    [departamento, prov],
  );
  const distrito = useMemo(
    () => (provincia?.distritos || []).find((d) => String(d.distrito_id) === String(distritoId)),
    [provincia, distritoId],
  );

  useEffect(() => {
    if (!abierto) return undefined;
    function alClicFuera(evento) {
      if (!contenedorRef.current?.contains(evento.target)) setAbierto(null);
    }
    function alEscape(evento) {
      if (evento.key === 'Escape') setAbierto(null);
    }
    document.addEventListener('pointerdown', alClicFuera);
    document.addEventListener('keydown', alEscape);
    return () => {
      document.removeEventListener('pointerdown', alClicFuera);
      document.removeEventListener('keydown', alEscape);
    };
  }, [abierto]);

  function notificar(cambios) {
    onCambio?.({
      departamentoId: dep,
      provinciaId: prov,
      distritoId: distritoId === '' ? '' : String(distritoId),
      ...cambios,
    });
  }

  const buscador = variante === 'buscador';
  const campo = buscador ? 'campoBuscador' : '';
  const Titulo = ({ children }) => {
    if (compacto) return null;
    return buscador ? <span>{children}</span> : children;
  };

  if (buscador) {
    return <div className="selectorUbigeo selectorUbigeoBuscador" ref={contenedorRef}>
      <CampoUbigeo
        etiqueta={t('Departamento')}
        valor={dep}
        texto={departamento?.nombre || t(requerido ? 'Selecciona' : 'Departamento')}
        vacio={t(requerido ? 'Selecciona' : 'Todos los departamentos')}
        opciones={departamentos.map((d) => ({ valor: String(d.departamento_id), texto: d.nombre }))}
        abierto={abierto === 'dep'}
        onAbrir={() => setAbierto('dep')}
        onCerrar={() => setAbierto(null)}
        onElegir={(valor) => {
          notificar({ departamentoId: valor, provinciaId: '', distritoId: '' });
          setAbierto(null);
        }}
        invalido={invalido}
        descritoPor={descritoPor}
      />

      <CampoUbigeo
        etiqueta={t('Provincia')}
        valor={prov}
        texto={provincia?.nombre || t(requerido ? 'Selecciona' : 'Provincia')}
        vacio={t(requerido ? 'Selecciona' : 'Todas las provincias')}
        opciones={(departamento?.provincias || []).map((p) => ({ valor: String(p.provincia_id), texto: p.nombre }))}
        deshabilitado={!departamento}
        abierto={abierto === 'prov'}
        onAbrir={() => setAbierto('prov')}
        onCerrar={() => setAbierto(null)}
        onElegir={(valor) => {
          notificar({ provinciaId: valor, distritoId: '' });
          setAbierto(null);
        }}
        invalido={invalido}
        descritoPor={descritoPor}
      />

      <CampoUbigeo
        etiqueta={t('Distrito')}
        valor={String(distritoId || '')}
        texto={distrito?.nombre || t(requerido ? 'Selecciona' : 'Distrito')}
        vacio={t(requerido ? 'Selecciona' : 'Todos los distritos')}
        opciones={(provincia?.distritos || []).map((d) => ({ valor: String(d.distrito_id), texto: d.nombre }))}
        deshabilitado={!provincia}
        abierto={abierto === 'dist'}
        onAbrir={() => setAbierto('dist')}
        onCerrar={() => setAbierto(null)}
        onElegir={(valor) => {
          notificar({ distritoId: valor });
          setAbierto(null);
        }}
        invalido={invalido}
        descritoPor={descritoPor}
      />
    </div>;
  }

  return <div className="selectorUbigeo">
    <label className={campo}>
      <Titulo>{t('Departamento')}</Titulo>
      <select
        aria-invalid={invalido || undefined}
        aria-describedby={descritoPor}
        value={dep}
        required={requerido}
        onChange={(e) => notificar({
          departamentoId: e.target.value,
          provinciaId: '',
          distritoId: '',
        })}
      >
        <option value="">{t(requerido ? 'Selecciona' : 'Todos los departamentos')}</option>
        {departamentos.map((d) => (
          <option key={d.departamento_id} value={d.departamento_id}>{d.nombre}</option>
        ))}
      </select>
    </label>

    <label className={campo}>
      <Titulo>{t('Provincia')}</Titulo>
      <select
        aria-invalid={invalido || undefined}
        aria-describedby={descritoPor}
        value={prov}
        disabled={!departamento}
        required={requerido && Boolean(departamento)}
        onChange={(e) => notificar({
          provinciaId: e.target.value,
          distritoId: '',
        })}
      >
        <option value="">{t(requerido ? 'Selecciona' : 'Todas las provincias')}</option>
        {(departamento?.provincias || []).map((p) => (
          <option key={p.provincia_id} value={p.provincia_id}>{p.nombre}</option>
        ))}
      </select>
    </label>

    <label className={campo}>
      <Titulo>{t('Distrito')}</Titulo>
      <select
        aria-invalid={invalido || undefined}
        aria-describedby={descritoPor}
        value={String(distritoId || '')}
        disabled={!provincia}
        required={requerido}
        onChange={(e) => notificar({ distritoId: e.target.value })}
      >
        <option value="">{t(requerido ? 'Selecciona' : 'Todos los distritos')}</option>
        {(provincia?.distritos || []).map((d) => (
          <option key={d.distrito_id} value={d.distrito_id}>{d.nombre}</option>
        ))}
      </select>
    </label>
  </div>;
}
