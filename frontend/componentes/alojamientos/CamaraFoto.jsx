import React, { useEffect, useRef, useState } from 'react';

export default function CamaraFoto({ onCapturar, onCerrar }) {
  const videoRef = useRef(null);
  const cajaRef = useRef(null);
  const [error, setError] = useState('');
  const [listo, setListo] = useState(false);

  useEffect(() => {
    cajaRef.current?.focus();
    const anterior = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => { document.body.style.overflow = anterior; };
  }, []);

  useEffect(() => {
    let stream;
    let cancelado = false;

    async function iniciar() {
      if (!navigator.mediaDevices?.getUserMedia) {
        setError('Este navegador no permite usar la cámara. Usa «Seleccionar archivos».');
        return;
      }
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: { ideal: 'environment' } },
          audio: false,
        });
        if (cancelado) {
          stream.getTracks().forEach((pista) => pista.stop());
          return;
        }
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play();
        }
      } catch (e) {
        setError('No se pudo abrir la cámara. Revisa los permisos del navegador o usa «Seleccionar archivos».');
      }
    }

    iniciar();
    return () => {
      cancelado = true;
      stream?.getTracks().forEach((pista) => pista.stop());
    };
  }, []);

  useEffect(() => {
    function alPresionar(e) {
      if (e.key === 'Escape') onCerrar();
    }
    document.addEventListener('keydown', alPresionar);
    return () => document.removeEventListener('keydown', alPresionar);
  }, [onCerrar]);

  function capturar() {
    const video = videoRef.current;
    if (!video || !video.videoWidth) return;
    const lienzo = document.createElement('canvas');
    lienzo.width = video.videoWidth;
    lienzo.height = video.videoHeight;
    lienzo.getContext('2d').drawImage(video, 0, 0);
    lienzo.toBlob((blob) => {
      if (!blob) return;
      onCapturar(new File([blob], `foto-camara-${Date.now()}.jpg`, { type: 'image/jpeg' }));
      onCerrar();
    }, 'image/jpeg', 0.9);
  }

  return <div
    className="modalCamara"
    role="dialog"
    aria-modal="true"
    aria-labelledby="titulo-camara"
    onClick={(e) => { if (e.target === e.currentTarget) onCerrar(); }}
  >
    <div className="modalCamaraCaja" ref={cajaRef} tabIndex={-1}>
      <h2 id="titulo-camara">Tomar foto</h2>
      {error
        ? <p className="mensajeError" role="alert">{error}</p>
        : <div className="camaraVista">
          <video
            ref={videoRef}
            playsInline
            muted
            autoPlay
            onCanPlay={() => setListo(true)}
          />
        </div>}
      <div className="camaraAcciones">
        <button type="button" className="btn secundario" onClick={onCerrar}>
          Cancelar
        </button>
        {!error && <button
          type="button"
          className="btn"
          disabled={!listo}
          onClick={capturar}
        >
          Capturar
        </button>}
      </div>
    </div>
  </div>;
}
