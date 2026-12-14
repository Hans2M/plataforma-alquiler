import React, { useEffect, useRef, useState } from 'react';
import { Link, NavLink, useLocation } from 'react-router-dom';
import IconoMarca from './IconoMarca.jsx';
import IconoPanel from './IconosPanel.jsx';
import ModalConfirmacion from './ModalConfirmacion.jsx';
import SelectorIdioma from './SelectorIdioma.jsx';
import { useFavoritos } from './FavoritosContexto.jsx';
import { get } from '../../servicios/api.js';
import { useI18n } from '../../i18n/I18nContexto.jsx';

export default function Encabezado({ usuario, salir, tema, alternarTema }) {
  const { t } = useI18n();
  const oscuro = tema === 'oscuro';
  const etiquetaTema = t(oscuro ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro');
  const { cantidad: favoritos } = useFavoritos();

  const [abierto, setAbierto] = useState(false);
  const [menuUsuario, setMenuUsuario] = useState(false);
  const [confirmandoSalida, setConfirmandoSalida] = useState(false);
  const [alertasSinLeer, setAlertasSinLeer] = useState(0);
  const botonMenu = useRef(null);
  const contenedorUsuario = useRef(null);
  const { pathname } = useLocation();

  useEffect(() => {
    setAbierto(false);
    setMenuUsuario(false);
  }, [pathname]);

  useEffect(() => {
    if (usuario?.rol !== 'buscador') {
      setAlertasSinLeer(0);
      return undefined;
    }
    let vigente = true;
    function cargarAlertas() {
      get('/alojamientos/alertas?limite=1')
        .then((datos) => { if (vigente) setAlertasSinLeer(datos.no_leidas); })
        .catch(() => { if (vigente) setAlertasSinLeer(0); });
    }
    cargarAlertas();
    window.addEventListener('alertasActualizadas', cargarAlertas);
    return () => {
      vigente = false;
      window.removeEventListener('alertasActualizadas', cargarAlertas);
    };
  }, [usuario?.usuario_id, usuario?.rol, pathname]);

  useEffect(() => {
    if (!abierto && !menuUsuario) return undefined;
    function alPresionar(evento) {
      if (evento.key === 'Escape') {
        setMenuUsuario(false);
        setAbierto(false);
        botonMenu.current?.focus();
      }
    }
    function alClicFuera(evento) {
      if (
        menuUsuario
        && contenedorUsuario.current
        && !contenedorUsuario.current.contains(evento.target)
      ) {
        setMenuUsuario(false);
      }
    }
    document.addEventListener('keydown', alPresionar);
    document.addEventListener('mousedown', alClicFuera);
    return () => {
      document.removeEventListener('keydown', alPresionar);
      document.removeEventListener('mousedown', alClicFuera);
    };
  }, [abierto, menuUsuario]);

  const iniciales = (usuario?.nombre_completo || '')
    .trim().split(/\s+/).slice(0, 2).map((p) => p.charAt(0)).join('').toUpperCase();
  const primerNombre = (usuario?.nombre_completo || '').trim().split(/\s+/)[0] || t('Mi cuenta');
  const insigniaAlertas = alertasSinLeer > 0;

  function solicitarSalir() {
    setMenuUsuario(false);
    setAbierto(false);
    setConfirmandoSalida(true);
  }

  function cancelarSalida() {
    setConfirmandoSalida(false);
    requestAnimationFrame(() => {
      contenedorUsuario.current?.querySelector('.botonUsuario')?.focus();
    });
  }

  function confirmarSalida() {
    setConfirmandoSalida(false);
    salir();
  }

  return <>
    <header className="header">
    <div className="contenedor barra">
      <Link className="marca" to="/" aria-label={t('AlojaRed, ir al inicio')}>
        <IconoMarca />
        <span className="marcaTexto">Aloja<span>Red</span></span>
      </Link>
      <nav id="menu-principal" className={abierto ? 'abierta' : ''} aria-label={t('Navegación principal')}>
        <NavLink to="/">{t('Explorar')}</NavLink>
        {usuario
          ? <div className="menuUsuario" ref={contenedorUsuario}>
            <button
              type="button"
              className={`botonUsuario ${menuUsuario ? 'abierto' : ''}`}
              aria-expanded={menuUsuario}
              aria-haspopup="menu"
              aria-controls="menu-usuario"
              onClick={() => setMenuUsuario((valor) => !valor)}
            >
              <span className="avatarNav" aria-hidden="true">
                {usuario.foto_url
                  ? <img src={usuario.foto_url} alt="" />
                  : iniciales}
              </span>
              <span className="nombreUsuario">{primerNombre}</span>
              {insigniaAlertas && <span
                className="contadorAlertas"
                aria-label={t('{n} alertas sin leer', { n: alertasSinLeer })}
              >{alertasSinLeer > 9 ? '9+' : alertasSinLeer}</span>}
              <svg
                className="chevronUsuario"
                viewBox="0 0 24 24"
                width="14"
                height="14"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
                aria-hidden="true"
              >
                <path d="m6 9 6 6 6-6" />
              </svg>
            </button>

            {menuUsuario && <div className="menuUsuarioLista" id="menu-usuario" role="menu">
              <div className="menuUsuarioCabecera">
                <strong>{usuario.nombre_completo}</strong>
                <span>{usuario.correo}</span>
              </div>

              <NavLink role="menuitem" to="/panel">{t('Mi panel')}</NavLink>
              {usuario.rol !== 'administrador' && <NavLink role="menuitem" to="/favoritos">
                {t('Mis favoritos')}
                {favoritos > 0 && <span className="contadorMenu">{favoritos > 99 ? '99+' : favoritos}</span>}
              </NavLink>}
              {usuario.rol === 'buscador' && <NavLink role="menuitem" to="/alertas">
                {t('Alertas')}
                {insigniaAlertas && <span className="contadorMenu">{alertasSinLeer > 9 ? '9+' : alertasSinLeer}</span>}
              </NavLink>}
              {usuario.rol === 'buscador' && <NavLink role="menuitem" to="/companeros">
                {t('Compartir vivienda')}
              </NavLink>}
              {usuario.rol === 'arrendador' && <NavLink role="menuitem" to="/mis-alojamientos">
                {t('Mis alojamientos')}
              </NavLink>}
              {usuario.rol === 'administrador' && <NavLink role="menuitem" to="/administracion">
                {t('Administración')}
              </NavLink>}
              <button type="button" role="menuitem" className="menuUsuarioSalir" onClick={solicitarSalir}>
                {t('Salir')}
              </button>
            </div>}
          </div>
          : <>
            <NavLink to="/ingresar">{t('Ingresar')}</NavLink>
            <Link className="btn" to="/registro">{t('Registrarse')}</Link>
          </>}
        {usuario?.rol !== 'administrador' && <NavLink to="/soporte">{t('Soporte')}</NavLink>}
      </nav>
      <button
        className="botonTema"
        type="button"
        aria-label={etiquetaTema}
        aria-pressed={oscuro}
        title={etiquetaTema}
        onClick={alternarTema}
      >
        <IconoPanel nombre={oscuro ? 'sol' : 'luna'} tamano={20} />
      </button>
      <SelectorIdioma />
      <button
        ref={botonMenu}
        className="menuBoton"
        type="button"
        aria-expanded={abierto}
        aria-controls="menu-principal"
        aria-label={t(abierto ? 'Cerrar menú' : 'Abrir menú')}
        onClick={() => setAbierto(!abierto)}
      >
        <span /><span /><span />
      </button>
    </div>
  </header>
  {confirmandoSalida && <ModalConfirmacion
    titulo={t('¿Cerrar sesión?')}
    mensaje={t('¿Seguro que quieres salir de tu cuenta?')}
    textoConfirmar={t('Sí, salir')}
    textoCancelar={t('Cancelar')}
    onConfirmar={confirmarSalida}
    onCancelar={cancelarSalida}
  />}
  </>;
}
