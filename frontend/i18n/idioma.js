const CLAVE = 'idioma_alquiler';

export const IDIOMAS = [
  { codigo: 'es', etiqueta: 'Español', corto: 'ES' },
  { codigo: 'en', etiqueta: 'English', corto: 'EN' },
];

export function idiomaGuardado() {
  try {
    return localStorage.getItem(CLAVE);
  } catch (_) {
    return null;
  }
}

export function idiomaInicial() {
  return idiomaGuardado() === 'en' ? 'en' : 'es';
}

export function guardarIdioma(codigo) {
  try {
    localStorage.setItem(CLAVE, codigo);
  } catch (_) {
    // La preferencia es opcional; la app sigue funcionando sin localStorage.
  }
}

export function aplicarIdioma(codigo) {
  const idioma = codigo === 'en' ? 'en' : 'es';
  document.documentElement.lang = idioma;
  document.title = idioma === 'en'
    ? 'AlojaRed | Housing and co-living'
    : 'AlojaRed | Alojamientos y convivencia';
  return idioma;
}
