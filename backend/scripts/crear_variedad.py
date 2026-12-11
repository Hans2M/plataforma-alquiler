"""Carga variedad de publicaciones y perfiles de convivencia.

Acciones:
- Elimina la publicación antigua "Se arquila cuarto a estudiantes".
- Crea publicaciones activas de distintas categorías, distritos, precios,
  políticas y comodidades reales.
- Crea buscadores con perfiles variados para el módulo "Compartir vivienda".

Es idempotente: los usuarios se identifican por correo, las publicaciones
por arrendador y título, y las comodidades se reasignan sin duplicar.

Ejecutar dentro del backend:
    docker compose exec backend python -m scripts.crear_variedad
"""

from __future__ import annotations

import shutil
from decimal import Decimal

from sqlalchemy import delete, select

from configuracion.base_datos import SessionLocal
from configuracion.configuracion import settings
from modelos.alojamiento import Alojamiento, Comodidad
from repositorios.usuarios import RepositorioUsuariosSQLAlchemy
from scripts.crear_demo import (
    CLAVE_DEMO,
    _crear_perfil,
    _crear_publicacion,
    _crear_usuario,
)

PUBLICACION_ANTIGUA = "Se arquila cuarto a estudiantes"

ARRENDADORES = [
    {
        "correo": "arrendador.norte@example.com",
        "nombre_completo": "Rosa Huamán Paredes",
        "telefono": "987111222",
        "numero_documento": "73000001",
        "ruc": "20712345672",
        "colores": ((219, 112, 147), (90, 50, 120)),
    },
    {
        "correo": "arrendador.centro@example.com",
        "nombre_completo": "Jorge Salazar Ríos",
        "telefono": "987333444",
        "numero_documento": "73000002",
        "ruc": "20712345673",
        "colores": ((70, 130, 180), (20, 80, 120)),
    },
    {
        "correo": "arrendador.sur@example.com",
        "nombre_completo": "Elena Paredes Vega",
        "telefono": "987555666",
        "numero_documento": "73000003",
        "ruc": "20712345674",
        "colores": ((120, 180, 140), (30, 100, 90)),
    },
]

