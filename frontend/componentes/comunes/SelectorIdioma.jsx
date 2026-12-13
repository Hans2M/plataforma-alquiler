import React, { useEffect, useRef, useState } from 'react';
import { useI18n } from '../../i18n/I18nContexto.jsx';
import { IDIOMAS } from '../../i18n/idioma.js';

export default function SelectorIdioma() {
  const { idioma, t, cambiarIdioma } = useI18n();
  const [abierto, setAbierto] = useState(false);
  const contenedor = useRef(null);
  const boton = useRef(null);
  const actual = IDIOMAS.find((item) => item.codigo === idioma) || IDIOMAS[0];

  useEffect(() => {
    if (!abierto) return undefined;
    function alClic(evento) {
      if (contenedor.current && !contenedor.current.contains(evento.target)) {
        setAbierto(false);
      }
    }
    function alTeclear(evento) {
      if (evento.key === 'Escape') {
        setAbierto(false);
        boton.current?.focus();
      }
    }
    document.addEventListener('mousedown', alClic);
    document.addEventListener('keydown', alTeclear);
    return () => {
      document.removeEventListener('mousedown', alClic);
      document.removeEventListener('keydown', alTeclear);
    };
  }, [abierto]);

  function elegir(codigo) {
    cambiarIdioma(codigo);
    setAbierto(false);
    boton.current?.focus();
  }

  return <div className="selectorIdioma" ref={contenedor}>
    <button
      ref={boton}
      type="button"
      className={`botonIdioma ${abierto ? 'abierto' : ''}`}
      aria-label={t('Cambiar idioma')}
      aria-haspopup="menu"
      aria-expanded={abierto}
      aria-controls="menu-idioma"
      title={t('Idioma')}
      onClick={() => setAbierto((valor) => !valor)}
    >
      <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <circle cx="12" cy="12" r="9" />
        <path d="M3 12h18M12 3a15 15 0 0 1 0 18M12 3a15 15 0 0 0 0 18" />
      </svg>
      <span>{actual.corto}</span>
    </button>

    {abierto && <div className="menuIdioma" id="menu-idioma" role="menu">
      {IDIOMAS.map((item) => <button
        key={item.codigo}
        type="button"
        role="menuitemradio"
        aria-checked={item.codigo === idioma}
        className={item.codigo === idioma ? 'activo' : ''}
        onClick={() => elegir(item.codigo)}
      >
        <span>{t(item.etiqueta)}</span>
        {item.codigo === idioma && <span aria-hidden="true">✓</span>}
      </button>)}
    </div>}
  </div>;
}
