import React from 'react';

export default function PaginacionAdmin({ pagina, limite, total, onCambiar }) {
  const paginas = Math.max(1, Math.ceil(total / limite));
  const desde = total ? (pagina - 1) * limite + 1 : 0;
  const hasta = Math.min(pagina * limite, total);
  return <div className="paginacionAdmin">
    <span>Mostrando {desde}–{hasta} de {total}</span>
    <div className="acciones">
      <button
        className="btn secundario"
        type="button"
        disabled={pagina <= 1}
        onClick={() => onCambiar(pagina - 1)}
      >
        Anterior
      </button>
      <span className="paginacionNumero">Página {pagina} de {paginas}</span>
      <button
        className="btn secundario"
        type="button"
        disabled={pagina >= paginas}
        onClick={() => onCambiar(pagina + 1)}
      >
        Siguiente
      </button>
    </div>
  </div>;
}
