import React, { useEffect, useRef, useState } from 'react';
import { FAQS_POR_DEFECTO, responder } from '../../servicios/soporte.js';
import { get } from '../../servicios/api.js';
import { useI18n } from '../../i18n/I18nContexto.jsx';

let secuencia = 0;
const nuevoId = () => {
  secuencia += 1;
  return `${Date.now()}-${secuencia}`;
};

function hora(idioma) {
  return new Date().toLocaleTimeString(idioma === 'en' ? 'en-US' : 'es-PE', {
    hour: '2-digit',
    minute: '2-digit',
  });
}

function AvatarBot() {
  return <span className="chatAvatar bot" aria-hidden="true">
    <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <rect x="4" y="7" width="16" height="12" rx="4" />
      <path d="M12 3v4M8.5 12h.01M15.5 12h.01M9 16h6" />
    </svg>
  </span>;
}

function AvatarUsuario({ usuario }) {
  const { t } = useI18n();
  const iniciales = (usuario?.nombre_completo || t('Tú'))
    .trim().split(/\s+/).slice(0, 2).map((p) => p.charAt(0)).join('').toUpperCase();
  return <span className="chatAvatar usuario" aria-hidden="true">{iniciales}</span>;
}

export default function ChatSoporte({ usuario, onAbrirFormulario }) {
  const { t, idioma } = useI18n();
  const [mensajes, setMensajes] = useState([{
    id: nuevoId(),
    autor: 'bot',
    texto:
      t('¡Hola! Soy el asistente virtual de AlojaRed. Puedo responder tus dudas sobre búsqueda, favoritos, publicaciones, contacto, convivencia, seguridad y uso del sistema. ¿En qué te ayudo?'),
    sugerencias: [],
    hora: hora(idioma),
  }]);
  const [faqs, setFaqs] = useState(FAQS_POR_DEFECTO);
  const [texto, setTexto] = useState('');
  const [escribiendo, setEscribiendo] = useState(false);
  const fin = useRef(null);
  const temporizador = useRef(null);

  useEffect(() => () => clearTimeout(temporizador.current), []);

  useEffect(() => {
    let vigente = true;
    get('/soporte/faqs')
      .then((datos) => {
        if (!vigente || !Array.isArray(datos) || !datos.length) return;
        setFaqs(datos.map((faq) => ({ ...faq, id: faq.faq_id })));
      })
      .catch(() => {});
    return () => { vigente = false; };
  }, []);

  useEffect(() => {
    fin.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }, [mensajes, escribiendo]);

  function agregar(mensaje) {
    setMensajes((previos) => [...previos, { id: nuevoId(), hora: hora(idioma), ...mensaje }]);
  }

  function responderCon(retraso, construir) {
    setEscribiendo(true);
    clearTimeout(temporizador.current);
    temporizador.current = setTimeout(() => {
      const respuesta = construir();
      setEscribiendo(false);
      agregar({
        autor: 'bot',
        texto: respuesta.texto,
        sugerencias: respuesta.sugerencias || [],
        formulario: Boolean(respuesta.formulario),
      });
    }, retraso);
  }

  function enviar(textoLibre) {
    const valor = String(textoLibre || '').trim();
    if (!valor || escribiendo) return;
    agregar({ autor: 'usuario', texto: valor });
    setTexto('');
    responderCon(480, () => responder(valor, faqs));
  }

  function preguntarFaq(faq) {
    if (!faq || escribiendo) return;
    agregar({ autor: 'usuario', texto: faq.pregunta });
    responderCon(420, () => ({
      texto: faq.respuesta,
      sugerencias: faqs
        .filter((item) => item.id !== faq.id)
        .slice(0, 3),
    }));
  }

  function reiniciar() {
    clearTimeout(temporizador.current);
    setEscribiendo(false);
    setMensajes([{
      id: nuevoId(),
      autor: 'bot',
      texto:
        t('Conversación reiniciada. ¿Qué necesitas saber sobre AlojaRed?'),
      sugerencias: faqs.slice(0, 4),
      hora: hora(idioma),
    }]);
  }

  const ultimoBot = [...mensajes].reverse().find((m) => m.autor === 'bot');
  const sugerencias = (ultimoBot?.sugerencias?.length
    ? ultimoBot.sugerencias
    : faqs.slice(0, 4));
  const mostrarFormulario = ultimoBot?.formulario;

  return <section className="chatSoporte" aria-label={t('Asistente virtual de soporte')}>
    <header className="chatCabecera">
      <div className="chatCabeceraInfo">
        <AvatarBot />
        <div>
          <strong>{t('Asistente AlojaRed')}</strong>
          <span className="chatEstado"><i aria-hidden="true" /> {t('En línea')}</span>
        </div>
      </div>
      <button type="button" className="btn texto chatReiniciar" onClick={reiniciar}>
        {t('Nueva conversación')}
      </button>
    </header>

    <div className="chatMensajes" role="log" aria-live="polite">
      {mensajes.map((mensaje) => <div
        key={mensaje.id}
        className={`chatMensaje ${mensaje.autor}`}
      >
        {mensaje.autor === 'bot' ? <AvatarBot /> : <AvatarUsuario usuario={usuario} />}
        <div className="chatBurbuja">
          <p>{mensaje.texto}</p>
          <span className="chatHora">{mensaje.hora}</span>
        </div>
      </div>)}

      {escribiendo && <div className="chatMensaje bot">
        <AvatarBot />
        <div className="chatBurbuja chatEscribiendo" aria-label={t('El asistente está escribiendo')}>
          <i /><i /><i />
        </div>
      </div>}
      <div ref={fin} />
    </div>

    {sugerencias.length > 0 && <div className="chatSugerencias" aria-label={t('Preguntas sugeridas')}>
      {sugerencias.map((faq) => <button
        key={faq.id}
        type="button"
        className="chatChip"
        onClick={() => preguntarFaq(faq)}
        disabled={escribiendo}
      >{faq.pregunta}</button>)}
    </div>}

    {mostrarFormulario && <button
      type="button"
      className="btn secundario chatFormularioBoton"
      onClick={onAbrirFormulario}
    >
      {t('Enviar mensaje al equipo')}
    </button>}

    <form className="chatEntrada" onSubmit={(e) => { e.preventDefault(); enviar(texto); }}>
      <label className="srSolo" htmlFor="chat-soporte-texto">{t('Escribe tu consulta')}</label>
      <input
        id="chat-soporte-texto"
        type="text"
        autoComplete="off"
        maxLength={500}
        placeholder={t('Escribe tu pregunta…')}
        value={texto}
        onChange={(e) => setTexto(e.target.value)}
      />
      <button
        type="submit"
        className="btn chatEnviar"
        disabled={!texto.trim() || escribiendo}
        aria-label={t('Enviar mensaje')}
      >
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="m22 2-7 20-4-9-9-4Z" />
          <path d="M22 2 11 13" />
        </svg>
      </button>
    </form>
    <p className="chatAviso">{t('Respuestas automáticas basadas en preguntas frecuentes. Para casos personales usa el formulario.')}</p>
  </section>;
}
