import React, { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { consultarDni, get, post } from '../../servicios/api.js';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import MarcoAutenticacion from '../../componentes/autenticacion/MarcoAutenticacion.jsx';
import IconoPanel from '../../componentes/comunes/IconosPanel.jsx';
import IconoOjo from '../../componentes/comunes/IconoOjo.jsx';

const DOCUMENTOS = {
  DNI: { etiqueta: 'DNI', longitud: 8, mensaje: 'El DNI debe tener exactamente 8 dígitos.', patron: /^\d{8}$/ },
  CE: { etiqueta: 'Carné de extranjería', longitud: 9, mensaje: 'El carné de extranjería debe tener exactamente 9 dígitos.', patron: /^\d{9}$/ },
  PASAPORTE: { etiqueta: 'Pasaporte', longitud: 12, mensaje: 'El pasaporte debe tener entre 8 y 12 letras o números.', patron: /^[A-Za-z0-9]{8,12}$/ },
};

const inicial = {
  nombres: '',
  apellido_paterno: '',
  apellido_materno: '',
  correo: '',
  telefono: '',
  tipo_documento: 'DNI',
  numero_documento: '',
  ruc: '',
  contrasena: '',
  confirmacion: '',
};

function validar(f, rol) {
  if (f.nombres.trim().length < 2) return 'Ingresa tus nombres.';
  if (f.apellido_paterno.trim().length < 2) return 'Ingresa tu apellido paterno.';
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.correo.trim())) return 'Ingresa un correo electrónico válido.';
  if (rol === 'arrendador') {
    if (!/^\d{9}$/.test(f.telefono)) return 'El teléfono del arrendador debe tener 9 dígitos (celular para WhatsApp).';
  } else if (f.telefono && !/^\d{7,9}$/.test(f.telefono)) {
    return 'El teléfono debe tener entre 7 y 9 dígitos.';
  }
  const documento = DOCUMENTOS[f.tipo_documento];
  if (!documento.patron.test(f.numero_documento)) return documento.mensaje;
  if (rol === 'arrendador' && !/^\d{11}$/.test(f.ruc)) return 'El RUC debe tener exactamente 11 dígitos.';
  if (f.contrasena.length < 10) return 'La contraseña debe tener al menos 10 caracteres.';
  if (f.contrasena !== f.confirmacion) return 'Las contraseñas no coinciden.';
  return '';
}

