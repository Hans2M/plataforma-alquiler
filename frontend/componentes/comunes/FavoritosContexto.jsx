import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import { del, get, post } from '../../servicios/api.js';

const Contexto = createContext({
  usuario: null,
  ids: new Set(),
  cantidad: 0,
  esFavorito: () => false,
  alternar: async () => {},
});

export function ProveedorFavoritos({ usuario, children }) {
  const [ids, setIds] = useState(() => new Set());
  const idsRef = useRef(ids);
  idsRef.current = ids;

  useEffect(() => {
    if (!usuario || usuario.rol === 'administrador') {
      setIds(new Set());
      return undefined;
    }
    let vigente = true;
    get('/alojamientos/favoritos/ids')
      .then((datos) => {
        if (vigente) setIds(new Set(Array.isArray(datos?.ids) ? datos.ids : []));
      })
      .catch(() => {
        if (vigente) setIds(new Set());
      });
    return () => {
      vigente = false;
    };
  }, [usuario?.usuario_id, usuario?.rol]);

  const alternar = useCallback(
    async (alojamientoId) => {
      if (!usuario) throw new Error('Inicia sesión para guardar favoritos.');
      const yaGuardado = idsRef.current.has(alojamientoId);
      // Actualización optimista: el corazón responde al instante.
      setIds((previos) => {
        const siguientes = new Set(previos);
        if (yaGuardado) siguientes.delete(alojamientoId);
        else siguientes.add(alojamientoId);
        return siguientes;
      });
      try {
        if (yaGuardado) {
          await del(`/alojamientos/${alojamientoId}/favorito`);
        } else {
          await post(`/alojamientos/${alojamientoId}/favorito`, {});
        }
        window.dispatchEvent(new Event('favoritosActualizados'));
      } catch (error) {
        setIds((previos) => {
          const siguientes = new Set(previos);
          if (yaGuardado) siguientes.add(alojamientoId);
          else siguientes.delete(alojamientoId);
          return siguientes;
        });
        throw error;
      }
    },
    [usuario],
  );

  const esFavorito = useCallback((alojamientoId) => ids.has(alojamientoId), [ids]);

  const valor = useMemo(
    () => ({ usuario, ids, cantidad: ids.size, esFavorito, alternar }),
    [usuario, ids, esFavorito, alternar],
  );

  return <Contexto.Provider value={valor}>{children}</Contexto.Provider>;
}

export function useFavoritos() {
  return useContext(Contexto);
}