PUBLICACIONES = [
    {
        "arrendador": "arrendador.norte@example.com",
        "titulo": "Habitación amoblada cerca de la UNAS",
        "descripcion": (
            "Habitación individual con cama de una plaza, escritorio, closet y "
            "baño privado. A diez minutos del campus universitario."
        ),
        "precio": Decimal("380.00"),
        "direccion": "Jr. Los Laureles 145, Rupa-Rupa",
        "distrito": "RUPA-RUPA",
        "distrito_codigo": "100601",
        "tipo": "habitacion",
        "colores": ((250, 214, 180), (110, 170, 210)),
        "genero_aceptado": "femenino",
        "publico_objetivo": "estudiantes",
        "edad_min": 18,
        "edad_max": 28,
        "capacidad_max": 1,
        "acepta_parejas": False,
        "acepta_mascotas": False,
        "normas": "No fumar dentro de la habitación; respetar el descanso después de las 22:00.",
        "comodidades": ["Wi-Fi", "Agua caliente", "Amoblado", "Baño privado"],
    },
    {
        "arrendador": "arrendador.norte@example.com",
        "titulo": "Departamento familiar en Castillo Grande",
        "descripcion": (
            "Departamento de dos dormitorios con sala, cocina equipada y "
            "lavandería. Patio compartido y estacionamiento para un auto."
        ),
        "precio": Decimal("850.00"),
        "direccion": "Av. Castillo Grande 320",
        "distrito": "CASTILLO GRANDE",
        "distrito_codigo": "100608",
        "tipo": "departamento",
        "colores": ((200, 225, 205), (80, 140, 170)),
        "genero_aceptado": "indiferente",
        "publico_objetivo": "familias",
        "capacidad_max": 4,
        "acepta_parejas": True,
        "acepta_mascotas": True,
        "normas": "Ambiente familiar; se permite una mascota pequeña con aviso previo.",
        "comodidades": ["Wi-Fi", "Cocina", "Lavandería", "Estacionamiento"],
    },
    {
        "arrendador": "arrendador.centro@example.com",
        "titulo": "Casa con patio en Huánuco",
        "descripcion": (
            "Casa amplia de tres dormitorios, patio interior, cocina y "
            "lavandería. Ideal para familias que buscan espacio y tranquilidad."
        ),
        "precio": Decimal("1200.00"),
        "direccion": "Jr. Constitución 560, Huánuco",
        "distrito": "HUANUCO",
        "distrito_codigo": "100101",
        "tipo": "casa",
        "colores": ((230, 210, 180), (100, 130, 150)),
        "genero_aceptado": "indiferente",
        "publico_objetivo": "familias",
        "capacidad_max": 5,
        "acepta_parejas": True,
        "acepta_mascotas": True,
        "normas": "Mantener limpias las áreas comunes y avisar sobre visitas prolongadas.",
        "comodidades": ["Wi-Fi", "Cocina", "Lavandería", "Estacionamiento", "Seguridad"],
    },
    {
        "arrendador": "arrendador.norte@example.com",
        "titulo": "Cuarto económico para estudiantes",
        "descripcion": (
            "Cuarto amoblado con cama, mesa de estudio y closet. Servicios "
            "básicos incluidos y acceso a cocina compartida."
        ),
        "precio": Decimal("300.00"),
        "direccion": "Calle Ucayali 210, Rupa-Rupa",
        "distrito": "RUPA-RUPA",
        "distrito_codigo": "100601",
        "tipo": "habitacion",
        "colores": ((240, 220, 190), (120, 160, 190)),
        "genero_aceptado": "indiferente",
        "publico_objetivo": "estudiantes",
        "edad_min": 18,
        "edad_max": 25,
        "capacidad_max": 1,
        "acepta_parejas": False,
        "acepta_mascotas": False,
        "normas": "Cuarto individual; no se permiten reuniones numerosas.",
        "comodidades": ["Wi-Fi", "Amoblado", "Cocina"],
    },
    {
        "arrendador": "arrendador.centro@example.com",
        "titulo": "Departamento moderno en Amarilis",
        "descripcion": (
            "Departamento de estreno con dos dormitorios, balcón, cocina "
            "equipada y estacionamiento. Cerca de centros comerciales."
        ),
        "precio": Decimal("950.00"),
        "direccion": "Av. Universitaria 890, Amarilis",
        "distrito": "AMARILIS",
        "distrito_codigo": "100102",
        "tipo": "departamento",
        "colores": ((205, 220, 235), (80, 110, 160)),
        "genero_aceptado": "indiferente",
        "publico_objetivo": "trabajadores",
        "edad_min": 21,
        "edad_max": 40,
        "capacidad_max": 3,
        "acepta_parejas": True,
        "acepta_mascotas": False,
        "normas": "Ideal para profesionales; horario de silencio desde las 23:00.",
        "comodidades": ["Wi-Fi", "Cocina", "Baño privado", "Estacionamiento"],
    },
    {
        "arrendador": "arrendador.sur@example.com",
        "titulo": "Habitación en casa compartida",
        "descripcion": (
            "Habitación amplia en casa compartida con dos personas. Incluye "
            "agua caliente, lavandería y espacios comunes amoblados."
        ),
        "precio": Decimal("420.00"),
        "direccion": "Jr. Aucayacu 175, Rupa-Rupa",
        "distrito": "RUPA-RUPA",
        "distrito_codigo": "100601",
        "tipo": "habitacion",
        "colores": ((235, 210, 225), (100, 150, 160)),
        "genero_aceptado": "mixto",
        "publico_objetivo": "todos",
        "capacidad_max": 2,
        "acepta_parejas": False,
        "acepta_mascotas": True,
        "normas": "Casa compartida; se aceptan mascotas pequeñas y se comparte la limpieza.",
        "comodidades": ["Wi-Fi", "Agua caliente", "Amoblado", "Lavandería"],
    },
    {
        "arrendador": "arrendador.sur@example.com",
        "titulo": "Departamento amoblado en Pillco Marca",
        "descripcion": (
            "Departamento con un dormitorio, sala-comedor, cocina y baño "
            "completo. Incluye seguridad y estacionamiento."
        ),
        "precio": Decimal("780.00"),
        "direccion": "Av. los Próceres 455, Pillco Marca",
        "distrito": "PILLCO MARCA",
        "distrito_codigo": "100111",
        "tipo": "departamento",
        "colores": ((220, 215, 235), (95, 100, 165)),
        "genero_aceptado": "indiferente",
        "publico_objetivo": "trabajadores",
        "capacidad_max": 2,
        "acepta_parejas": True,
        "acepta_mascotas": True,
        "normas": "No fumar dentro del departamento; se aceptan mascotas pequeñas.",
        "comodidades": ["Wi-Fi", "Cocina", "Amoblado", "Seguridad"],
    },
    {
        "arrendador": "arrendador.centro@example.com",
        "titulo": "Casa de campo en Mariano Damaso Beraún",
        "descripcion": (
            "Casa con amplio jardín, tres dormitorios y cocina rural. Ideal "
            "para familias que buscan naturaleza y espacio."
        ),
        "precio": Decimal("1500.00"),
        "direccion": "Carretera a Pucallpa km 12",
        "distrito": "MARIANO DAMASO BERAUN",
        "distrito_codigo": "100606",
        "tipo": "casa",
        "colores": ((195, 220, 175), (80, 130, 80)),
        "genero_aceptado": "indiferente",
        "publico_objetivo": "familias",
        "capacidad_max": 6,
        "acepta_parejas": True,
        "acepta_mascotas": True,
        "normas": "Casa de campo; se recomienda tener movilidad propia.",
        "comodidades": ["Cocina", "Lavandería", "Estacionamiento", "Seguridad"],
    },
    {
        "arrendador": "arrendador.norte@example.com",
        "titulo": "Departamento para parejas en Luyando",
        "descripcion": (
            "Departamento independiente con dormitorio, cocina pequeña y "
            "baño privado. Ambiente tranquilo y entrada independiente."
        ),
        "precio": Decimal("700.00"),
        "direccion": "Jr. San Martín 230, Luyando",
        "distrito": "LUYANDO",
        "distrito_codigo": "100605",
        "tipo": "departamento",
        "colores": ((245, 205, 210), (150, 90, 120)),
        "genero_aceptado": "mixto",
        "publico_objetivo": "todos",
        "edad_min": 18,
        "edad_max": 45,
        "capacidad_max": 2,
        "acepta_parejas": True,
        "acepta_mascotas": False,
        "normas": "Departamento para parejas; ambiente tranquilo y sin fiestas.",
        "comodidades": ["Wi-Fi", "Cocina", "Baño privado"],
    },
    {
        "arrendador": "arrendador.sur@example.com",
        "titulo": "Habitación con baño privado en Pucayacu",
        "descripcion": (
            "Habitación para una persona con baño privado, cama de dos plazas "
            "y agua caliente. Cerca de la carretera principal."
        ),
        "precio": Decimal("350.00"),
        "direccion": "Av. Principal 88, Pucayacu",
        "distrito": "PUCAYACU",
        "distrito_codigo": "100607",
        "tipo": "habitacion",
        "colores": ((230, 225, 210), (110, 130, 120)),
        "genero_aceptado": "masculino",
        "publico_objetivo": "trabajadores",
        "edad_min": 18,
        "edad_max": 35,
        "capacidad_max": 1,
        "acepta_parejas": False,
        "acepta_mascotas": False,
        "normas": "Habitación con baño privado; no fumar dentro.",
        "comodidades": ["Agua caliente", "Amoblado", "Baño privado"],
    },
    {
        "arrendador": "arrendador.centro@example.com",
        "titulo": "Compartido universitario en Huánuco",
        "descripcion": (
            "Espacio en departamento compartido con otros estudiantes. "
            "Incluye cocina, lavandería y área de estudio común."
        ),
        "precio": Decimal("400.00"),
        "direccion": "Jr. Hermilio Valdizán 640, Huánuco",
        "distrito": "HUANUCO",
        "distrito_codigo": "100101",
        "tipo": "compartido",
        "colores": ((215, 230, 245), (90, 120, 180)),
        "genero_aceptado": "mixto",
        "publico_objetivo": "estudiantes",
        "edad_min": 18,
        "edad_max": 30,
        "capacidad_max": 4,
        "acepta_parejas": False,
        "acepta_mascotas": False,
        "normas": "Espacio universitario; limpieza compartida y respeto por el estudio.",
        "comodidades": ["Wi-Fi", "Cocina", "Lavandería", "Amoblado"],
    },
    {
        "arrendador": "arrendador.norte@example.com",
        "titulo": "Mini departamento céntrico en Tingo María",
        "descripcion": (
            "Mini departamento amoblado con cocina, baño privado y terraza. "
            "A pocas cuadras de la plaza principal y del mercado."
        ),
        "precio": Decimal("650.00"),
        "direccion": "Prolongación Raymondi 410, Rupa-Rupa",
        "distrito": "RUPA-RUPA",
        "distrito_codigo": "100601",
        "tipo": "departamento",
        "colores": ((235, 205, 220), (110, 160, 170)),
        "genero_aceptado": "indiferente",
        "publico_objetivo": "todos",
        "capacidad_max": 2,
        "acepta_parejas": True,
        "acepta_mascotas": True,
        "normas": "Mini departamento céntrico; se aceptan mascotas pequeñas.",
        "comodidades": [
            "Wi-Fi", "Cocina", "Amoblado", "Baño privado", "Seguridad"
        ],
    },
]

