const FAQS = [
  {
    id: 'crear-cuenta',
    categoria: 'Cuenta',
    pregunta: '¿Cómo creo una cuenta?',
    palabras: [
      'crear cuenta', 'registrarme', 'registro', 'cuenta nueva',
      'como me registro', 'unirme', 'darme de alta',
    ],
    respuesta:
      'Para crear una cuenta entra en “Registrarse”, elige si buscas alojamiento o si ofreces uno, y completa tus datos. Si usas DNI, el sistema consulta RENIEC y autocompleta tus nombres. Al terminar podrás iniciar sesión con tu correo y contraseña.',
    relacionadas: ['reniec', 'iniciar-sesion'],
  },
  {
    id: 'reniec',
    categoria: 'Cuenta',
    pregunta: '¿Por qué me piden DNI y RENIEC?',
    palabras: [
      'reniec', 'dni', 'verificar identidad', 'documento', 'nombres',
      'apellidos', 'identidad',
    ],
    respuesta:
      'El DNI se usa para validar tu identidad y generar confianza. Al ingresar los 8 dígitos, RENIEC devuelve tus nombres y apellidos oficiales y el formulario los bloquea para evitar errores. Si el servicio no está disponible, puedes completar tus nombres manualmente.',
    relacionadas: ['crear-cuenta', 'seguridad'],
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
      'Revisa que el correo esté escrito completo y que la contraseña tenga al menos 10 caracteres. Si olvidaste tu contraseña, envía un mensaje desde el formulario de soporte indicando tu correo y te ayudaremos a recuperar el acceso.',
    relacionadas: ['crear-cuenta', 'problema-tecnico'],
  },
  {
    id: 'buscar',
    categoria: 'Búsqueda',
    pregunta: '¿Cómo busco un alojamiento?',
    palabras: [
      'buscar', 'busco', 'filtro', 'filtros', 'distrito', 'precio',
      'catalogo', 'habitacion', 'departamento', 'casa', 'ubicacion',
    ],
    respuesta:
      'En “Explorar” puedes filtrar por tipo, precio, ubicación, género aceptado, público objetivo, capacidad y comodidades. Los resultados se ordenan por relevancia o precio, y puedes cargar más publicaciones sin perder los filtros.',
    relacionadas: ['favoritos', 'contactar'],
  },
  {
    id: 'favoritos',
    categoria: 'Búsqueda',
    pregunta: '¿Cómo guardo un alojamiento en favoritos?',
    palabras: [
      'favorito', 'favoritos', 'corazon', 'guardar', 'mis favoritos',
      'guardados',
    ],
    respuesta:
      'Toca el corazón en una tarjeta o en el detalle de la publicación. Quedará guardada en “Mis favoritos”, disponible desde el menú de usuario. Si no tienes sesión, el sistema te pedirá ingresar antes de guardarla.',
    relacionadas: ['buscar', 'alertas'],
  },
  {
    id: 'alertas',
    categoria: 'Búsqueda',
    pregunta: '¿Cómo funcionan las alertas?',
    palabras: [
      'alerta', 'alertas', 'notificacion', 'notificaciones', 'aviso',
      'nuevas publicaciones', 'contador',
    ],
    respuesta:
      'Cuando una publicación nueva coincide con tu perfil de convivencia, recibirás una alerta. Puedes revisarlas en “Alertas”, marcarlas como leídas y ver el contador en el menú de usuario.',
    relacionadas: ['favoritos', 'companeros'],
  },
  {
    id: 'publicar',
    categoria: 'Publicaciones',
    pregunta: '¿Cómo publico mi alojamiento?',
    palabras: [
      'publicar', 'publicacion', 'anuncio', 'arrendador', 'ofrecer',
      'mi alojamiento', 'crear publicacion', 'fotos', 'precio',
    ],
    respuesta:
      'Con una cuenta de arrendador entra en “Mis alojamientos” y elige publicar. Completa título, descripción, precio, dirección, fotos, comodidades y políticas de admisión. Puedes guardar, editar o desactivar la publicación cuando quieras.',
    relacionadas: ['contactar', 'seguridad'],
  },
  {
    id: 'contactar',
    categoria: 'Contacto',
    pregunta: '¿Cómo contacto al arrendador?',
    palabras: [
      'contactar', 'contacto', 'whatsapp', 'telefono', 'escribir',
      'numero', 'hablar con el arrendador', 'mensaje',
    ],
    respuesta:
      'Abre el detalle de la publicación y pulsa “Escribir por WhatsApp”. Se abrirá una conversación con una presentación y los datos de la publicación. El contacto está disponible para usuarios con sesión iniciada.',
    relacionadas: ['buscar', 'seguridad'],
  },
  {
    id: 'companeros',
    categoria: 'Convivencia',
    pregunta: '¿Cómo encuentro compañeros de vivienda?',
    palabras: [
      'companero', 'companeros', 'roomie', 'compartir vivienda',
      'convivencia', 'compatibilidad', 'perfil',
    ],
    respuesta:
      'En “Compartir vivienda” completa tu perfil de convivencia: presupuesto, hábitos, preferencias y zona. El sistema calcula compatibilidad con otras personas y te muestra coincidencias explicadas para que puedas contactarlas.',
    relacionadas: ['alertas', 'seguridad'],
  },
  {
    id: 'seguridad',
    categoria: 'Seguridad',
    pregunta: '¿Mis datos y documentos están protegidos?',
    palabras: [
      'seguridad', 'privacidad', 'datos', 'documento', 'protegido',
      'quien ve', 'informacion personal', 'confidencial',
    ],
    respuesta:
      'Tus datos personales no se publican. El documento se usa solo para validar identidad y no se muestra a otros usuarios. Los contactos se comparten únicamente cuando decides escribir por WhatsApp. Nunca compartas contraseñas ni códigos de verificación.',
    relacionadas: ['reniec', 'reportar'],
  },
  {
    id: 'reportar',
    categoria: 'Seguridad',
    pregunta: '¿Cómo reporto una publicación o usuario?',
    palabras: [
      'reportar', 'denunciar', 'estafa', 'fraude', 'ofensivo',
      'publicacion falsa', 'usuario sospechoso', 'problema',
    ],
    respuesta:
      'Si detectas una publicación falsa, un trato sospechoso o contenido inapropiado, envía un mensaje desde el formulario de soporte con el enlace o número de publicación. El equipo administrativo revisará el caso y tomará medidas.',
    relacionadas: ['seguridad', 'problema-tecnico'],
  },
  {
    id: 'cuenta-suspendida',
    categoria: 'Cuenta',
    pregunta: 'Mi cuenta está suspendida o pendiente',
    palabras: [
      'suspendida', 'suspendido', 'bloqueada', 'bloqueado', 'pendiente',
      'estado de cuenta', 'no me deja', 'restringida',
    ],
    respuesta:
      'Una cuenta pendiente aún no completó su verificación; una suspendida requiere revisión administrativa. Escríbenos desde el formulario indicando tu correo y el motivo que aparece en tu perfil para revisar el caso.',
    relacionadas: ['iniciar-sesion', 'seguridad'],
  },
  {
    id: 'problema-tecnico',
    categoria: 'Soporte técnico',
    pregunta: 'La página no carga o tengo un error',
    palabras: [
      'error', 'no carga', 'pantalla', 'falla', 'bug', 'lento',
      'no funciona', 'problema tecnico', 'se queda cargando',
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
      'propuesta', 'feedback',
    ],
    respuesta:
      'Nos encanta escuchar ideas. Usa el formulario de soporte con la categoría “Sugerencia” y cuéntanos qué mejorarías y por qué. El equipo revisa todas las propuestas.',
    relacionadas: ['problema-tecnico'],
  },
  {
    id: 'hablar-persona',
    categoria: 'Soporte',
    pregunta: 'Quiero hablar con una persona',
    palabras: [
      'persona', 'humano', 'asesor', 'agente', 'soporte humano',
      'atencion personal', 'ayuda real',
    ],
    respuesta:
      'Puedo ayudarte con las preguntas frecuentes. Si necesitas atención personalizada, completa el formulario de soporte y el equipo te responderá por correo. Indica tu consulta con el mayor detalle posible.',
    relacionadas: ['problema-tecnico', 'reportar'],
  },
];

