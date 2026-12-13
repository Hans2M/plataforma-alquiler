import React from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import Migas from '../../componentes/comunes/Migas.jsx';

const SECCIONES = [
  ['/administracion', 'Resumen', true],
  ['/administracion/usuarios', 'Usuarios'],
  ['/administracion/alojamientos', 'Alojamientos'],
  ['/administracion/reportes', 'Reportes'],
  ['/administracion/auditoria', 'Auditoría'],
  ['/administracion/soporte', 'Soporte'],
  ['/administracion/catalogos', 'Catálogos'],
];

export default function Administracion() {
  return <main className="contenedor seccion adminLayout">
    <Migas items={[{ etiqueta: 'Administración' }]} />

    <header className="adminCabecera">
      <div>
        <p className="etiqueta">ADMINISTRACIÓN</p>
        <h1>Panel de control</h1>
        <p className="textoPequeno">
          Supervisa cuentas, modera publicaciones y consulta la evolución de la
          plataforma.
        </p>
      </div>
    </header>

    <nav className="adminTabs" aria-label="Secciones de administración">
      {SECCIONES.map(([ruta, etiqueta, exacta]) => <NavLink
        key={ruta}
        to={ruta}
        end={exacta}
      >{etiqueta}</NavLink>)}
    </nav>

    <div className="adminContenido">
      <Outlet />
    </div>
  </main>;
}
