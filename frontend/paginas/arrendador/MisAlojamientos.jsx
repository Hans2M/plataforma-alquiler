import React, { useEffect, useRef, useState } from 'react';
import { get, post, patch, del, subir } from '../../servicios/api.js';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import SelectorUbigeo from '../../componentes/ubigeo/SelectorUbigeo.jsx';
import { useCatalogosAlojamiento } from '../../servicios/catalogos.js';
import { precio } from '../../servicios/formato.js';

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
};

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

function validarPublicacion(f) {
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
  return errores;
}

export default function MisAlojamientos() {
  const [f, setF] = useState(inicial);
  const [items, setItems] = useState([]);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');
  const [errores, setErrores] = useState({});
  const [intento, setIntento] = useState(0);
  const [foto, setFoto] = useState(null);
  const [vistaPrevia, setVistaPrevia] = useState('');
  const [enviando, setEnviando] = useState(false);
  const refResumen = useRef(null);
  const catalogos = useCatalogosAlojamiento();

  async function cargar() {
    try {
      setItems(await get('/alojamientos/mis-publicaciones'));
    } catch (e) {
      setError(e.message);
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
    if (vistaPrevia) URL.revokeObjectURL(vistaPrevia);
  }, [vistaPrevia]);

  function elegirFoto(archivo) {
    setFoto(archivo);
    setVistaPrevia(archivo ? URL.createObjectURL(archivo) : '');
  }

  function actualizar(clave, valor) {
    setF((actual) => ({ ...actual, [clave]: valor }));
    setErrores((actual) => {
      if (!actual[clave]) return actual;
      const { [clave]: _, ...resto } = actual;
      return resto;
    });
  }

  async function crear(e) {
    e.preventDefault();
    setError('');
    setMensaje('');
    const nuevos = validarPublicacion(f);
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
        tipo_id: Number(f.tipo_id),
        estado: f.estado,
        comodidad_ids: [],
      });
      if (foto) await subir(`/alojamientos/${item.alojamiento_id}/imagenes`, foto);
      setMensaje(foto
        ? 'Publicación guardada con su foto. Ya aparece en el catálogo.'
        : 'Publicación guardada. Puedes agregarle una foto más adelante.');
      setF(inicial);
      setErrores({});
      elegirFoto(null);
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
            </select>
            <span className="ayudaCampo" id="ayuda-tipo">
              Los tipos disponibles los administra la plataforma y pueden cambiar con el tiempo.
            </span>
            {errores.tipo && <p className="mensajeError" id="error-tipo">{errores.tipo}</p>}
          </div>

          <div className="campoFormulario">
            <span className="campoEtiqueta">Foto de la habitación (opcional)</span>
            <label className="campoArchivo" htmlFor="pub-foto">
              <span className="campoArchivoBoton" aria-hidden="true">Seleccionar archivo</span>
              <span className="campoArchivoNombre">
                {foto ? foto.name : 'Ningún archivo seleccionado'}
              </span>
              <input
                id="pub-foto"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                aria-label="Foto de la habitación (opcional)"
                aria-describedby="ayuda-foto"
                onChange={e => elegirFoto(e.target.files?.[0] || null)}
              />
            </label>
            <span className="ayudaCampo" id="ayuda-foto">
              JPG, PNG o WebP, hasta 5 MB. Se mostrará en el catálogo.
            </span>
          </div>
          {vistaPrevia && <img className="vistaPrevia" src={vistaPrevia} alt="Vista previa de la foto" />}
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
              return <article className="panel mini publicacionItem" key={item.alojamiento_id}>
                <div className="miniaturaPublicacion">
                  {item.imagen_principal_id
                    ? <img src={`/api/alojamientos/imagenes/${item.imagen_principal_id}`} alt={`Foto de ${item.titulo}`} loading="lazy" />
                    : <span aria-hidden="true">⌂</span>}
                </div>
                <div className="publicacionDatos">
                  <h3>{item.titulo}</h3>
                  <p className="publicacionMeta">
                    {item.distrito_completo || item.distrito} · {item.tipo_nombre || item.tipo}
                  </p>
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
  </main>;
}