FOTOS = {
    "Habitación amoblada cerca de la UNAS": [
        "https://images.unsplash.com/photo-1522771739844-6a9f6d5f14af?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1560185007-cde436f6a4d0?auto=format&fit=crop&w=1200&q=80",
    ],
    "Departamento familiar en Castillo Grande": [
        "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1484154218962-a197022b5858?auto=format&fit=crop&w=1200&q=80",
    ],
    "Casa con patio en Huánuco": [
        "https://images.unsplash.com/photo-1570129477492-45c003edd2be?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=1200&q=80",
    ],
    "Cuarto económico para estudiantes": [
        "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1493663284031-b7e3aefcae8e?auto=format&fit=crop&w=1200&q=80",
    ],
    "Departamento moderno en Amarilis": [
        "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1200&q=80",
    ],
    "Habitación en casa compartida": [
        "https://images.unsplash.com/photo-1616594039964-ae9021a400a0?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1554995207-c18c203602cb?auto=format&fit=crop&w=1200&q=80",
    ],
    "Departamento amoblado en Pillco Marca": [
        "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=1200&q=80",
    ],
    "Casa de campo en Mariano Damaso Beraún": [
        "https://images.unsplash.com/photo-1567767292278-a4f21aa2d36e?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=1200&q=80",
    ],
    "Departamento para parejas en Luyando": [
        "https://images.unsplash.com/photo-1484154218962-a197022b5858?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=1200&q=80",
    ],
    "Habitación con baño privado en Pucayacu": [
        "https://images.unsplash.com/photo-1522771739844-6a9f6d5f14af?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?auto=format&fit=crop&w=1200&q=80",
    ],
    "Compartido universitario en Huánuco": [
        "https://images.unsplash.com/photo-1554995207-c18c203602cb?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1616594039964-ae9021a400a0?auto=format&fit=crop&w=1200&q=80",
    ],
    "Mini departamento céntrico en Tingo María": [
        "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=1200&q=80",
    ],
}


