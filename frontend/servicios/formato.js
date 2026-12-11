/**
 * Formato común de importes para AlojaRed.
 * Usa Intl para respetar la convención peruana (S/ 1,234.50).
 */
const MONEDA = new Intl.NumberFormat('es-PE', {
  style: 'currency',
  currency: 'PEN',
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

export function precio(valor) {
  const numero = Number(valor);
  return Number.isFinite(numero) ? MONEDA.format(numero) : '';
}

const ETIQUETAS_TIPO = { habitacion: 'Cuartos' };

/** Nombre visible del tipo de alojamiento. */
export function nombreTipo(item) {
  const nombre = item?.tipo_nombre || item?.tipo || '';
  return ETIQUETAS_TIPO[nombre.toLowerCase()] || nombre;
}
