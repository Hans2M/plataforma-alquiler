import React from 'react';

export default function TarjetaKpi({ titulo, valor, detalle, tono = '' }) {
  return <article className={`kpiAdmin ${tono}`.trim()}>
    <span className="kpiAdminTitulo">{titulo}</span>
    <strong>{valor}</strong>
    {detalle && <span className="kpiAdminDetalle">{detalle}</span>}
  </article>;
}
