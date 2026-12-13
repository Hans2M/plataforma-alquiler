import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import BotonFavorito from '../comunes/BotonFavorito.jsx';
import { precio, nombreTipo } from '../../servicios/formato.js';

const FOTO_REFERENCIA = 'https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=900&q=70';

function textoPublicacion(fecha) {  if (!fecha) return '';
  const valor = new Date(fecha);
  if (Number.isNaN(valor.getTime())) return '';
  const dias = Math.floor((Date.now() - valor.getTime()) / 86400000);
  if (dias <= 0) return 'Publicado hoy';
  if (dias === 1) return 'Publicado ayer';
  if (dias < 30) return `Publicado hace ${dias} días`;
  return `Publicado el ${valor.toLocaleDateString('es-PE', {
    day: '2-digit', month: 'short', year: 'numeric',
  })}`;
}

export default function Tarjeta({ item, puntaje = 0, motivos = [] }) {
  const ids = Array.isArray(item.imagenes_ids) && item.imagenes_ids.length
    ? item.imagenes_ids
    : (item.imagen_principal_id ? [item.imagen_principal_id] : []);
  const fotos = ids.map((id) => `/api/alojamientos/imagenes/${id}`);
  const [indice, setIndice] = useState(0);
  const inicioToque = useRef(null);
  const evitoClic = useRef(false);
  const total = fotos.length;
  const actual = Math.min(indice, Math.max(total - 1, 0));
  const publicado = textoPublicacion(item.fecha_publicacion);

  useEffect(() => {
    setIndice(0);
  }, [item.alojamiento_id]);

  function mover(paso) {
    if (total < 2) return;
    setIndice((valor) => (valor + paso + total) % total);
  }

  function alTocar(e) {
    inicioToque.current = e.touches[0].clientX;
  }

  function alSoltar(e) {
    if (inicioToque.current === null) return;
    const delta = e.changedTouches[0].clientX - inicioToque.current;
    inicioToque.current = null;
    if (Math.abs(delta) < 40) return;
    // Evita que el deslizamiento termine abriendo el detalle.
    evitoClic.current = true;
    window.setTimeout(() => { evitoClic.current = false; }, 400);
    mover(delta < 0 ? 1 : -1);
  }

  function alClicEnlace(e) {
    if (evitoClic.current) e.preventDefault();
  }

  return <div className="tarjeta opcion">
    <div
      className="fotoTarjetaMarco"
      onTouchStart={total > 1 ? alTocar : undefined}
      onTouchEnd={total > 1 ? alSoltar : undefined}
    >
      {total > 0
        ? <div
          className="carruselPista"
          style={{ transform: `translateX(-${actual * 100}%)` }}
        >
          {fotos.map((url, i) => <img
            key={url}
            className="fotoTarjeta"
            src={url}
            alt={`Foto ${i + 1} de ${item.titulo}`}
            loading="lazy"
          />)}
        </div>
        : <img
          className="fotoTarjeta"
          src={FOTO_REFERENCIA}
          alt="Imagen de referencia"
          loading="lazy"
        />}
      <Link
        className="fotoTarjetaEnlace"
        to={`/alojamientos/${item.alojamiento_id}`}
        aria-label={`Ver detalle de ${item.titulo}`}
        onClick={alClicEnlace}
      />
      <BotonFavorito
        alojamientoId={item.alojamiento_id}
        className="favoritoTarjeta"
      />
      <span className="chip">{nombreTipo(item)}</span>
      {puntaje > 0 && (
        <span className="chipAfinidad" title="Afinidad con tu perfil de convivencia">
          {puntaje}/100 para ti
        </span>
      )}
      {total > 1 && <>
        <button
          type="button"
          className="carruselFlecha anterior"
          aria-label="Foto anterior"
          onClick={() => mover(-1)}
        >
          <span aria-hidden="true">‹</span>
        </button>
        <button
          type="button"
          className="carruselFlecha siguiente"
          aria-label="Foto siguiente"
          onClick={() => mover(1)}
        >
          <span aria-hidden="true">›</span>
        </button>
        <div className="carruselPuntos" role="group" aria-label="Fotos de la publicación">
          {fotos.map((url, i) => <button
            key={url}
            type="button"
            className={`carruselPunto${i === actual ? ' activo' : ''}`}
            aria-label={`Ver foto ${i + 1} de ${total}`}
            aria-current={i === actual ? 'true' : undefined}
            onClick={() => setIndice(i)}
          />)}
        </div>
      </>}
    </div>
    <div className="tarjetaContenido">
      <h3>
        <Link to={`/alojamientos/${item.alojamiento_id}`}>{item.titulo}</Link>
      </h3>
      <p>{item.distrito_completo || item.distrito} · {item.direccion}</p>
      <p className="clamp">{item.descripcion}</p>
      {publicado && <p className="tarjetaFecha">{publicado}</p>}
      {motivos.length > 0 && (
        <ul className="motivosTarjeta" aria-label="Motivos de la recomendación">
          {motivos.slice(0, 3).map(motivo => <li key={motivo}>{motivo}</li>)}
        </ul>
      )}
      <div className="tarjetaPie">
        <strong>{precio(item.precio)}</strong>
        <Link className="verDetalle" to={`/alojamientos/${item.alojamiento_id}`}>
          Ver detalle <span aria-hidden="true">→</span>
        </Link>
      </div>
    </div>
  </div>;
}
