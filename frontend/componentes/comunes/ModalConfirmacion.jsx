import React, { useEffect, useId, useRef } from 'react';
import { useI18n } from '../../i18n/I18nContexto.jsx';

/**
 * Aviso modal de confirmación reutilizable (por ejemplo, al cerrar sesión).
 * Se cierra con Escape, con la X, con clic fuera o con el botón Cancelar.
 */
export default function ModalConfirmacion({
  titulo,
  mensaje,
  textoConfirmar,
  textoCancelar,
  onConfirmar,
  onCancelar,
  peligro = false,
}) {
  const { t } = useI18n();
  const idTitulo = useId();
  const idMensaje = useId();
  const cancelarRef = useRef(null);
  const alCancelar = useRef(onCancelar);
  alCancelar.current = onCancelar;

  useEffect(() => {
    const anterior = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    cancelarRef.current?.focus();

    function alPresionar(evento) {
      if (evento.key === 'Escape') alCancelar.current?.();
    }
    document.addEventListener('keydown', alPresionar);
    return () => {
      document.body.style.overflow = anterior;
      document.removeEventListener('keydown', alPresionar);
    };
  }, []);

  return <div className="modalFondo" onMouseDown={onCancelar}>
    <section
      className="modalAdmin modalConfirmacion"
      role="dialog"
      aria-modal="true"
      aria-labelledby={idTitulo}
      aria-describedby={idMensaje}
      onMouseDown={(evento) => evento.stopPropagation()}
    >
      <header className="modalAdminCabecera">
        <h2 id={idTitulo}>{titulo}</h2>
        <button
          type="button"
          className="modalCerrar"
          aria-label={t('Cerrar')}
          onClick={onCancelar}
        >×</button>
      </header>
      <div className="modalAdminCuerpo">
        <p id={idMensaje}>{mensaje}</p>
      </div>
      <footer className="modalAdminPie">
        <button
          ref={cancelarRef}
          type="button"
          className="btn secundario"
          onClick={onCancelar}
        >
          {textoCancelar || t('Cancelar')}
        </button>
        <button
          type="button"
          className={`btn${peligro ? ' peligro' : ''}`}
          onClick={onConfirmar}
        >
          {textoConfirmar || t('Aceptar')}
        </button>
      </footer>
    </section>
  </div>;
}
