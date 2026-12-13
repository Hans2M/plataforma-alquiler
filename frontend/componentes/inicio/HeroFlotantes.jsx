import React from 'react';
import IconoPanel from '../comunes/IconosPanel.jsx';
import IconoWhatsApp from '../comunes/IconoWhatsApp.jsx';

export default function HeroFlotantes() {
  return <div className="heroFlotantes" aria-hidden="true">
    <div className="flotanteHero flotanteMensaje">
      <span className="flotanteIcono whatsapp"><IconoWhatsApp tamano={17} /></span>
      <div className="flotanteTexto">
        <strong>Nuevo mensaje</strong>
        <span>Consulta por WhatsApp</span>
      </div>
      <span className="flotantePunto" />
    </div>

    <div className="flotanteHero flotanteAlerta">
      <span className="flotanteIcono alerta"><IconoPanel nombre="alerta" tamano={17} /></span>
      <div className="flotanteTexto">
        <strong>3 alertas nuevas</strong>
        <span>Espacios compatibles</span>
      </div>
    </div>

    <div className="flotanteHero flotanteFavorito">
      <span className="flotanteIcono corazon">
        <svg viewBox="0 0 24 24" width="17" height="17" fill="currentColor" aria-hidden="true">
          <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78L12 21.23l8.84-8.84a5.5 5.5 0 0 0 0-7.78Z" />
        </svg>
      </span>
      <div className="flotanteTexto">
        <strong>Guardado</strong>
        <span>En tus favoritos</span>
      </div>
    </div>

    <div className="flotanteHero flotanteVerificado">
      <span className="flotanteIcono verificado"><IconoPanel nombre="check" tamano={17} /></span>
      <div className="flotanteTexto">
        <strong>Publicación verificada</strong>
        <span>Datos revisados</span>
      </div>
    </div>

  </div>;
}
