import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import IconoWhatsApp from '../../componentes/comunes/IconoWhatsApp.jsx';
import BotonFavorito from '../../componentes/comunes/BotonFavorito.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import Migas from '../../componentes/comunes/Migas.jsx';
import { get, post } from '../../servicios/api.js';
import { enlaceWhatsApp, mensajeAlojamiento } from '../../servicios/whatsapp.js';
import { precio, nombreTipo } from '../../servicios/formato.js';
import { useI18n } from '../../i18n/I18nContexto.jsx';

const FOTO_REFERENCIA = 'https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=1200&q=75';

const GENERO_POLITICA = {
  femenino: 'Solo damas',
  masculino: 'Solo varones',
  mixto: 'Damas y varones',
};

const PUBLICO_POLITICA = {
  estudiantes: 'Estudiantes',
  trabajadores: 'Trabajadores',
  familias: 'Familias',
};

function condicionesPolitica(item, t) {
  const condiciones = [];
  if (GENERO_POLITICA[item.genero_aceptado]) {
    condiciones.push(t(GENERO_POLITICA[item.genero_aceptado]));
  }
  if (PUBLICO_POLITICA[item.publico_objetivo]) {
    condiciones.push(t(PUBLICO_POLITICA[item.publico_objetivo]));
  }
  if (item.capacidad_max) {
    condiciones.push(t('Hasta {n} personas', { n: item.capacidad_max }));
  }
  if (item.edad_min != null && item.edad_max != null) {
    condiciones.push(`Edad: ${item.edad_min} a ${item.edad_max} años`);
  } else if (item.edad_min != null) {
    condiciones.push(`Desde ${item.edad_min} años`);
  } else if (item.edad_max != null) {
    condiciones.push(`Hasta ${item.edad_max} años`);
  }
  if (item.acepta_parejas === true) condiciones.push(t('Acepta parejas'));
  if (item.acepta_parejas === false) condiciones.push(t('No acepta parejas'));
  if (item.acepta_mascotas === true) condiciones.push(t('Acepta mascotas'));
  if (item.acepta_mascotas === false) condiciones.push(t('No acepta mascotas'));
  return condiciones;
}

function formatearTelefono(telefono, t) {
  const digitos = String(telefono || '').replace(/\D/g, '');
  if (digitos.length !== 9) return telefono || t('No registrado');
  return `+51 ${digitos.slice(0, 3)} ${digitos.slice(3, 6)} ${digitos.slice(6)}`;
}

function formatearFecha(fecha, idioma) {
  if (!fecha) return '';
  const valor = new Date(fecha);
  return Number.isNaN(valor.getTime()) ? '' : valor.toLocaleDateString(idioma === 'en' ? 'en-US' : 'es-PE', {
    day: '2-digit', month: 'long', year: 'numeric',
  });
}