export default function Registro() {
  const [rol, setRol] = useState('buscador');
  const [f, setF] = useState(inicial);
  const [error, setError] = useState('');
  const [correcto, setCorrecto] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [verContrasena, setVerContrasena] = useState(false);
  const [verConfirmacion, setVerConfirmacion] = useState(false);
  const [consultandoDni, setConsultandoDni] = useState(false);
  const [avisoDni, setAvisoDni] = useState(null);
  const [correoAviso, setCorreoAviso] = useState(null);
  const [comprobanteDni, setComprobanteDni] = useState(null);
  const [reintentoDni, setReintentoDni] = useState(0);
  const dniConsultado = useRef('');
  const navegar = useNavigate();
  const documento = DOCUMENTOS[f.tipo_documento];
  const coinciden = f.contrasena.length > 0 && f.confirmacion.length > 0 && f.contrasena === f.confirmacion;
  const noCoinciden = f.confirmacion.length > 0 && f.contrasena !== f.confirmacion;
  const esArrendador = rol === 'arrendador';
  const nombreCompleto = [f.nombres, f.apellido_paterno, f.apellido_materno]
    .map((parte) => parte.trim())
    .filter(Boolean)
    .join(' ');
  const nombresBloqueados = f.tipo_documento === 'DNI' && avisoDni?.tipo !== 'error';
  const textoAyuda = consultandoDni
    ? 'Consultando RENIEC…'
    : avisoDni
      ? avisoDni.texto
      : '';

  useEffect(() => {
    if (f.tipo_documento !== 'DNI' || f.numero_documento.length !== 8) {
      setConsultandoDni(false);
      setAvisoDni(null);
      setComprobanteDni(null);
      return undefined;
    }
    if (dniConsultado.current === f.numero_documento) return undefined;

    let activo = true;
    const temporizador = setTimeout(() => {
      dniConsultado.current = f.numero_documento;
      setConsultandoDni(true);
      setAvisoDni(null);
      consultarDni(f.numero_documento)
        .then((datos) => {
          if (!activo) return;
          setF((previo) => ({
            ...previo,
            nombres: datos.nombres || '',
            apellido_paterno: datos.apellido_paterno || '',
            apellido_materno: datos.apellido_materno || '',
          }));
          setComprobanteDni(datos.comprobante_identidad || null);
          setAvisoDni({
            tipo: 'ok',
            texto: 'DNI verificado con RENIEC. Tu cuenta quedará verificada.',
          });
        })
        .catch((err) => {
          if (!activo) return;
          dniConsultado.current = '';
          setComprobanteDni(null);
          setAvisoDni({ tipo: 'error', texto: err.message });
        })
        .finally(() => {
          if (activo) setConsultandoDni(false);
        });
    }, 400);

    return () => {
      activo = false;
      clearTimeout(temporizador);
    };
  }, [f.tipo_documento, f.numero_documento, reintentoDni]);

  useEffect(() => {
    const correo = f.correo.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(correo)) {
      setCorreoAviso(null);
      return undefined;
    }
    let activo = true;
    const temporizador = setTimeout(() => {
      setCorreoAviso({ tipo: 'consultando', texto: 'Verificando correo…' });
      get(`/autenticacion/correo-disponible?correo=${encodeURIComponent(correo)}`)
        .then((datos) => {
          if (!activo) return;
          setCorreoAviso({
            tipo: datos.disponible ? 'ok' : 'error',
            texto: datos.mensaje,
          });
        })
        .catch(() => {
          if (activo) setCorreoAviso(null);
        });
    }, 500);
    return () => {
      activo = false;
      clearTimeout(temporizador);
    };
  }, [f.correo]);

  function reintentarDni() {
    dniConsultado.current = '';
    setReintentoDni((valor) => valor + 1);
  }

  function cambiar(campo, valor) {
    if (error) setError('');
    if (campo === 'ruc') valor = valor.replace(/\D/g, '').slice(0, 11);
    if (campo === 'telefono') valor = valor.replace(/\D/g, '').slice(0, 9);
    if (campo === 'numero_documento') {
      valor = f.tipo_documento === 'PASAPORTE'
        ? valor.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 12)
        : valor.replace(/\D/g, '').slice(0, documento.longitud);
      dniConsultado.current = '';
      setAvisoDni(null);
      setComprobanteDni(null);
      setF({
        ...f,
        numero_documento: valor,
        nombres: '',
        apellido_paterno: '',
        apellido_materno: '',
      });
      return;
    }
    setF({ ...f, [campo]: valor });
  }

  function cambiarRol(valor) {
    setF({ ...f, ruc: '' });
    setRol(valor);
  }

  async function enviar(e) {
    e.preventDefault();
    setError('');
    setCorrecto('');
    if (consultandoDni) return setError('Espera a que terminemos de consultar tu DNI.');
    const problema = validar(f, rol);
    if (problema) return setError(problema);
    if (correoAviso?.tipo === 'error') return setError(correoAviso.texto);
    if (correoAviso?.tipo === 'consultando') {
      return setError('Espera a que terminemos de verificar tu correo.');
    }
    setEnviando(true);
    try {
      const datos = {
        nombre_completo: nombreCompleto,
        correo: f.correo.trim(),
        contrasena: f.contrasena,
        tipo_documento: f.tipo_documento,
        numero_documento: f.numero_documento,
      };
      if (f.telefono) datos.telefono = f.telefono;
      if (f.tipo_documento === 'DNI' && comprobanteDni) {
        datos.comprobante_identidad = comprobanteDni;
      }
      if (rol === 'arrendador') {
        datos.telefono = f.telefono;
        datos.ruc = f.ruc;
      }
      await post('/autenticacion/registro/' + rol, datos);
      setCorrecto('Cuenta creada. Ahora puedes ingresar.');
      setTimeout(() => navegar('/ingresar'), 900);
    } catch (err) {
      setError(err.message);
    } finally {
      setEnviando(false);
    }
  }

  return <MarcoAutenticacion variante="registro">
    <header className="cabeceraAuth">
      <p className="etiqueta">ÚNETE A LA PLATAFORMA</p>
      <h1>Crear una cuenta</h1>
      <p>Publica o encuentra alojamiento con contacto seguro y verificado.</p>
    </header>

    <Mensaje error={error} correcto={correcto} />

    <form className="formAuth" onSubmit={enviar} noValidate>
      <fieldset className="grupoRol">
        <legend>Tipo de cuenta</legend>
        <div className="rolesAuth">
          <label className={`rolAuth ${rol === 'buscador' ? 'activo' : ''}`}>
            <input
              type="radio"
              name="rol"
              value="buscador"
              aria-label="Buscador de alojamiento"
              checked={rol === 'buscador'}
              onChange={() => cambiarRol('buscador')}
            />
            <span className="rolIcono"><IconoPanel nombre="buscar" tamano={20} /></span>
            <span className="rolTexto">
              <strong>Busco alojamiento</strong>
              <small>Habitaciones, departamentos y compañeros.</small>
            </span>
            <span className="rolMarca" aria-hidden="true" />
          </label>

          <label className={`rolAuth ${rol === 'arrendador' ? 'activo' : ''}`}>
            <input
              type="radio"
              name="rol"
              value="arrendador"
              aria-label="Arrendador"
              checked={rol === 'arrendador'}
              onChange={() => cambiarRol('arrendador')}
            />
            <span className="rolIcono"><IconoPanel nombre="casa" tamano={20} /></span>
            <span className="rolTexto">
              <strong>Ofrezco alojamiento</strong>
              <small>Publica y recibe contactos por WhatsApp.</small>
            </span>
            <span className="rolMarca" aria-hidden="true" />
          </label>
        </div>
      </fieldset>

      <div className="seccionAuth">
        <h2>Documento de identidad</h2>

        <div className="filaAuth">
          <label>Tipo de documento
            <select
              value={f.tipo_documento}
              onChange={e => {
                dniConsultado.current = '';
                setAvisoDni(null);
                setConsultandoDni(false);
                setComprobanteDni(null);
                setF({ ...f, tipo_documento: e.target.value, numero_documento: '', nombres: '', apellido_paterno: '', apellido_materno: '' });
              }}
            >
              <option value="DNI">DNI</option>
              <option value="CE">Carné de extranjería</option>
              <option value="PASAPORTE">Pasaporte</option>
            </select>
          </label>

          <label>Número de {documento.etiqueta}
            <input
              required
              inputMode={f.tipo_documento === 'PASAPORTE' ? 'text' : 'numeric'}
              id="registro-documento"
              autoComplete="off"
              maxLength={documento.longitud}
              value={f.numero_documento}
              onChange={e => cambiar('numero_documento', e.target.value)}
            />
            {textoAyuda && (
              <span
                className={`ayudaCampo ${avisoDni?.tipo === 'ok' ? 'ayudaExito' : avisoDni?.tipo === 'error' ? 'ayudaError' : ''}`}
                aria-live="polite"
              >
                {textoAyuda}
                {f.tipo_documento === 'DNI' && avisoDni?.tipo === 'error' && !consultandoDni && (
                  <> <button type="button" className="enlaceAviso" onClick={reintentarDni}>Reintentar</button></>
                )}
              </span>
            )}
          </label>
        </div>
      </div>

      <div className="seccionAuth">
        <h2>Nombres y apellidos</h2>

        <label>Nombres
          <input
            required
            readOnly={nombresBloqueados}
            autoComplete="given-name"
            maxLength={80}
            id="registro-nombres"
            placeholder={nombresBloqueados ? 'Se completa con tu DNI' : 'Tus nombres'}
            value={f.nombres}
            onChange={e => cambiar('nombres', e.target.value)}
          />
        </label>

        <div className="filaAuth">
          <label>Apellido paterno
            <input
              required
              readOnly={nombresBloqueados}
              autoComplete="family-name"
              maxLength={80}
              id="registro-apellido-paterno"
              placeholder={nombresBloqueados ? 'Se completa con tu DNI' : 'Tu apellido paterno'}
              value={f.apellido_paterno}
              onChange={e => cambiar('apellido_paterno', e.target.value)}
            />
          </label>

          <label>Apellido materno
            <input
              readOnly={nombresBloqueados}
              autoComplete="family-name"
              maxLength={80}
              id="registro-apellido-materno"
              placeholder={nombresBloqueados ? 'Se completa con tu DNI' : 'Tu apellido materno'}
              value={f.apellido_materno}
              onChange={e => cambiar('apellido_materno', e.target.value)}
            />
          </label>
        </div>
      </div>

      <div className="seccionAuth">
        <h2>Datos de contacto</h2>

        <div className="filaAuth">
          <label>Correo electrónico
            <input required type="email" autoComplete="email" inputMode="email" maxLength={180} id="registro-correo" placeholder="tucorreo@gmail.com" value={f.correo} onChange={e => cambiar('correo', e.target.value)} />
            {correoAviso && <span
              className={`ayudaCampo ${correoAviso.tipo === 'ok' ? 'ayudaExito' : correoAviso.tipo === 'error' ? 'ayudaError' : ''}`}
              aria-live="polite"
            >{correoAviso.texto}</span>}
          </label>

          <label>Teléfono / WhatsApp {esArrendador ? '(obligatorio)' : '(opcional)'}
            <input
              required={esArrendador}
              type="tel"
              autoComplete="tel"
              inputMode="numeric"
              id="registro-telefono"
              placeholder="987654321"
              maxLength={9}
              value={f.telefono}
              onChange={e => cambiar('telefono', e.target.value)}
            />
            <span className="ayudaCampo">
              {esArrendador
                ? '9 dígitos.'
                : 'Opcional. Entre 7 y 9 dígitos.'}
            </span>
          </label>
        </div>

        {esArrendador && <label>RUC
          <input required inputMode="numeric" id="registro-ruc" autoComplete="off" placeholder="20123456789" maxLength={11} value={f.ruc} onChange={e => cambiar('ruc', e.target.value)} />
          <span className="ayudaCampo">11 dígitos. Obligatorio para publicar alojamientos.</span>
        </label>}
      </div>

      <div className="seccionAuth">
        <h2>Seguridad</h2>

        <div className="filaAuth">
          <div className="campoConEtiqueta">
            <label htmlFor="registro-contrasena">Contraseña</label>
            <span className="campoClave">
              <input
                required
                type={verContrasena ? 'text' : 'password'}
                autoComplete="new-password"
                minLength={10}
                maxLength={128}
                id="registro-contrasena"
                placeholder="Mínimo 10 caracteres"
                className={coinciden ? 'coincide' : noCoinciden ? 'noCoincide' : ''}
                value={f.contrasena}
                onChange={e => cambiar('contrasena', e.target.value)}
              />
              <button
                type="button"
                className="botonVer"
                aria-label={verContrasena ? 'Ocultar contraseña' : 'Mostrar contraseña'}
                aria-pressed={verContrasena}
                title={verContrasena ? 'Ocultar contraseña' : 'Mostrar contraseña'}
                onClick={e => { e.preventDefault(); setVerContrasena(v => !v); }}
              ><IconoOjo abierto={verContrasena} /></button>
            </span>
            <span className="ayudaCampo">Mínimo 10 caracteres.</span>
          </div>

          <div className="campoConEtiqueta">
            <label htmlFor="registro-confirmacion">Repetir contraseña</label>
            <span className="campoClave">
              <input
                required
                type={verConfirmacion ? 'text' : 'password'}
                autoComplete="new-password"
                minLength={10}
                maxLength={128}
                id="registro-confirmacion"
                placeholder="Repite tu contraseña"
                className={coinciden ? 'coincide' : noCoinciden ? 'noCoincide' : ''}
                value={f.confirmacion}
                onChange={e => cambiar('confirmacion', e.target.value)}
              />
              <button
                type="button"
                className="botonVer"
                aria-label={verConfirmacion ? 'Ocultar repetición de contraseña' : 'Mostrar repetición de contraseña'}
                aria-pressed={verConfirmacion}
                title={verConfirmacion ? 'Ocultar repetición de contraseña' : 'Mostrar repetición de contraseña'}
                onClick={e => { e.preventDefault(); setVerConfirmacion(v => !v); }}
              ><IconoOjo abierto={verConfirmacion} /></button>
            </span>
            {coinciden && <span className="ayudaCampo ayudaExito">✓ Las contraseñas coinciden.</span>}
            {noCoinciden && <span className="ayudaCampo ayudaError">Las contraseñas aún no coinciden.</span>}
          </div>
        </div>
      </div>

      <button className="btn ancho btnAuth" type="submit" disabled={enviando || consultandoDni}>
        {consultandoDni ? 'Consultando DNI…' : enviando ? 'Creando cuenta…' : 'Registrarme'}
        {!enviando && !consultandoDni && <span aria-hidden="true">→</span>}
      </button>
    </form>

    <p className="pieAuth">
      <span>¿Ya tienes una cuenta?</span>
      <Link to="/ingresar">Iniciar sesión</Link>
    </p>
  </MarcoAutenticacion>;
}
