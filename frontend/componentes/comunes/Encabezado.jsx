import React, { useEffect, useRef, useState } from 'react';
import { Link, NavLink, useLocation } from 'react-router-dom';
import IconoMarca from './IconoMarca.jsx';
import IconoPanel from './IconosPanel.jsx';
import { get } from '../../servicios/api.js';

export default function Encabezado({ usuario, salir, tema, alternarTema }) {
  const oscuro = tema === 'oscuro';
  const etiquetaTema = oscuro ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro';

  const [abierto, setAbierto] = useState(false);
  const [alertasSinLeer, setAlertasSinLeer] = useState(0);
  const botonMenu = useRef(null);
  const { pathname } = useLocation();

  useEffect(() => { setAbierto(false); }, [pathname]);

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
    if (!abierto) return undefined;
    function alPresionar(evento) {
      if (evento.key === 'Escape') {
        setAbierto(false);
        botonMenu.current?.focus();
      }
    }
    document.addEventListener('keydown', alPresionar);
    return () => document.removeEventListener('keydown', alPresionar);
  }, [abierto]);

  const iniciales = (usuario?.nombre_completo || '')
    .trim().split(/\s+/).slice(0, 2).map((p) => p.charAt(0)).join('').toUpperCase();

  function cerrarSesion() {
    setAbierto(false);
    salir();
  }

  return <header className="header">
    <div className="contenedor barra">
      <Link className="marca" to="/" aria-label="AlojaRed, ir al inicio">
        <IconoMarca />
        <span className="marcaTexto">Aloja<span>Red</span></span>
      </Link>
      <nav id="menu-principal" className={abierto ? 'abierta' : ''} aria-label="Navegación principal">
        <NavLink to="/">Explorar</NavLink>
        {usuario && <NavLink to="/panel" className="navPerfil">
          <span className="avatarNav" aria-hidden="true">
            {usuario.foto_url
              ? <img src={usuario.foto_url} alt="" />
              : iniciales}
          </span>
          Mi panel
        </NavLink>}
        {usuario?.rol === 'arrendador' && <NavLink to="/mis-alojamientos">Mis alojamientos</NavLink>}
        {usuario?.rol === 'buscador' && <NavLink to="/companeros">Compartir vivienda</NavLink>}
        {usuario?.rol === 'buscador' && <NavLink to="/alertas" className="navAlertas">
          Alertas
          {alertasSinLeer > 0 && <span
            className="contadorAlertas"
            aria-label={`${alertasSinLeer} alertas sin leer`}
          >{alertasSinLeer > 9 ? '9+' : alertasSinLeer}</span>}
        </NavLink>}
        {usuario?.rol === 'administrador' && <NavLink to="/administracion">Administración</NavLink>}
        {usuario && <NavLink to="/verificacion">Identidad</NavLink>}
        {usuario
          ? <button className="btn secundario" onClick={cerrarSesion}>Salir</button>
          : <><NavLink to="/ingresar">Ingresar</NavLink><Link className="btn" to="/registro">Registrarse</Link></>}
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
      <button
        ref={botonMenu}
        className="menuBoton"
        type="button"
        aria-expanded={abierto}
        aria-controls="menu-principal"
        aria-label={abierto ? 'Cerrar menú' : 'Abrir menú'}
        onClick={() => setAbierto(!abierto)}
      >
        <span /><span /><span />
      </button>
    </div>
  </header>;
}
