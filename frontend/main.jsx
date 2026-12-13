import React from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import App from './App.jsx';
import { ProveedorI18n } from './i18n/I18nContexto.jsx';
import './recursos/estilos.css';

createRoot(document.getElementById('root')).render(
  <React.StrictMode><BrowserRouter><ProveedorI18n><App /></ProveedorI18n></BrowserRouter></React.StrictMode>
);
