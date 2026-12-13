import React, { useRef, useState } from 'react';
import ChatSoporte from '../../componentes/soporte/ChatSoporte.jsx';
import FormularioSoporte from '../../componentes/soporte/FormularioSoporte.jsx';
import IconoPanel from '../../componentes/comunes/IconosPanel.jsx';
import Migas from '../../componentes/comunes/Migas.jsx';
import { TEMAS_SOPORTE } from '../../servicios/soporte.js';

export default function Soporte({ usuario }) {
  const [preguntaRapida, setPreguntaRapida] = useState(null);
  const formulario = useRef(null);

  function abrirFormulario() {
    formulario.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    setTimeout(() => {
      formulario.current?.querySelector('input')?.focus();
    }, 450);
  }

  function consultarTema(tema) {
    setPreguntaRapida({
      faq: tema.faq,
      token: `${tema.faq.id}-${Date.now()}`,
    });
    document.getElementById('chatSoporte')?.scrollIntoView({
      behavior: 'smooth',
      block: 'start',
    });
  }

  return <main className="contenedor seccion paginaSoporte">
    <Migas items={[{ etiqueta: 'Soporte' }]} />

    <section className="soporteHero">
      <div className="soporteHeroTexto">
        <p className="etiqueta">CENTRO DE AYUDA</p>
        <h1>Estamos para ayudarte</h1>
        <p>
          Resuelve tus dudas al instante con el asistente virtual o envía tu
          caso al equipo. También puedes escribirnos si necesitas revisar una
          situación personal.
        </p>
        <div className="soporteIndicadores">
          <span><strong>24 h</strong> respuesta promedio</span>
          <span><strong>100%</strong> gratuito</span>
          <span><strong>Privado</strong> tus datos protegidos</span>
        </div>
      </div>
      <div className="soporteHeroArte" aria-hidden="true">
        <span className="soporteBurbuja uno">¿Cómo publico?</span>
        <span className="soporteBurbuja dos">¿Cómo contacto?</span>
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
          preguntaExterna={preguntaRapida}
          onAbrirFormulario={abrirFormulario}
        />
      </section>

      <section className="panel panelSoporteForm" id="formularioSoporte" ref={formulario}>
        <FormularioSoporte usuario={usuario} />
      </section>
    </div>

    <section className="soporteTemas" aria-labelledby="titulo-temas-soporte">
      <div className="seccionTitulo">
        <div>
          <p className="etiqueta">TEMAS FRECUENTES</p>
          <h2 id="titulo-temas-soporte">Explora por tema</h2>
          <p className="textoPequeno">
            Toca un tema y el asistente responderá al instante.
          </p>
        </div>
      </div>
      <div className="soporteTemasGrid">
        {TEMAS_SOPORTE.map((tema) => <button
          key={tema.id}
          type="button"
          className="temaSoporte"
          onClick={() => consultarTema(tema)}
        >
          <span className="temaSoporteIcono">
            <IconoPanel nombre={tema.icono} tamano={22} />
          </span>
          <strong>{tema.titulo}</strong>
          <small>{tema.detalle}</small>
          <span className="temaSoporteAccion" aria-hidden="true">Preguntar →</span>
        </button>)}
      </div>
    </section>
  </main>;
}
