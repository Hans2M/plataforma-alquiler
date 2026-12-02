import React from 'react';
import { Link } from 'react-router-dom';
import { precio } from '../../servicios/formato.js';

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

export default function Tarjeta({ item }) {
  const foto = item.imagen_principal_id
    ? `/api/alojamientos/imagenes/${item.imagen_principal_id}`
    : null;
  const publicado = textoPublicacion(item.fecha_publicacion);
  return <Link className="tarjeta opcion" to={`/alojamientos/${item.alojamiento_id}`} aria-label={`Ver detalle de ${item.titulo}`}>
    <div className="fotoTarjetaMarco">
      <img
        className="fotoTarjeta"
        src={foto || FOTO_REFERENCIA}
        alt={foto ? `Foto de ${item.titulo}` : 'Imagen de referencia'}
        loading="lazy"
      />
      <span className="chip">{item.tipo_nombre || item.tipo}</span>
    </div>
    <div className="tarjetaContenido">
      <h3>{item.titulo}</h3>
      <p>{item.distrito_completo || item.distrito} · {item.direccion}</p>
      <p className="clamp">{item.descripcion}</p>
      {publicado && <p className="tarjetaFecha">{publicado}</p>}
      <div className="tarjetaPie"><strong>{precio(item.precio)}</strong><span className="verDetalle">Ver detalle <span aria-hidden="true">→</span></span></div>
    </div>
  </Link>;
}
