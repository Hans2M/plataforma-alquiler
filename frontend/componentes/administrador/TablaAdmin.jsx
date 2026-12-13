import React from 'react';

export default function TablaAdmin({
  columnas,
  children,
  cargando = false,
  vacio = '',
}) {
  return <>
    <div className="tablaAdminMarco">
      <table className="tablaAdmin">
        <thead>
          <tr>{columnas.map((columna) => <th key={columna}>{columna}</th>)}</tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
      {cargando && <p className="tablaAdminEstado">Cargando datos…</p>}
      {!cargando && vacio && <p className="tablaAdminEstado">{vacio}</p>}
    </div>
    <p className="tablaScrollAviso">
      Desliza horizontalmente para ver todas las columnas.
    </p>
  </>;
}
