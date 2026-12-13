import React from 'react';
import { Link } from 'react-router-dom';

export default function Migas({ items = [] }) {
  return <nav className="migas" aria-label="Ruta de navegación">
    <Link to="/">Explorar</Link>
    {items.map((item) => <span className="miga" key={`${item.etiqueta}-${item.ruta || 'actual'}`}>
      <span className="migaSeparador" aria-hidden="true">›</span>
      {item.ruta
        ? <Link to={item.ruta}>{item.etiqueta}</Link>
        : <span aria-current="page">{item.etiqueta}</span>}
    </span>)}
  </nav>;
}
