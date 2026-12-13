const FAQS = [
  {
    id: 'que-es-alojared',
    categoria: 'General',
    pregunta: '¿Qué puedo hacer en AlojaRed?',
    palabras: [
      'que es alojared', 'para que sirve', 'que puedo hacer', 'plataforma',
      'funciones', 'como funciona', 'sirve',
    ],
    respuesta:
      'AlojaRed te permite buscar habitaciones, departamentos y casas; guardar favoritos; recibir alertas; contactar arrendadores por WhatsApp; y, si ofreces un espacio, publicar y administrar tus alojamientos. También puedes crear un perfil para compartir vivienda con personas compatibles.',
    relacionadas: ['buscar', 'publicar', 'companeros'],
  },
  {
    id: 'roles',
    categoria: 'General',
    pregunta: '¿Qué diferencia hay entre buscador y arrendador?',
    palabras: [
      'buscador', 'arrendador', 'rol', 'roles', 'diferencia',
      'tipo de cuenta', 'administrador',
    ],
    respuesta:
      'El buscador explora el catálogo, guarda favoritos, recibe alertas, contacta arrendadores y puede buscar compañeros de vivienda. El arrendador publica y administra alojamientos, revisa vistas y contactos, y recibe consultas por WhatsApp. El administrador supervisa cuentas, publicaciones, reportes y catálogos.',
    relacionadas: ['crear-cuenta', 'publicar'],
  },
  {
    id: 'crear-cuenta',
    categoria: 'Cuenta',
    pregunta: '¿Cómo creo una cuenta?',
    palabras: [
      'crear cuenta', 'creo una cuenta', 'registrarme', 'registro',
      'cuenta nueva', 'como me registro', 'unirme', 'abrir cuenta',
    ],
    respuesta:
      'Entra en “Registrarse”, elige si buscas alojamiento o si ofreces uno, completa tus datos y define una contraseña de al menos 10 caracteres. Al terminar podrás iniciar sesión con tu correo.',
    relacionadas: ['iniciar-sesion', 'roles'],
  },
  {
    id: 'iniciar-sesion',
    categoria: 'Cuenta',
    pregunta: 'No puedo iniciar sesión o recuperar mi contraseña',
    palabras: [
      'iniciar sesion', 'ingresar', 'login', 'contrasena', 'clave',
      'no puedo entrar', 'recuperar', 'olvide', 'acceso',
    ],
    respuesta:
      'Revisa que el correo esté completo y que la contraseña tenga al menos 10 caracteres. Si olvidaste tu contraseña o tu cuenta no te permite ingresar, envía un mensaje desde el formulario de soporte indicando tu correo.',
    relacionadas: ['crear-cuenta', 'problema-tecnico'],
  },
  {
    id: 'buscar',
    categoria: 'Búsqueda',
    pregunta: '¿Cómo busco un alojamiento?',
    palabras: [
      'buscar', 'busco', 'busqueda', 'filtro', 'filtros', 'distrito',
      'precio', 'catalogo', 'habitacion', 'departamento', 'casa',
      'ubicacion', 'resultados',
    ],
    respuesta:
      'En “Explorar” usa los filtros por tipo, precio, ubicación, género aceptado, público objetivo, capacidad y comodidades. Puedes ordenar por más recientes o precio, y cargar más resultados sin perder los filtros aplicados.',
    relacionadas: ['favoritos', 'recomendaciones'],
  },
  {
    id: 'favoritos',
    categoria: 'Búsqueda',
    pregunta: '¿Cómo guardo un alojamiento en favoritos?',
    palabras: [
      'favorito', 'favoritos', 'corazon', 'guardar', 'mis favoritos',
      'guardados', 'guardar alojamiento',
    ],
    respuesta:
      'Toca el corazón en una tarjeta o en el detalle de la publicación. Se guardará en “Mis favoritos”, disponible en el menú de usuario. Si no tienes sesión, el sistema te pedirá ingresar antes de guardarla.',
    relacionadas: ['buscar', 'alertas'],
  },
  {
    id: 'alertas',
    categoria: 'Búsqueda',
    pregunta: '¿Cómo funcionan las alertas?',
    palabras: [
      'alerta', 'alertas', 'notificacion', 'notificaciones', 'aviso',
      'nuevas publicaciones', 'contador', 'campana',
    ],
    respuesta:
      'Cuando aparece una publicación compatible con tu perfil, recibes una alerta. Puedes revisarlas en “Alertas”, marcar cada una o todas como leídas y ver el contador en el menú de usuario.',
    relacionadas: ['favoritos', 'recomendaciones'],
  },
  {
    id: 'recomendaciones',
    categoria: 'Búsqueda',
    pregunta: '¿Qué es la sección “Para ti”?',
    palabras: [
      'para ti', 'recomendado', 'recomendaciones', 'afinidad',
      'compatibilidad', 'sugerencias de alojamiento', 'puntaje',
    ],
    respuesta:
      '“Para ti” ordena publicaciones según tu perfil: presupuesto, distrito, género, edad, público objetivo, mascotas y frescura de la publicación. Verás un puntaje de afinidad y los motivos de la recomendación. El catálogo completo sigue disponible.',
    relacionadas: ['buscar', 'alertas'],
  },
  {
    id: 'publicar',
    categoria: 'Publicaciones',
    pregunta: '¿Cómo publico mi alojamiento?',
    palabras: [
      'publicar', 'publico mi', 'publicacion', 'anuncio', 'arrendador',
      'ofrecer', 'mi alojamiento', 'crear publicacion', 'subir fotos',
      'publicar alojamiento',
    ],
    respuesta:
      'Con una cuenta de arrendador entra en “Mis alojamientos” y elige publicar. Completa título, descripción, precio, dirección, fotos, comodidades y políticas de admisión. Al guardar, la publicación aparecerá en el catálogo cuando esté activa.',
    relacionadas: ['gestionar-publicacion', 'panel-demanda'],
  },
  {
    id: 'gestionar-publicacion',
    categoria: 'Publicaciones',
    pregunta: '¿Cómo edito o desactivo una publicación?',
    palabras: [
      'editar publicacion', 'desactivar', 'eliminar publicacion',
      'pausar', 'cambiar precio', 'mis alojamientos', 'estado de publicacion',
      'alquilado',
    ],
    respuesta:
      'En “Mis alojamientos” abre la publicación y elige editar. Puedes cambiar datos, fotos, precio y políticas, o cambiar su estado a inactivo o alquilado. La desactivación es lógica: conserva el historial y deja de mostrarse en el catálogo.',
    relacionadas: ['publicar', 'panel-demanda'],
  },
  {
    id: 'panel-demanda',
    categoria: 'Publicaciones',
    pregunta: '¿Qué significan las vistas y contactos de mi publicación?',
    palabras: [
      'vistas', 'contactos', 'demanda', 'panel de demanda', 'metricas',
      'estadisticas', 'precio promedio', 'rendimiento',
    ],
    respuesta:
      'El panel de demanda muestra cuántas veces se vio tu publicación, cuántos contactos recibió y cuántos buscadores son compatibles. También compara tu precio con publicaciones similares de la zona. Son conteos agregados, sin datos personales de los visitantes.',
    relacionadas: ['gestionar-publicacion', 'publicar'],
  },
  {
    id: 'contactar',
    categoria: 'Contacto',
    pregunta: '¿Cómo contacto al arrendador?',
    palabras: [
      'contactar', 'contacto', 'whatsapp', 'telefono', 'escribir',
      'numero', 'hablar con el arrendador', 'mensaje', 'consultar',
    ],
    respuesta:
      'Abre el detalle de la publicación y pulsa “Escribir por WhatsApp”. Se abrirá una conversación con una presentación y los datos de la publicación. Para contactar necesitas iniciar sesión.',
    relacionadas: ['buscar', 'seguridad'],
  },
  {
    id: 'precios',
    categoria: 'Contacto',
    pregunta: '¿AlojaRed cobra comisión o procesa pagos?',
    palabras: [
      'comision', 'pago', 'pagos', 'cobro', 'costo', 'gratis',
      'tarjeta', 'transferencia', 'precio del alquiler',
    ],
    respuesta:
      'AlojaRed no procesa pagos ni cobra comisiones dentro de la plataforma. El precio del alquiler lo define el arrendador y el acuerdo se coordina directamente con él. Desconfía de quien pida dinero por adelantado sin verificar el espacio.',
    relacionadas: ['contactar', 'seguridad'],
  },
  {
    id: 'companeros',
    categoria: 'Convivencia',
    pregunta: '¿Cómo encuentro compañeros de vivienda?',
    palabras: [
      'companero', 'companeros', 'roomie', 'compartir vivienda',
      'convivencia', 'compatibilidad', 'perfil de convivencia',
      'buscar companero',
    ],
    respuesta:
      'En “Compartir vivienda” completa tu perfil: presupuesto, hábitos, preferencias, horario y zona. La plataforma calcula compatibilidad con otras personas y muestra coincidencias con motivos para que puedas contactarlas.',
    relacionadas: ['crear-cuenta', 'seguridad'],
  },
  {
    id: 'seguridad',
    categoria: 'Seguridad',
    pregunta: '¿Cómo protege AlojaRed mis datos?',
    palabras: [
      'seguridad', 'privacidad', 'datos', 'protegido', 'quien ve',
      'informacion personal', 'confidencial', 'contraseña', 'estafa',
    ],
    respuesta:
      'Tus datos personales no se publican. El contacto se comparte solo cuando decides escribir por WhatsApp. No compartas contraseñas ni códigos de verificación, y revisa siempre la publicación antes de acordar una visita o pago.',
    relacionadas: ['precios', 'reportar'],
  },
  {
    id: 'reportar',
    categoria: 'Seguridad',
    pregunta: '¿Cómo reporto una publicación o usuario?',
    palabras: [
      'reportar', 'denunciar', 'estafa', 'fraude', 'ofensivo',
      'publicacion falsa', 'usuario sospechoso', 'problema',
      'contenido inapropiado',
    ],
    respuesta:
      'Si detectas una publicación falsa, un trato sospechoso o contenido inapropiado, envía un mensaje desde el formulario de soporte con el enlace o número de publicación. El equipo administrativo revisará el caso.',
    relacionadas: ['seguridad', 'problema-tecnico'],
  },
  {
    id: 'cuenta-estado',
    categoria: 'Cuenta',
    pregunta: 'Mi cuenta está suspendida o pendiente',
    palabras: [
      'suspendida', 'suspendido', 'bloqueada', 'bloqueado', 'pendiente',
      'estado de cuenta', 'no me deja', 'restringida', 'cuenta inactiva',
    ],
    respuesta:
      'Una cuenta pendiente aún no completó su revisión; una suspendida requiere atención administrativa. Escríbenos desde el formulario indicando tu correo y el mensaje que aparece en tu perfil para revisar el caso.',
    relacionadas: ['iniciar-sesion', 'seguridad'],
  },
  {
    id: 'eliminar-cuenta',
    categoria: 'Cuenta',
    pregunta: '¿Cómo elimino mi cuenta?',
    palabras: [
      'eliminar cuenta', 'borrar cuenta', 'cerrar cuenta', 'darme de baja',
      'eliminar mis datos', 'borrar mis datos',
    ],
    respuesta:
      'Para eliminar tu cuenta envía una solicitud desde el formulario de soporte con tu correo. El equipo verificará tu identidad y te indicará el procedimiento. Algunos registros pueden conservarse por seguridad y trazabilidad.',
    relacionadas: ['seguridad', 'iniciar-sesion'],
  },
  {
    id: 'problema-tecnico',
    categoria: 'Soporte técnico',
    pregunta: 'La página no carga o tengo un error',
    palabras: [
      'error', 'no carga', 'pantalla', 'falla', 'bug', 'lento',
      'no funciona', 'problema tecnico', 'se queda cargando', 'no responde',
    ],
    respuesta:
      'Prueba recargar la página, revisar tu conexión y usar la última versión del navegador. Si el problema continúa, envíanos un mensaje con lo que estabas haciendo, el mensaje de error y una captura de pantalla si es posible.',
    relacionadas: ['iniciar-sesion', 'reportar'],
  },
  {
    id: 'sugerencia',
    categoria: 'Soporte técnico',
    pregunta: '¿Cómo envío una sugerencia?',
    palabras: [
      'sugerencia', 'sugerir', 'mejorar', 'idea', 'recomendacion',
      'propuesta', 'feedback', 'nueva funcion',
    ],
    respuesta:
      'Usa el formulario de soporte con la categoría “Sugerencia” y cuéntanos qué mejorarías y por qué. El equipo revisa todas las propuestas.',
    relacionadas: ['problema-tecnico'],
  },
  {
    id: 'hablar-persona',
    categoria: 'Soporte',
    pregunta: 'Quiero hablar con una persona',
    palabras: [
      'persona', 'humano', 'asesor', 'agente', 'soporte humano',
      'atencion personal', 'ayuda real', 'contactar soporte',
    ],
    respuesta:
      'Puedo ayudarte con las preguntas frecuentes del sistema. Si necesitas atención personalizada, completa el formulario de soporte y el equipo te responderá por correo. Indica tu consulta con el mayor detalle posible.',
    relacionadas: ['problema-tecnico', 'reportar'],
  },
];

