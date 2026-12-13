import React, { useEffect, useState } from 'react';
import Mensaje from '../comunes/Mensaje.jsx';
import { post } from '../../servicios/api.js';
import { CATEGORIAS_SOPORTE } from '../../servicios/soporte.js';
import { useI18n } from '../../i18n/I18nContexto.jsx';

const VACIO = {
  nombre: '',
  correo: '',
  categoria: 'cuenta',
  asunto: '',
  mensaje: '',
};

export default function FormularioSoporte({ usuario }) {
  const { t } = useI18n();
  const [datos, setDatos] = useState({
    ...VACIO,
    nombre: usuario?.nombre_completo || '',
    correo: usuario?.correo || '',
  });
  const [error, setError] = useState('');
  const [ticket, setTicket] = useState(null);
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    if (!usuario) return;
    setDatos((previos) => ({
      ...previos,
      nombre: previos.nombre || usuario.nombre_completo || '',
      correo: previos.correo || usuario.correo || '',
    }));
  }, [usuario?.usuario_id]);

  function cambiar(campo, valor) {
    if (error) setError('');
    setDatos({ ...datos, [campo]: valor });
  }

  async function enviar(evento) {
    evento.preventDefault();
    setError('');
    if (datos.mensaje.trim().length < 10) {
      return setError(t('Cuéntanos un poco más: el mensaje debe tener al menos 10 caracteres.'));
    }
    setEnviando(true);
    try {
      const creado = await post('/soporte/mensajes', {
        ...datos,
        nombre: datos.nombre.trim(),
        correo: datos.correo.trim(),
        asunto: datos.asunto.trim(),
        mensaje: datos.mensaje.trim(),
      });
      setTicket(creado);
      setDatos((previos) => ({
        ...previos,
        asunto: '',
        mensaje: '',
      }));
    } catch (e) {
      setError(e.message);
    } finally {
      setEnviando(false);
    }
  }

  if (ticket) {
    return <section className="soporteExito" role="status" aria-live="polite">
      <span className="soporteExitoIcono" aria-hidden="true">✓</span>
      <h3>{t('Mensaje recibido')}</h3>
      <p>
        {t('Tu consulta quedó registrada con el código')}
        {' '}<strong>{ticket.codigo}</strong>. {t('El equipo de soporte responderá al correo indicado.')}
      </p>
      <button className="btn secundario" type="button" onClick={() => setTicket(null)}>
        {t('Enviar otra consulta')}
      </button>
    </section>;
  }

  return <form className="formSoporte" onSubmit={enviar}>
    <div className="soporteFormCabecera">
      <span className="soporteFormIcono" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
          <path d="M21 15a4 4 0 0 1-4 4H8l-5 3V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4Z" />
          <path d="M8 9h8M8 13h5" />
        </svg>
      </span>
      <div>
        <h3>{t('Escríbenos')}</h3>
        <p className="textoPequeno">{t('Para casos personales, consultas que requieran revisión o sugerencias.')}</p>
      </div>
    </div>

    <Mensaje error={error} />

    <div className="filaAuth">
      <label>{t('Nombre completo')}
        <input
          id="soporte-nombre"
          required
          minLength={2}
          maxLength={150}
          autoComplete="name"
          value={datos.nombre}
          onChange={(e) => cambiar('nombre', e.target.value)}
        />
      </label>
      <label>{t('Correo electrónico')}
        <input
          id="soporte-correo"
          required
          type="email"
          maxLength={180}
          autoComplete="email"
          value={datos.correo}
          onChange={(e) => cambiar('correo', e.target.value)}
        />
      </label>
    </div>

    <label>{t('Categoría')}
      <select
        id="soporte-categoria"
        value={datos.categoria}
        onChange={(e) => cambiar('categoria', e.target.value)}
      >
        {CATEGORIAS_SOPORTE.map(([valor, etiqueta]) => <option key={valor} value={valor}>{t(etiqueta)}</option>)}
      </select>
    </label>

    <label>{t('Asunto')}
      <input
        id="soporte-asunto"
        required
        minLength={3}
        maxLength={150}
        placeholder={t('Resumen de tu consulta')}
        value={datos.asunto}
        onChange={(e) => cambiar('asunto', e.target.value)}
      />
    </label>

    <label>{t('Mensaje')}
      <textarea
        id="soporte-mensaje"
        required
        rows={6}
        minLength={10}
        maxLength={2000}
        placeholder={t('Cuéntanos qué necesitas, qué pasó y qué esperabas que ocurriera.')}
        value={datos.mensaje}
        onChange={(e) => cambiar('mensaje', e.target.value)}
      />
      <span className="soporteContador">{datos.mensaje.length}/2000</span>
    </label>

    <p className="soportePrivacidad">{t('Al enviar aceptas que el equipo de AlojaRed use estos datos únicamente para responder tu consulta. No compartas contraseñas ni códigos.')}</p>

    <button className="btn ancho" type="submit" disabled={enviando}>
      {t(enviando ? 'Enviando…' : 'Enviar mensaje al equipo')}
    </button>
  </form>;
}
