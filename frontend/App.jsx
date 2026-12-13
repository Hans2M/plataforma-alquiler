import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Encabezado from './componentes/comunes/Encabezado.jsx';
import { ProveedorFavoritos } from './componentes/comunes/FavoritosContexto.jsx';
import Rutas from './rutas/Rutas.jsx';
import { perfilActual, cerrarSesion } from './servicios/autenticacion.js';
import { aplicarTema, guardarTema, temaGuardado, temaInicial } from './servicios/tema.js';
import { useI18n } from './i18n/I18nContexto.jsx';

export default function App() {
  const [usuario, setUsuario] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [tema, setTema] = useState(temaInicial);
  const navegar = useNavigate();
  const { t } = useI18n();

  useEffect(() => {
    perfilActual()
      .then(setUsuario)
      .catch(() => {})
      .finally(() => setCargando(false));
  }, []);

  useEffect(() => {
    aplicarTema(tema);
  }, [tema]);

  useEffect(() => {
    const consulta = window.matchMedia?.('(prefers-color-scheme: dark)');
    if (!consulta) return undefined;
    const alCambiar = (evento) => {
      if (!temaGuardado()) setTema(evento.matches ? 'oscuro' : 'claro');
    };
    consulta.addEventListener?.('change', alCambiar);
    return () => consulta.removeEventListener?.('change', alCambiar);
  }, []);

  async function salir() {
    await cerrarSesion();
    setUsuario(null);
    navegar('/');
  }

  function alternarTema() {
    setTema((actual) => {
      const nuevo = actual === 'oscuro' ? 'claro' : 'oscuro';
      guardarTema(nuevo);
      return nuevo;
    });
  }

  return <>
    <a className="saltarContenido" href="#contenido">{t('Saltar al contenido')}</a>
    <ProveedorFavoritos usuario={usuario}>
      <Encabezado
        usuario={usuario}
        salir={salir}
        tema={tema}
        alternarTema={alternarTema}
      />
      <div id="contenido" tabIndex={-1}>
        {cargando
          ? <main className="contenedor seccion">{t('Cargando sesión…')}</main>
          : <Rutas usuario={usuario} alIngresar={setUsuario} />}
      </div>
    </ProveedorFavoritos>
    <footer className="pie">
      <div className="contenedor pieContenido">
        <div className="pieMarca">
          <span className="pieNombre">AlojaRed</span>
          <span className="pieLema">
            {t('Encuentra tu espacio y a las personas con quienes compartirlo.')}
          </span>
        </div>
        <p className="pieMeta">
          {t('Plataforma web de gestión y búsqueda de alojamientos')}
          <span aria-hidden="true"> · </span>
          {t('Proyecto académico 2026-II')}
        </p>
      </div>
    </footer>
  </>;
}