export default function DetalleAlojamiento({ usuario }) {
  const { t, idioma } = useI18n();
  const { id } = useParams();
  const [item, setItem] = useState(null);
  const [imagenes, setImagenes] = useState([]);
  const [activa, setActiva] = useState(0);
  const [contacto, setContacto] = useState(null);
  const [error, setError] = useState('');
  const [errorContacto, setErrorContacto] = useState('');
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    let vigente = true;
    setCargando(true);
    setError('');
    setActiva(0);
    Promise.all([
      get(`/alojamientos/${id}`),
      get(`/alojamientos/${id}/imagenes`).catch(() => []),
    ]).then(([alojamiento, fotos]) => {
      if (!vigente) return;
      setItem(alojamiento);
      setImagenes(Array.isArray(fotos) ? fotos : []);
    }).catch((e) => vigente && setError(e.message))
      .finally(() => vigente && setCargando(false));
    return () => { vigente = false; };
  }, [id]);

  const puedeContactar = usuario?.rol === 'buscador';

  useEffect(() => {
    if (!puedeContactar || !item) {
      setContacto(null);
      setErrorContacto('');
      return undefined;
    }
    let vigente = true;
    setErrorContacto('');
    get(`/alojamientos/${id}/contacto`)
      .then((datos) => vigente && setContacto(datos))
      .catch((e) => vigente && setErrorContacto(e.message));
    return () => { vigente = false; };
  }, [id, puedeContactar, item]);

  if (cargando) {
    return <main className="contenedor seccion"><p>{t('Cargando alojamiento…')}</p></main>;
  }

  if (error || !item) {
    return <main className="contenedor seccion">
      <Mensaje error={error || t('Alojamiento no disponible')} />
      <Link className="btn secundario" to="/">{t('Volver al catálogo')}</Link>
    </main>;
  }

  const principal = imagenes[activa]?.url
    || (item.imagen_principal_id ? `/api/alojamientos/imagenes/${item.imagen_principal_id}` : null);
  const enlace = contacto?.telefono
    ? enlaceWhatsApp(contacto.telefono, mensajeAlojamiento({
      ...item,
      nombre_arrendador: contacto.nombre_completo,
    }))
    : null;
  const condiciones = condicionesPolitica(item, t);
  const comodidades = Array.isArray(item.comodidades) ? item.comodidades : [];

  function registrarContacto() {
    // Fire-and-forget: el enlace a WhatsApp no debe esperar la métrica.
    post(`/alojamientos/${id}/contacto`, {}).catch(() => {});
  }

  return <main className="contenedor seccion detalleAlojamiento">
    <Migas items={[
      { etiqueta: item.distrito_completo || item.distrito },
      { etiqueta: item.titulo },
    ]} />
    <div className="detalleColumnas">
      <section>
        <div className="fotoPrincipalMarco">
          <img
            className="fotoPrincipal"
            src={principal || FOTO_REFERENCIA}
            alt={principal ? t('Foto de {titulo}', { titulo: item.titulo }) : t('Imagen de referencia')}
          />
          <span className="chip chipTipo">{t(nombreTipo(item))}</span>
          <BotonFavorito
            alojamientoId={item.alojamiento_id}
            className="favoritoDetalle"
          />
        </div>
        {imagenes.length > 1 && <div className="miniaturas" aria-label={t('Galería de fotos')}>
          {imagenes.map((foto, indice) => <button
            key={foto.imagen_id}
            type="button"
            className={indice === activa ? 'miniatura activa' : 'miniatura'}
            onClick={() => setActiva(indice)}
            aria-label={t('Ver foto {n}', { n: indice + 1 })}
          >
            <img src={foto.url} alt={t('Vista {n} de {titulo}', { n: indice + 1, titulo: item.titulo })} loading="lazy" />
          </button>)}
        </div>}

        <div className="panel detalleDescripcion">
          <p className="etiqueta">{item.distrito_completo || item.distrito}</p>
          <h1>{item.titulo}</h1>
          <p className="detalleDireccion">📍 {item.direccion}</p>
          <p className="detallePrecio">{precio(item.precio)} <small>{t('/ mes')}</small></p>
          <p>{item.descripcion}</p>
          {(condiciones.length > 0 || comodidades.length > 0 || item.normas) && <div className="detalleCondiciones">
            <h2>{t('Condiciones del alojamiento')}</h2>
            {(condiciones.length > 0 || comodidades.length > 0) && <div className="chipsCondiciones">
              {condiciones.map((condicion) => <span className="chipCondicion" key={condicion}>
                {condicion}
              </span>)}
              {comodidades.map((comodidad) => <span
                className="chipCondicion comodidad"
                key={comodidad.comodidad_id}
              >
                {t(comodidad.nombre)}
              </span>)}
            </div>}
            {item.normas && <div className="normasAlojamiento">
              <strong>{t('Normas del arrendador')}</strong>
              <p>{item.normas}</p>
            </div>}
            <p className="textoPequeno">{t('Estas condiciones las define el arrendador. Si tienes dudas, consúltale antes de alquilar.')}</p>
          </div>}
          <p className="detalleFecha">{t('Publicado el')} {formatearFecha(item.fecha_publicacion, idioma)}</p>
        </div>
      </section>

      <aside className="panel panelContacto">
        <h2>{t(puedeContactar ? 'Contacta al arrendador' : 'Contacto protegido')}</h2>
        {!usuario && <>
          <p>{t('Inicia sesión para ver el teléfono y comunicarte por WhatsApp con la persona que publica este alojamiento.')}</p>
          <Link className="btn ancho" to="/ingresar">{t('Iniciar sesión')}</Link>
          <p className="textoPequeno">{t('¿Aún no tienes cuenta?')} <Link to="/registro">{t('Regístrate gratis')}</Link>.</p>
        </>}

        {usuario && !puedeContactar && <div className="contactoReservado">
          <span className="contactoReservadoIcono" aria-hidden="true">🔒</span>
          <p>
            {usuario.rol === 'arrendador'
              ? t('Estás explorando la publicación de otro arrendador.')
              : t('Estás revisando esta publicación como administrador.')}
          </p>
          <p className="textoPequeno">{t('Puedes comparar el precio, las fotos y la descripción. El teléfono y el WhatsApp del arrendador están reservados para cuentas de buscador.')}</p>
          {usuario.rol === 'arrendador' && <Link className="btn secundario ancho" to="/mis-alojamientos">{t('Gestionar mis alojamientos')}</Link>}
          {usuario.rol === 'administrador' && <Link className="btn secundario ancho" to="/administracion">{t('Ir a administración')}</Link>}
        </div>}

        {puedeContactar && errorContacto && <Mensaje error={errorContacto} />}

        {puedeContactar && !contacto && !errorContacto && <p>Cargando datos de contacto…</p>}

        {puedeContactar && contacto && <>
          <div className="contactoArrendador">
            <span className="avatarContacto" aria-hidden="true">{contacto.nombre_completo.charAt(0).toUpperCase()}</span>
            <div>
              <strong>{contacto.nombre_completo}</strong>
              <p className="textoPequeno">{contacto.correo}</p>
            </div>
          </div>
          <p className="telefonoContacto">
            <span aria-hidden="true">📱</span> {formatearTelefono(contacto.telefono, t)}
          </p>
          {enlace
            ? <a className="btn whatsapp ancho" href={enlace} target="_blank" rel="noopener noreferrer" onClick={registrarContacto}>
              <IconoWhatsApp /> {t('Escribir por WhatsApp')}
            </a>
            : <p className="aviso">{t('El arrendador aún no registró un teléfono de contacto.')}</p>}
          <p className="textoPequeno">{t('El mensaje se abrirá con una presentación y los datos de esta publicación.')}</p>
        </>}
      </aside>
    </div>
  </main>;
}
