import React, { useRef } from 'react';
import ChatSoporte from '../../componentes/soporte/ChatSoporte.jsx';
import FormularioSoporte from '../../componentes/soporte/FormularioSoporte.jsx';
import Migas from '../../componentes/comunes/Migas.jsx';
import { useI18n } from '../../i18n/I18nContexto.jsx';

export default function Soporte({ usuario }) {
  const { t } = useI18n();
  const formulario = useRef(null);

  function abrirFormulario() {
    formulario.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    setTimeout(() => {
      formulario.current?.querySelector('input')?.focus();
    }, 450);
  }

  return <main className="contenedor seccion paginaSoporte">
    <Migas items={[{ etiqueta: 'Soporte' }]} />

    <section className="soporteHero">
      <div className="soporteHeroTexto">
        <p className="etiqueta">{t('CENTRO DE AYUDA')}</p>
        <h1>{t('Estamos para ayudarte')}</h1>
        <p>{t('Resuelve tus dudas al instante con el asistente virtual o envía tu caso al equipo. También puedes escribirnos si necesitas revisar una situación personal.')}</p>
        <div className="soporteIndicadores">
          <span><strong>24 h</strong> {t('respuesta promedio')}</span>
          <span><strong>100%</strong> {t('gratuito')}</span>
          <span><strong>{t('Privado')}</strong> {t('tus datos protegidos')}</span>
        </div>
      </div>
      <div className="soporteHeroArte" aria-hidden="true">
        <span className="soporteBurbuja uno">{t('¿Cómo publico?')}</span>
        <span className="soporteBurbuja dos">{t('¿Cómo contacto?')}</span>
        <span className="soporteHeroIcono">
          <svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
            <path d="M21 15a4 4 0 0 1-4 4H8l-5 3V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4Z" />
            <path d="M8 9h8M8 13h5" />
          </svg>
        </span>
      </div>
    </section>

    <div className="soporteGrid">
      <section className="panel panelSoporteChat" id="chatSoporte">
        <ChatSoporte
          usuario={usuario}
          onAbrirFormulario={abrirFormulario}
        />
      </section>

      <section className="panel panelSoporteForm" id="formularioSoporte" ref={formulario}>
        <FormularioSoporte usuario={usuario} />
      </section>
    </div>
  </main>;
}
