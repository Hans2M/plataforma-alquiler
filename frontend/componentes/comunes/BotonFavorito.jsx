import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useFavoritos } from './FavoritosContexto.jsx';

export default function BotonFavorito({ alojamientoId, className = '' }) {
  const { usuario, esFavorito, alternar } = useFavoritos();
  const navegar = useNavigate();
  const [guardando, setGuardando] = useState(false);
  const activo = esFavorito(alojamientoId);

  // El administrador supervisa la plataforma; no usa favoritos.
  if (usuario?.rol === 'administrador') return null;

  async function alAlternar(evento) {
    evento.preventDefault();
    evento.stopPropagation();
    if (!usuario) {
      navegar('/ingresar');
      return;
    }
    if (guardando) return;
    setGuardando(true);
    try {
      await alternar(alojamientoId);
    } catch (_) {
      // El contexto revierte el cambio; no interrumpimos la navegación.
    } finally {
      setGuardando(false);
    }
  }

  const etiqueta = activo
    ? 'Quitar de mis favoritos'
    : 'Guardar en mis favoritos';

  return <button
    type="button"
    className={`botonFavorito ${activo ? 'activo' : ''} ${className}`.trim()}
    aria-pressed={activo}
    aria-label={etiqueta}
    title={etiqueta}
    onClick={alAlternar}
    disabled={guardando}
  >
    <svg
      viewBox="0 0 24 24"
      width="20"
      height="20"
      fill={activo ? 'currentColor' : 'none'}
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78L12 21.23l8.84-8.84a5.5 5.5 0 0 0 0-7.78Z" />
    </svg>
  </button>;
}
