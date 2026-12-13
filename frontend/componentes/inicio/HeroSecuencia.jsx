import React, { useEffect, useState } from 'react';

const IMAGENES = [
  'https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=1600&q=65',
  'https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?auto=format&fit=crop&w=1600&q=65',
  'https://images.unsplash.com/photo-1512428559087-560fa5ceab42?auto=format&fit=crop&w=1600&q=65',
  'https://images.unsplash.com/photo-1564013799919-ab600027ffc6?auto=format&fit=crop&w=1600&q=65',
];

export default function HeroSecuencia() {
  const [activa, setActiva] = useState(0);

  useEffect(() => {
    const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)');
    if (reduce?.matches) return undefined;
    const temporizador = setInterval(() => {
      setActiva((indice) => (indice + 1) % IMAGENES.length);
    }, 6500);
    return () => clearInterval(temporizador);
  }, []);

  return <div className="heroSecuencia" aria-hidden="true">
    {IMAGENES.map((imagen, indice) => <div
      key={imagen}
      className={`heroSlide ${indice === activa ? 'activa' : ''}`}
      style={{ backgroundImage: `url("${imagen}")` }}
    />)}
    <div className="heroVelo" />
    <div className="heroPuntos">
      {IMAGENES.map((imagen, indice) => <span
        key={imagen}
        className={indice === activa ? 'activo' : ''}
      />)}
    </div>
  </div>;
}
