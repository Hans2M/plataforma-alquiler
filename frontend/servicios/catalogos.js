import { useEffect, useState } from 'react';
import { get } from './api.js';

export const CATALOGOS_VACIOS = {
  tipos: [],
  departamentos: [],
  comodidades: [],
};

/**
 * Carga los catálogos públicos de alojamiento (tipos, árbol UBIGEO y
 * comodidades reales). Si una petición falla, la interfaz sigue
 * funcionando con los valores heredados que ya mostraba antes.
 */
export function useCatalogosAlojamiento() {
  const [catalogos, setCatalogos] = useState(CATALOGOS_VACIOS);

  useEffect(() => {
    let vigente = true;
    Promise.all([
      get('/catalogos/alojamientos'),
      get('/alojamientos/comodidades').catch(() => []),
    ])
      .then(([datos, comodidades]) => {
        if (!vigente) return;
        setCatalogos({
          tipos: datos?.tipos || [],
          departamentos: datos?.departamentos || [],
          comodidades: Array.isArray(comodidades) ? comodidades : [],
        });
      })
      .catch(() => { /* Los formularios mantienen la selección manual. */ });
    return () => { vigente = false; };
  }, []);

  return catalogos;
}

/** Busca un distrito dentro del árbol UBIGEO y devuelve su contexto. */
export function buscarDistrito(departamentos, distritoId) {
  const id = Number(distritoId);
  if (!id) return null;
  for (const departamento of departamentos || []) {
    for (const provincia of departamento.provincias || []) {
      for (const distrito of provincia.distritos || []) {
        if (distrito.distrito_id === id) {
          return { departamento, provincia, distrito };
        }
      }
    }
  }
  return null;
}

/** Texto legible para mostrar una ubicación guardada. */
export function nombreDistrito(departamentos, distritoId) {
  const hallado = buscarDistrito(departamentos, distritoId);
  if (!hallado) return '';
  return `${hallado.distrito.nombre}, ${hallado.provincia.nombre}, ${hallado.departamento.nombre}`;
}