BUSCADORES = [
    {
        "correo": "roomie1.demo@example.com",
        "nombre_completo": "Diego Torres Vega",
        "telefono": "931000111",
        "numero_documento": "73000011",
        "colores": ((70, 150, 140), (20, 80, 110)),
        "perfil": {
            "presupuesto_min": Decimal("300.00"),
            "presupuesto_max": Decimal("500.00"),
            "habitos": "No fumo, estudio de noche y juego videojuegos",
            "preferencias": "Buena comunicación y limpieza compartida",
            "descripcion": "Estudiante de ingeniería que busca un cuarto tranquilo.",
            "habitos_nombres": ["No fumo", "Estudio de noche", "Juego videojuegos", "Veo series o películas"],
            "preferencias_nombres": ["Buena comunicación", "Limpieza compartida", "Compañero estudiante"],
            "fuma": False, "tiene_mascotas": False, "horario": "nocturno",
            "nivel_orden": 3, "ocupacion": "estudiante", "genero": "masculino",
            "genero_preferido": "indiferente", "edad": 24,
            "distrito_codigo": "100601", "estado": "activo",
        },
    },
    {
        "correo": "roomie2.demo@example.com",
        "nombre_completo": "Valeria Ríos Campos",
        "telefono": "931000222",
        "numero_documento": "73000012",
        "colores": ((230, 150, 130), (150, 60, 90)),
        "perfil": {
            "presupuesto_min": Decimal("500.00"),
            "presupuesto_max": Decimal("800.00"),
            "habitos": "No fumo, tengo una mascota y cocino",
            "preferencias": "Ambiente tranquilo y aceptar mascotas",
            "descripcion": "Trabajadora que busca compartir un departamento con su gata.",
            "habitos_nombres": ["No fumo", "Tengo mascotas", "Madrugo", "Trabajo de día", "Cocino"],
            "preferencias_nombres": ["Ambiente tranquilo", "Aceptar mascotas", "Limpieza compartida"],
            "fuma": False, "tiene_mascotas": True, "horario": "temprano",
            "nivel_orden": 5, "ocupacion": "trabajador", "genero": "femenino",
            "genero_preferido": "indiferente", "edad": 27,
            "distrito_codigo": "100102", "estado": "activo",
        },
    },
    {
        "correo": "roomie3.demo@example.com",
        "nombre_completo": "Mateo Quispe León",
        "telefono": "931000333",
        "numero_documento": "73000013",
        "colores": ((140, 180, 220), (50, 90, 150)),
        "perfil": {
            "presupuesto_min": Decimal("250.00"),
            "presupuesto_max": Decimal("450.00"),
            "habitos": "No fumo, hago deporte y leo",
            "preferencias": "Ambiente sociable y compañero estudiante",
            "descripcion": "Estudiante deportista que busca un espacio cerca de la universidad.",
            "habitos_nombres": ["No fumo", "Hago deporte", "Leo", "Soy sociable"],
            "preferencias_nombres": ["Ambiente sociable", "Compañero estudiante", "Buena comunicación"],
            "fuma": False, "tiene_mascotas": False, "horario": "flexible",
            "nivel_orden": 3, "ocupacion": "estudiante", "genero": "masculino",
            "genero_preferido": "masculino", "edad": 21,
            "distrito_codigo": "100601", "estado": "activo",
        },
    },
    {
        "correo": "roomie4.demo@example.com",
        "nombre_completo": "Camila Fernández Soto",
        "telefono": "931000444",
        "numero_documento": "73000014",
        "colores": ((220, 170, 210), (120, 60, 130)),
        "perfil": {
            "presupuesto_min": Decimal("600.00"),
            "presupuesto_max": Decimal("900.00"),
            "habitos": "No fumo, soy ordenada y prefiero el silencio",
            "preferencias": "Ambiente tranquilo y respeto por el descanso",
            "descripcion": "Profesional que busca un departamento silencioso y bien ubicado.",
            "habitos_nombres": ["No fumo", "Soy ordenado/a", "Prefiero el silencio", "Trabajo de día"],
            "preferencias_nombres": ["Ambiente tranquilo", "Respeto por el descanso", "No fumar en casa"],
            "fuma": False, "tiene_mascotas": False, "horario": "temprano",
            "nivel_orden": 5, "ocupacion": "trabajador", "genero": "femenino",
            "genero_preferido": "femenino", "edad": 30,
            "distrito_codigo": "100101", "estado": "activo",
        },
    },
    {
        "correo": "roomie5.demo@example.com",
        "nombre_completo": "Sebastián Paredes Núñez",
        "telefono": "931000555",
        "numero_documento": "73000015",
        "colores": ((120, 180, 170), (20, 90, 100)),
        "perfil": {
            "presupuesto_min": Decimal("400.00"),
            "presupuesto_max": Decimal("650.00"),
            "habitos": "No fumo, cocino y escucho música",
            "preferencias": "Buena comunicación y limpieza compartida",
            "descripcion": "Estudio y trabajo; busco un compañero responsable.",
            "habitos_nombres": ["No fumo", "Cocino", "Escucho música", "Soy flexible con horarios"],
            "preferencias_nombres": ["Buena comunicación", "Limpieza compartida", "Compañero trabajador"],
            "fuma": False, "tiene_mascotas": False, "horario": "flexible",
            "nivel_orden": 4, "ocupacion": "ambos", "genero": "masculino",
            "genero_preferido": "indiferente", "edad": 26,
            "distrito_codigo": "100111", "estado": "activo",
        },
    },
    {
        "correo": "roomie6.demo@example.com",
        "nombre_completo": "Daniela Vargas Ruiz",
        "telefono": "931000666",
        "numero_documento": "73000016",
        "colores": ((240, 180, 160), (160, 80, 90)),
        "perfil": {
            "presupuesto_min": Decimal("300.00"),
            "presupuesto_max": Decimal("550.00"),
            "habitos": "No fumo, leo y duermo temprano",
            "preferencias": "Ambiente tranquilo y compañero estudiante",
            "descripcion": "Estudiante de enfermería que busca un cuarto tranquilo.",
            "habitos_nombres": ["No fumo", "Leo", "Duermo temprano", "No tengo mascotas"],
            "preferencias_nombres": ["Ambiente tranquilo", "Compañero estudiante", "Respeto por el descanso"],
            "fuma": False, "tiene_mascotas": False, "horario": "temprano",
            "nivel_orden": 5, "ocupacion": "estudiante", "genero": "femenino",
            "genero_preferido": "femenino", "edad": 23,
            "distrito_codigo": "100602", "estado": "activo",
        },
    },
    {
        "correo": "roomie7.demo@example.com",
        "nombre_completo": "Andrés Castillo Meza",
        "telefono": "931000777",
        "numero_documento": "73000017",
        "colores": ((150, 160, 190), (50, 70, 110)),
        "perfil": {
            "presupuesto_min": Decimal("700.00"),
            "presupuesto_max": Decimal("1100.00"),
            "habitos": "No fumo, trabajo de día y hago deporte",
            "preferencias": "Ambiente tranquilo y limpieza compartida",
            "descripcion": "Profesional que busca un departamento para compartir.",
            "habitos_nombres": ["No fumo", "Trabajo de día", "Hago deporte", "Soy ordenado/a"],
            "preferencias_nombres": ["Ambiente tranquilo", "Limpieza compartida", "Compañero trabajador"],
            "fuma": False, "tiene_mascotas": False, "horario": "temprano",
            "nivel_orden": 4, "ocupacion": "trabajador", "genero": "masculino",
            "genero_preferido": "indiferente", "edad": 35,
            "distrito_codigo": "100101", "estado": "activo",
        },
    },
    {
        "correo": "roomie8.demo@example.com",
        "nombre_completo": "Fernanda López Chávez",
        "telefono": "931000888",
        "numero_documento": "73000018",
        "colores": ((220, 170, 220), (100, 70, 150)),
        "perfil": {
            "presupuesto_min": Decimal("450.00"),
            "presupuesto_max": Decimal("750.00"),
            "habitos": "No fumo, tengo un perro pequeño y cocino",
            "preferencias": "Aceptar mascotas y ambiente sociable",
            "descripcion": "Trabajo y estudio; busco compartir con alguien que acepte mascotas.",
            "habitos_nombres": ["No fumo", "Tengo mascotas", "Soy sociable", "Cocino"],
            "preferencias_nombres": ["Aceptar mascotas", "Ambiente sociable", "Buena comunicación"],
            "fuma": False, "tiene_mascotas": True, "horario": "flexible",
            "nivel_orden": 3, "ocupacion": "ambos", "genero": "femenino",
            "genero_preferido": "indiferente", "edad": 29,
            "distrito_codigo": "100601", "estado": "activo",
        },
    },
]


