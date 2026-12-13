import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Tarjeta from '../../componentes/alojamientos/Tarjeta.jsx';
import Mensaje from '../../componentes/comunes/Mensaje.jsx';
import Migas from '../../componentes/comunes/Migas.jsx';
import { useFavoritos } from '../../componentes/comunes/FavoritosContexto.jsx';
import { get } from '../../servicios/api.js';
import { useI18n } from '../../i18n/I18nContexto.jsx';

export default function Favoritos() {
  const [items, setItems] = useState([]);
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(true);
  const { esFavorito } = useFavoritos();
  const { t } = useI18n();

  useEffect(() => {
    let vigente = true;
    setCargando(true);
    get('/alojamientos/favoritos')
      .then((datos) => {
        if (vigente) setItems(Array.isArray(datos) ? datos : []);
      })
      .catch((e) => {
        if (vigente) setError(e.message);
      })
      .finally(() => {
        if (vigente) setCargando(false);
      });
    return () => {
      vigente = false;
    };
  }, []);

  // El contexto es la fuente de verdad: al quitar un corazón desaparece.
  const visibles = items.filter((item) => esFavorito(item.alojamiento_id));

  return <main className="contenedor seccion">
    <Migas items={[{ etiqueta: 'Mis favoritos' }]} />

    <div className="seccionTitulo">
      <div>
        <p className="etiqueta">{t('GUARDADOS')}</p>
        <h2>{t('Mis favoritos')}</h2>
      </div>
      <p className="resultadosConteo" aria-live="polite">
        <strong>{visibles.length}</strong> {t(visibles.length === 1 ? 'espacio' : 'espacios')}
      </p>
    </div>

    <Mensaje error={error} />

    {cargando
      ? <p>{t('Cargando tus favoritos…')}</p>
      : visibles.length
        ? <div className="rejilla">
          {visibles.map((item) => <Tarjeta key={item.alojamiento_id} item={item} />)}
        </div>
        : <div className="vacio">
          <p>{t('Todavía no guardaste ningún alojamiento. Toca el corazón en una publicación para tenerla a mano.')}</p>
          <Link className="btn" to="/">{t('Explorar alojamientos')}</Link>
        </div>}
  </main>;
}
