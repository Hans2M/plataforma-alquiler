import React from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import Inicio from '../paginas/buscador/Inicio.jsx';
import DetalleAlojamiento from '../paginas/buscador/DetalleAlojamiento.jsx';
import Login from '../paginas/autenticacion/Login.jsx';
import Registro from '../paginas/autenticacion/Registro.jsx';
import Panel from '../paginas/buscador/Panel.jsx';
import Companeros from '../paginas/buscador/Companeros.jsx';
import Alertas from '../paginas/buscador/Alertas.jsx';
import Favoritos from '../paginas/buscador/Favoritos.jsx';
import Soporte from '../paginas/soporte/Soporte.jsx';
import MisAlojamientos from '../paginas/arrendador/MisAlojamientos.jsx';
import Administracion from '../paginas/administrador/Administracion.jsx';
import ResumenAdmin from '../paginas/administrador/ResumenAdmin.jsx';
import UsuariosAdmin from '../paginas/administrador/UsuariosAdmin.jsx';
import AlojamientosAdmin from '../paginas/administrador/AlojamientosAdmin.jsx';
import ReportesAdmin from '../paginas/administrador/ReportesAdmin.jsx';
import AuditoriaAdmin from '../paginas/administrador/AuditoriaAdmin.jsx';
import SoporteAdmin from '../paginas/administrador/SoporteAdmin.jsx';
import Catalogos from '../paginas/administrador/Catalogos.jsx';

function Proteger({usuario,roles,children}) {
  if (!usuario) return <Navigate to="/ingresar" replace/>;
  if (roles && !roles.includes(usuario.rol)) return <Navigate to="/panel" replace/>;
  return children;
}
export default function Rutas({usuario,alIngresar}){
 return <Routes>
  <Route path="/" element={<Inicio usuario={usuario}/>}/>
  <Route path="/alojamientos/:id" element={<DetalleAlojamiento usuario={usuario}/>}/>
  <Route path="/ingresar" element={usuario?<Navigate to="/" replace/>:<Login alIngresar={alIngresar}/>}/>
  <Route path="/registro" element={<Registro/>}/>
  <Route path="/soporte" element={
    usuario?.rol === 'administrador'
      ? <Navigate to="/administracion/soporte" replace/>
      : <Soporte usuario={usuario}/>
  }/>
  <Route path="/panel" element={<Proteger usuario={usuario}><Panel usuario={usuario} alActualizar={alIngresar}/></Proteger>}/>
  <Route path="/favoritos" element={
    usuario?.rol === 'administrador'
      ? <Navigate to="/administracion" replace/>
      : <Proteger usuario={usuario} roles={['buscador', 'arrendador']}><Favoritos/></Proteger>
  }/>
  <Route path="/mis-alojamientos" element={<Proteger usuario={usuario} roles={['arrendador']}><MisAlojamientos/></Proteger>}/>
  <Route path="/companeros" element={<Proteger usuario={usuario} roles={['buscador']}><Companeros/></Proteger>}/>
  <Route path="/alertas" element={<Proteger usuario={usuario} roles={['buscador']}><Alertas/></Proteger>}/>
  <Route path="/administracion" element={<Proteger usuario={usuario} roles={['administrador']}><Administracion/></Proteger>}>
    <Route index element={<ResumenAdmin/>}/>
    <Route path="usuarios" element={<UsuariosAdmin/>}/>
    <Route path="alojamientos" element={<AlojamientosAdmin/>}/>
    <Route path="reportes" element={<ReportesAdmin/>}/>
    <Route path="auditoria" element={<AuditoriaAdmin/>}/>
    <Route path="soporte" element={<SoporteAdmin/>}/>
    <Route path="catalogos" element={<Catalogos/>}/>
  </Route>
  <Route path="*" element={<Navigate to="/"/>}/>
 </Routes>
}