def _eliminar_publicacion_antigua(db) -> None:
    publicacion = db.scalar(
        select(Alojamiento).where(Alojamiento.titulo == PUBLICACION_ANTIGUA)
    )
    if publicacion is None:
        print(f"No se encontró la publicación antigua: {PUBLICACION_ANTIGUA}")
        return
    alojamiento_id = publicacion.alojamiento_id
    carpeta = (
        settings.archivos_dir
        / "publicos"
        / "alojamientos"
        / str(alojamiento_id)
    )
    db.execute(
        delete(Alojamiento).where(Alojamiento.alojamiento_id == alojamiento_id)
    )
    db.flush()
    if carpeta.exists():
        shutil.rmtree(carpeta)
    print(f"Publicación eliminada: #{alojamiento_id} {PUBLICACION_ANTIGUA}")


def _asignar_comodidades(db, publicacion, nombres) -> None:
    if not nombres:
        return
    comodidades = list(
        db.scalars(select(Comodidad).where(Comodidad.nombre.in_(nombres)))
    )
    publicacion.comodidades = comodidades
    db.flush()
    faltantes = sorted(set(nombres) - {c.nombre for c in comodidades})
    if faltantes:
        print(f"  Aviso: comodidades no encontradas: {', '.join(faltantes)}")