const POR_ID = Object.fromEntries(FAQS.map((faq) => [faq.id, faq]));

export const PREGUNTAS_RAPIDAS = [
  'crear-cuenta',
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
        '¡Hola! Soy el asistente de AlojaRed. Puedo ayudarte con cuentas, búsqueda, publicaciones, favoritos, alertas, seguridad y más. ¿Qué necesitas?',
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
        'Claro. Puedo dejarte en contacto con el equipo: completa el formulario de soporte y te responderemos por correo. Si es urgente, describe el problema con el mayor detalle posible.',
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
      'No encontré una respuesta exacta para eso. Puedo ayudarte con cuentas, búsqueda, favoritos, publicaciones, alertas, convivencia o seguridad. Si prefieres, envía tu consulta al equipo desde el formulario.',
    sugerencias: PREGUNTAS_RAPIDAS,
    formulario: true,
  };
}

export const TEMAS_SOPORTE = [
  {
    id: 'cuenta',
    titulo: 'Cuenta y registro',
    detalle: 'Crea tu cuenta y valida tu DNI.',
    icono: 'usuario',
    faq: POR_ID['crear-cuenta'],
  },
  {
    id: 'busqueda',
    titulo: 'Búsqueda y favoritos',
    detalle: 'Filtra alojamientos y guarda tus favoritos.',
    icono: 'buscar',
    faq: POR_ID['buscar'],
  },
  {
    id: 'publicaciones',
    titulo: 'Publicar alojamiento',
    detalle: 'Crea y administra tus publicaciones.',
    icono: 'casa',
    faq: POR_ID['publicar'],
  },
  {
    id: 'contacto',
    titulo: 'Contacto y WhatsApp',
    detalle: 'Habla con el arrendador de forma segura.',
    icono: 'personas',
    faq: POR_ID['contactar'],
  },
  {
    id: 'convivencia',
    titulo: 'Compartir vivienda',
    detalle: 'Encuentra personas compatibles.',
    icono: 'catalogo',
    faq: POR_ID['companeros'],
  },
  {
    id: 'seguridad',
    titulo: 'Seguridad y datos',
    detalle: 'Cómo protegemos tu información.',
    icono: 'escudo',
    faq: POR_ID['seguridad'],
  },
];
