import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import GraficoBarras from '../../componentes/administrador/GraficoBarras.jsx';
import TarjetaKpi from '../../componentes/administrador/TarjetaKpi.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import { get } from '../../servicios/api.js';

const VACIO = {
  usuarios_total: 0,
  buscadores: 0,
  arrendadores: 0,
  administradores: 0,
  cuentas_pendientes: 0,
  cuentas_suspendidas: 0,
  alojamientos_total: 0,
  alojamientos_activos: 0,
  alojamientos_inactivos: 0,
  alojamientos_destacados: 0,
  vistas: 0,
  contactos: 0,
  favoritos: 0,
  alertas: 0,
  verificaciones_pendientes: 0,
  accesos_24h: 0,
  registros_30d: 0,
};

const numero = (valor) => Number(valor || 0).toLocaleString('es-PE');

export default function ResumenAdmin() {
  const [datos, setDatos] = useState(VACIO);
  const [config, setConfig] = useState(null);
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    let vigente = true;
    Promise.all([
      get('/administracion/resumen'),
      get('/administracion/configuracion'),
    ])
      .then(([resumen, configuracion]) => {
        if (!vigente) return;
        setDatos({ ...VACIO, ...resumen });
        setConfig(configuracion);
      })
      .catch((e) => { if (vigente) setError(e.message); })
      .finally(() => { if (vigente) setCargando(false); });
    return () => { vigente = false; };
  }, []);

  return <>
    <Mensaje error={error} />
    {cargando && <p>Cargando indicadores…</p>}

    <section className="kpiGrid" aria-label="Indicadores principales">
      <TarjetaKpi
        titulo="Usuarios"
        valor={numero(datos.usuarios_total)}
        detalle={`${numero(datos.registros_30d)} nuevos en 30 días`}
      />
      <TarjetaKpi
        titulo="Publicaciones activas"
        valor={numero(datos.alojamientos_activos)}
        detalle={`${numero(datos.alojamientos_total)} en total`}
        tono="ok"
      />
      <TarjetaKpi
        titulo="Vistas"
        valor={numero(datos.vistas)}
        detalle="Acumuladas en el catálogo"
      />
      <TarjetaKpi
        titulo="Contactos"
        valor={numero(datos.contactos)}
        detalle="Intenciones de contacto"
        tono="ok"
      />
      <TarjetaKpi
        titulo="Cuentas pendientes"
        valor={numero(datos.cuentas_pendientes)}
        detalle={`${numero(datos.verificaciones_pendientes)} documentos por revisar`}
        tono={datos.cuentas_pendientes ? 'alerta' : ''}
      />
      <TarjetaKpi
        titulo="Destacadas"
        valor={numero(datos.alojamientos_destacados)}
        detalle="Publicaciones promovidas"
      />
      <TarjetaKpi
        titulo="Favoritos"
        valor={numero(datos.favoritos)}
        detalle="Guardados por usuarios"
      />
      <TarjetaKpi
        titulo="Accesos 24 h"
        valor={numero(datos.accesos_24h)}
        detalle={`${numero(datos.alertas)} alertas generadas`}
      />
    </section>

    <div className="adminDosColumnas">
      <section className="panel panelAdmin">
        <h2>Distribución de cuentas</h2>
        <p className="textoPequeno">Composición actual de la comunidad.</p>
        <GraficoBarras datos={[
          { etiqueta: 'Buscadores', valor: datos.buscadores },
          { etiqueta: 'Arrendadores', valor: datos.arrendadores },
          { etiqueta: 'Administradores', valor: datos.administradores },
          { etiqueta: 'Pendientes', valor: datos.cuentas_pendientes },
          { etiqueta: 'Suspendidas', valor: datos.cuentas_suspendidas },
        ]} />
      </section>

      <section className="panel panelAdmin">
        <h2>Actividad del catálogo</h2>
        <p className="textoPequeno">Señales de demanda registradas.</p>
        <GraficoBarras datos={[
          { etiqueta: 'Vistas', valor: datos.vistas },
          { etiqueta: 'Contactos', valor: datos.contactos },
          { etiqueta: 'Favoritos', valor: datos.favoritos },
          { etiqueta: 'Alertas', valor: datos.alertas },
          { etiqueta: 'Inactivas', valor: datos.alojamientos_inactivos },
        ]} />
      </section>
    </div>

    <div className="adminDosColumnas">
      <section className="panel panelAdmin">
        <h2>Accesos rápidos</h2>
        <div className="adminAccesos">
          <Link className="opcionAdmin" to="/administracion/usuarios">
            <strong>Gestionar usuarios</strong>
            <small>Buscar, verificar y suspender cuentas.</small>
          </Link>
          <Link className="opcionAdmin" to="/administracion/alojamientos">
            <strong>Moderar publicaciones</strong>
            <small>Destacar, ocultar o cambiar el estado.</small>
          </Link>
          <Link className="opcionAdmin" to="/administracion/reportes">
            <strong>Reportes y exportación</strong>
            <small>Oferta, demanda y actividad en CSV/PDF.</small>
          </Link>
          <Link className="opcionAdmin" to="/administracion/auditoria">
            <strong>Auditoría</strong>
            <small>Historial de acciones administrativas.</small>
          </Link>
        </div>
      </section>

      <section className="panel panelAdmin">
        <h2>Configuración segura</h2>
        <p className="textoPequeno">
          Valores activos del entorno. Los secretos nunca se muestran.
        </p>
        {config
          ? <div className="configGrid">
            <div><span>Entorno</span><strong>{config.app_env}</strong></div>
            <div><span>Nivel de log</span><strong>{config.log_level}</strong></div>
            <div><span>Token</span><strong>{config.access_token_minutes} min</strong></div>
            <div><span>Subida máxima</span><strong>{config.max_upload_mb} MB</strong></div>
            <div><span>Almacenamiento</span><strong>{config.almacenamiento}</strong></div>
            <div><span>RENIEC</span><strong>{config.reniec_configurada ? 'Configurada' : 'No configurada'}</strong></div>
          </div>
          : <p className="textoPequeno">Cargando configuración…</p>}
      </section>
    </div>
  </>;
}
