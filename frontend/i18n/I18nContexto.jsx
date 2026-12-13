import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from 'react';
import { aplicarIdioma, guardarIdioma, idiomaInicial } from './idioma.js';
import { traducir } from './traducciones.js';

const Contexto = createContext({
  idioma: 'es',
  t: (texto) => texto,
  cambiarIdioma: () => {},
});

export function ProveedorI18n({ children }) {
  const [idioma, setIdioma] = useState(idiomaInicial);

  useEffect(() => {
    aplicarIdioma(idioma);
  }, [idioma]);

  const t = useCallback(
    (texto, variables) => traducir(texto, idioma, variables),
    [idioma],
  );

  const cambiarIdioma = useCallback((codigo) => {
    const siguiente = codigo === 'en' ? 'en' : 'es';
    guardarIdioma(siguiente);
    setIdioma(siguiente);
  }, []);

  const valor = useMemo(
    () => ({ idioma, t, cambiarIdioma }),
    [idioma, t, cambiarIdioma],
  );

  return <Contexto.Provider value={valor}>{children}</Contexto.Provider>;
}

export function useI18n() {
  return useContext(Contexto);
}