def main() -> None:
    with SessionLocal() as db:
        repo = RepositorioUsuariosSQLAlchemy(db)

        _eliminar_publicacion_antigua(db)

        arrendadores = {}
        for datos in ARRENDADORES:
            usuario = _crear_usuario(
                db, repo, datos, "arrendador", ruc=datos["ruc"]
            )
            arrendadores[datos["correo"]] = usuario

        for datos in PUBLICACIONES:
            datos = dict(datos)
            correo = datos.pop("arrendador")
            comodidades = datos.pop("comodidades", ())
            datos["fotos"] = FOTOS.get(datos["titulo"], [])
            publicacion = _crear_publicacion(db, arrendadores[correo], datos)
            _asignar_comodidades(db, publicacion, comodidades)

        for datos in BUSCADORES:
            usuario = _crear_usuario(db, repo, datos, "buscador")
            _crear_perfil(db, usuario, datos["perfil"])

        db.commit()

    print("\nVariedad cargada correctamente.")
    print(f"  Contraseña para todas las cuentas demo: {CLAVE_DEMO}")
    print("  Arrendadores nuevos:")
    for datos in ARRENDADORES:
        print(f"    {datos['correo']}")
    print("  Buscadores para 'Compartir vivienda':")
    for datos in BUSCADORES:
        print(f"    {datos['correo']}")


if __name__ == "__main__":
    main()
