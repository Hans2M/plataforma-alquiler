import React from 'react';
import { Link } from 'react-router-dom';
import { useI18n } from '../../i18n/I18nContexto.jsx';

export default function Migas({ items = [] }) {
  const { t } = useI18n();
  return <nav className="migas" aria-label={t('Ruta de navegación')}>
    <Link to="/">{t('Explorar')}</Link>
    {items.map((item) => <span className="miga" key={`${item.etiqueta}-${item.ruta || 'actual'}`}>
      <span className="migaSeparador" aria-hidden="true">›</span>
      {item.ruta
        ? <Link to={item.ruta}>{t(item.etiqueta)}</Link>
        : <span aria-current="page">{t(item.etiqueta)}</span>}
    </span>)}
  </nav>;
}
