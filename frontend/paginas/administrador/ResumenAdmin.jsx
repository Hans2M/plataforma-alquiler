import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import GraficoBarras from '../../componentes/administrador/GraficoBarras.jsx';
import GraficoDona from '../../componentes/administrador/GraficoDona.jsx';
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
  usuarios_verificados: 0,
  alojamientos_total: 0,
  alojamientos_activos: 0,
  alojamientos_inactivos: 0,
  alojamientos_alquilados: 0,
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
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    let vigente = true;
    get('/administracion/resumen')
      .then((resumen) => {
        if (vigente) setDatos({ ...VACIO, ...resumen });
      })
      .catch((e) => { if (vigente) setError(e.message); })
      .finally(() => { if (vigente) setCargando(false); });
    return () => { vigente = false; };
  }, []);

  const verificadas = datos.usuarios_verificados
    || Math.max(0, datos.usuarios_total - datos.cuentas_pendientes - datos.cuentas_suspendidas);
  const conversion = datos.vistas
    ? ((datos.contactos / datos.vistas) * 100).toFixed(1)
    : '0.0';
  const interaccion = datos.vistas
    ? (((datos.contactos + datos.favoritos) / datos.vistas) * 100).toFixed(1)
    : '0.0';

  return <>
    <Mensaje error={error} />
    {cargando && <p>Cargando indicadores…</p>}

    <section className="panel panelAdmin resumenEjecutivo">
      <div>
        <p className="etiqueta">PANORAMA GENERAL</p>
        <h2>La plataforma en una mirada</h2>
        <p>
          Hay <strong>{numero(datos.alojamientos_activos)}</strong> publicaciones
          activas y <strong>{numero(datos.usuarios_total)}</strong> cuentas
          registradas. La actividad acumulada registra
          {' '}<strong>{numero(datos.vistas)}</strong> vistas y
          {' '}<strong>{numero(datos.contactos)}</strong> contactos.
        </p>
      </div>
      <div className="resumenEjecutivoDatos">
        <div>
          <strong>{conversion}%</strong>
          <span>Conversión vista → contacto</span>
        </div>
        <div>
          <strong>{interaccion}%</strong>
          <span>Interacción total</span>
        </div>
        <div>
          <strong>{numero(datos.cuentas_pendientes)}</strong>
          <span>Cuentas por revisar</span>
        </div>
      </div>
    </section>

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
        detalle={`${conversion}% de conversión`}
        tono="ok"
      />
      <TarjetaKpi
        titulo="Cuentas verificadas"
        valor={numero(verificadas)}
        detalle={`${numero(datos.cuentas_pendientes)} pendientes`}
      />
      <TarjetaKpi
        titulo="Cuentas por revisar"
        valor={numero(datos.cuentas_pendientes)}
        detalle={`${numero(datos.verificaciones_pendientes)} documentos`}
        tono={datos.cuentas_pendientes ? 'alerta' : ''}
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
        <h2>Estado de las cuentas</h2>
        <p className="textoPequeno">
          Verificación y situación actual de la comunidad.
        </p>
        <GraficoDona
          titulo="Estado de las cuentas"
          centro="cuentas"
          datos={[
            { etiqueta: 'Verificadas', valor: verificadas },
            { etiqueta: 'Pendientes', valor: datos.cuentas_pendientes },
            { etiqueta: 'Suspendidas', valor: datos.cuentas_suspendidas },
          ]}
        />
      </section>

      <section className="panel panelAdmin">
        <h2>Estado de las publicaciones</h2>
        <p className="textoPequeno">
          Disponibilidad del catálogo y publicaciones promovidas.
        </p>
        <GraficoDona
          titulo="Estado de las publicaciones"
          centro="publicaciones"
          datos={[
            { etiqueta: 'Activas', valor: datos.alojamientos_activos },
            { etiqueta: 'Inactivas', valor: datos.alojamientos_inactivos },
            { etiqueta: 'Alquiladas', valor: datos.alojamientos_alquilados },
          ]}
        />
        <p className="textoPequeno">
          {numero(datos.alojamientos_destacados)} publicaciones destacadas.
        </p>
      </section>
    </div>

    <div className="adminDosColumnas">
      <section className="panel panelAdmin">
        <h2>Embudo de demanda</h2>
        <p className="textoPequeno">
          Cómo pasan los usuarios de la visita al contacto.
        </p>
        <GraficoBarras datos={[
          { etiqueta: 'Vistas', valor: datos.vistas },
          { etiqueta: 'Contactos', valor: datos.contactos },
          { etiqueta: 'Favoritos', valor: datos.favoritos },
          { etiqueta: 'Alertas', valor: datos.alertas },
        ]} />
      </section>

      <section className="panel panelAdmin">
        <h2>Distribución de cuentas</h2>
        <p className="textoPequeno">
          Composición de la comunidad por rol.
        </p>
        <GraficoBarras datos={[
          { etiqueta: 'Buscadores', valor: datos.buscadores },
          { etiqueta: 'Arrendadores', valor: datos.arrendadores },
          { etiqueta: 'Administradores', valor: datos.administradores },
        ]} />
      </section>
    </div>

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
  </>;
}
