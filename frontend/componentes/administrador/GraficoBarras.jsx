import React from 'react';

export default function GraficoBarras({ datos = [], unidad = '' }) {
  const maximo = Math.max(1, ...datos.map((dato) => Number(dato.valor) || 0));
  return <div className="graficoBarras">
    {datos.map((dato) => <div className="graficoBarra" key={dato.etiqueta}>
      <span className="graficoBarraEtiqueta">{dato.etiqueta}</span>
      <span className="graficoBarraPista">
        <span
          className="graficoBarraRelleno"
          style={{ width: `${Math.max(4, (Number(dato.valor) || 0) * 100 / maximo)}%` }}
        />
      </span>
      <strong className="graficoBarraValor">{dato.valor}{unidad}</strong>
    </div>)}
  </div>;
}
