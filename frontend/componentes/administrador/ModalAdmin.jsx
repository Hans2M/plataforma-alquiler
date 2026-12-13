import React, { useEffect } from 'react';

export default function ModalAdmin({ titulo, onCerrar, children, pie }) {
  useEffect(() => {
    const anterior = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    function alPresionar(evento) {
      if (evento.key === 'Escape') onCerrar();
    }
    document.addEventListener('keydown', alPresionar);
    return () => {
      document.body.style.overflow = anterior;
      document.removeEventListener('keydown', alPresionar);
    };
  }, [onCerrar]);

  return <div className="modalFondo" onMouseDown={onCerrar}>
    <section
      className="modalAdmin"
      role="dialog"
      aria-modal="true"
      aria-label={titulo}
      onMouseDown={(evento) => evento.stopPropagation()}
    >
      <header className="modalAdminCabecera">
        <h2>{titulo}</h2>
        <button
          type="button"
          className="modalCerrar"
          aria-label="Cerrar"
          onClick={onCerrar}
        >×</button>
      </header>
      <div className="modalAdminCuerpo">{children}</div>
      {pie && <footer className="modalAdminPie">{pie}</footer>}
    </section>
  </div>;
}
