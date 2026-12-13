import React from 'react';

const COLORES = ['#1d86cc', '#0da394', '#d99a2b', '#c74a52', '#8aa0b4'];

export default function GraficoDona({ datos = [], centro = '', titulo = '' }) {
  const total = datos.reduce((suma, dato) => suma + (Number(dato.valor) || 0), 0);
  let acumulado = 0;
  const segmentos = datos
    .filter((dato) => Number(dato.valor) > 0)
    .map((dato, indice) => {
      const inicio = total ? (acumulado / total) * 360 : 0;
      acumulado += Number(dato.valor) || 0;
      const fin = total ? (acumulado / total) * 360 : 0;
      return `${COLORES[indice % COLORES.length]} ${inicio}deg ${fin}deg`;
    })
    .join(', ');

  return <div className="donaAdmin">
    <div
      className="donaAdminGrafico"
      style={{ background: segmentos ? `conic-gradient(${segmentos})` : 'var(--superficie-3)' }}
      role="img"
      aria-label={titulo || 'Distribución'}
    >
      <div className="donaAdminCentro">
        <strong>{total}</strong>
        {centro && <span>{centro}</span>}
      </div>
    </div>
    <ul className="donaAdminLeyenda">
      {datos.map((dato, indice) => <li key={dato.etiqueta}>
        <span
          className="donaAdminColor"
          style={{ background: COLORES[indice % COLORES.length] }}
          aria-hidden="true"
        />
        <span>{dato.etiqueta}</span>
        <strong>{dato.valor}</strong>
      </li>)}
    </ul>
  </div>;
}