const POR_ID = Object.fromEntries(FAQS.map((faq) => [faq.id, faq]));

export const PREGUNTAS_RAPIDAS = [
  'que-es-alojared',
  'buscar',
  'publicar',
  'contactar',
].map((id) => POR_ID[id]);

export const CATEGORIAS_SOPORTE = [
  ['cuenta', 'Cuenta y acceso'],
  ['busqueda', 'Búsqueda y favoritos'],
  ['publicaciones', 'Publicaciones'],
  ['seguridad', 'Seguridad y privacidad'],
  ['tecnico', 'Problema técnico'],
  ['sugerencia', 'Sugerencia'],
  ['otro', 'Otro'],
];

function normalizar(texto) {
  return String(texto || '')
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9\s]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function relacionadas(faq) {
  return (faq.relacionadas || [])
    .map((id) => POR_ID[id])
    .filter(Boolean);
}

export function relacionadasDe(faq) {
  return relacionadas(faq);
}

export function responder(texto) {
  const consulta = normalizar(texto);
  if (!consulta) {
    return {
      tipo: 'vacio',
      texto: 'Escribe tu consulta y buscaré una respuesta.',
      sugerencias: PREGUNTAS_RAPIDAS,
    };
  }

  if (/^(hola|buenas|buenos dias|buenas tardes|buenas noches|hey)\b/.test(consulta)) {
    return {
      tipo: 'saludo',
      texto:
        '¡Hola! Soy el asistente de AlojaRed. Puedo ayudarte con búsqueda, favoritos, publicaciones, contacto, convivencia, seguridad y uso general del sistema. ¿Qué necesitas?',
      sugerencias: PREGUNTAS_RAPIDAS,
    };
  }
  if (/\b(gracias|muchas gracias|te agradezco)\b/.test(consulta)) {
    return {
      tipo: 'gracias',
      texto: '¡Con gusto! Si necesitas algo más, aquí estoy.',
      sugerencias: PREGUNTAS_RAPIDAS.slice(0, 3),
    };
  }
  if (/\b(adios|chau|hasta luego|nos vemos)\b/.test(consulta)) {
    return {
      tipo: 'despedida',
      texto: 'Gracias por escribirnos. ¡Que tengas un buen día!',
      sugerencias: [],
    };
  }
  if (/\b(persona|humano|asesor|agente|soporte humano)\b/.test(consulta)) {
    return {
      tipo: 'handoff',
      texto:
        'Claro. Completa el formulario de soporte y el equipo te responderá por correo. Si es urgente, describe el problema con el mayor detalle posible.',
      sugerencias: [POR_ID['problema-tecnico'], POR_ID['reportar']],
      formulario: true,
    };
  }

  let mejor = null;
  for (const faq of FAQS) {
    let puntos = 0;
    for (const palabra of faq.palabras) {
      const clave = normalizar(palabra);
      if (!clave) continue;
      if (consulta.includes(clave)) {
        puntos += clave.split(' ').length * 2;
      }
    }
    if (puntos > 0 && (!mejor || puntos > mejor.puntos)) {
      mejor = { faq, puntos };
    }
  }

  if (mejor && mejor.puntos >= 2) {
    return {
      tipo: 'faq',
      texto: mejor.faq.respuesta,
      faq: mejor.faq,
      sugerencias: relacionadas(mejor.faq),
    };
  }

  return {
    tipo: 'fallback',
    texto:
      'No encontré una respuesta exacta. Puedo ayudarte con cuentas, búsqueda, favoritos, publicaciones, contacto, convivencia, seguridad o problemas técnicos. Si prefieres, envía tu consulta al equipo desde el formulario.',
    sugerencias: PREGUNTAS_RAPIDAS,
    formulario: true,
  };
}
