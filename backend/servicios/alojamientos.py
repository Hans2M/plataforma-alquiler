import json
from datetime import datetime, timedelta, timezone

from dominio.consultas import (
    AlertaPublicacion,
    AlertasBuscador,
    ContactoArrendador,
    ConteoEventos,
    DemandaPublicacion,
    PaginaCatalogo,
    PanelDemanda,
    RecomendacionAlojamiento,
    RecomendacionesBuscador,
)
from dominio.errores import NoEncontrado, Prohibido, ValidacionInvalida
from dominio.puertos import (
    RepositorioAlertas,
    RepositorioAlojamientos,
    RepositorioCompaneros,
    RepositorioDemanda,
)
from dominio.recomendaciones import (
    OfertaPublicacion,
    PerfilDemanda,
    evaluar_publicacion,
)
from esquemas.datos import AlojamientoEditar, AlojamientoEntrada
from modelos.alojamiento import Alojamiento, Comodidad, ImagenAlojamiento

DIAS_DEMANDA = 7


class ServicioAlojamientos:
    """Casos de uso de publicaciones de alojamiento."""

    def __init__(
        self,
        alojamientos: RepositorioAlojamientos,
        companeros: RepositorioCompaneros | None = None,
        demanda: RepositorioDemanda | None = None,
        alertas: RepositorioAlertas | None = None,
    ) -> None:
        self.alojamientos = alojamientos
        self.companeros = companeros
        self.demanda = demanda
        self.alertas = alertas

    def buscar(
        self,
        distrito: str | None,
        tipo: str | None,
        precio_max: float | None,
        texto: str | None,
        pagina: int,
        limite: int,
        precio_min: float | None = None,
        dias: int | None = None,
        orden: str = "recientes",
        distrito_id: int | None = None,
        provincia_id: int | None = None,
        departamento_id: int | None = None,
        genero_aceptado: str | None = None,
        publico_objetivo: str | None = None,
        personas: int | None = None,
        acepta_mascotas: bool | None = None,
        comodidad_ids: list[int] | None = None,
    ) -> list[Alojamiento]:
        if (
            precio_min is not None
            and precio_max is not None
            and precio_min > precio_max
        ):
            raise ValidacionInvalida(
                "El precio mínimo no puede superar al precio máximo"
            )
        if personas is not None and personas < 1:
            raise ValidacionInvalida(
                "La cantidad de personas debe ser mayor que cero"
            )
        if comodidad_ids and not self.alojamientos.comodidades_validas(
            comodidad_ids
        ):
            raise ValidacionInvalida("Una comodidad no existe")
        return self.alojamientos.buscar(
            distrito,
            tipo,
            precio_max,
            texto,
            pagina,
            limite,
            precio_min,
            dias,
            orden,
            distrito_id,
            provincia_id,
            departamento_id,
            genero_aceptado,
            publico_objetivo,
            personas,
            acepta_mascotas,
            comodidad_ids,
        )

    def buscar_paginado(
        self,
        distrito: str | None,
        tipo: str | None,
        precio_max: float | None,
        texto: str | None,
        pagina: int,
        limite: int,
        precio_min: float | None = None,
        dias: int | None = None,
        orden: str = "recientes",
        distrito_id: int | None = None,
        provincia_id: int | None = None,
        departamento_id: int | None = None,
        genero_aceptado: str | None = None,
        publico_objetivo: str | None = None,
        personas: int | None = None,
        acepta_mascotas: bool | None = None,
        comodidad_ids: list[int] | None = None,
    ) -> PaginaCatalogo:
        """Catálogo paginado con el total de coincidencias."""
        items = self.buscar(
            distrito,
            tipo,
            precio_max,
            texto,
            pagina,
            limite,
            precio_min,
            dias,
            orden,
            distrito_id,
            provincia_id,
            departamento_id,
            genero_aceptado,
            publico_objetivo,
            personas,
            acepta_mascotas,
            comodidad_ids,
        )
        total = self.alojamientos.contar(
            distrito,
            tipo,
            precio_max,
            texto,
            precio_min,
            dias,
            distrito_id,
            provincia_id,
            departamento_id,
            genero_aceptado,
            publico_objetivo,
            personas,
            acepta_mascotas,
            comodidad_ids,
        )
        return PaginaCatalogo(
            items=items,
            total=total,
            pagina=pagina,
            limite=limite,
            hay_mas=pagina * limite < total,
        )

    def de_arrendador(self, uid: int) -> list[Alojamiento]:
        return self.alojamientos.de_arrendador(uid)

    def favoritos(self, uid: int) -> list[Alojamiento]:
        return self.alojamientos.favoritos(uid)

    def favoritos_ids(self, uid: int) -> list[int]:
        return self.alojamientos.favoritos_ids(uid)

    def agregar_favorito(self, uid: int, alojamiento_id: int) -> None:
        if self.alojamientos.por_id(alojamiento_id) is None:
            raise NoEncontrado('Alojamiento no encontrado')
        self.alojamientos.agregar_favorito(uid, alojamiento_id)

    def quitar_favorito(self, uid: int, alojamiento_id: int) -> None:
        self.alojamientos.quitar_favorito(uid, alojamiento_id)

    def comodidades(self) -> list[Comodidad]:
        return self.alojamientos.comodidades()

    @staticmethod
    def _perfil_demanda(perfil) -> PerfilDemanda:
        return PerfilDemanda(
            presupuesto_min=perfil.presupuesto_min,
            presupuesto_max=perfil.presupuesto_max,
            genero=perfil.genero,
            genero_preferido=perfil.genero_preferido,
            edad=perfil.edad,
            distrito_id=perfil.distrito_id,
            ocupacion=perfil.ocupacion,
            tiene_mascotas=perfil.tiene_mascotas,
            habito_ids=tuple(perfil.habito_ids),
            preferencia_ids=tuple(perfil.preferencia_ids),
        )

    @staticmethod
    def _oferta_publicacion(alojamiento: Alojamiento) -> OfertaPublicacion:
        return OfertaPublicacion(
            precio=alojamiento.precio,
            genero_aceptado=alojamiento.genero_aceptado or "indiferente",
            publico_objetivo=alojamiento.publico_objetivo or "todos",
            edad_min=alojamiento.edad_min,
            edad_max=alojamiento.edad_max,
            distrito_id=alojamiento.distrito_id,
            capacidad_max=alojamiento.capacidad_max,
            acepta_parejas=alojamiento.acepta_parejas,
            acepta_mascotas=alojamiento.acepta_mascotas,
            normas=alojamiento.normas,
            comodidad_ids=tuple(alojamiento.comodidad_ids),
            fecha_publicacion=alojamiento.fecha_publicacion,
        )

    @classmethod
    def _compatible(
        cls,
        perfil: PerfilDemanda,
        oferta: OfertaPublicacion,
    ) -> bool:
        """Compatibilidad dura más presupuesto suficiente.

        Se usa para estimar demanda potencial: un buscador cuenta si su
        perfil no queda excluido y si puede pagar el precio publicado.
        """
        if not evaluar_publicacion(perfil, oferta).compatible:
            return False
        return (
            perfil.presupuesto_max is None
            or oferta.precio <= perfil.presupuesto_max
        )

    def _registrar_alertas(self, alojamiento: Alojamiento) -> None:
        """Crea avisos para los buscadores activos que encajan.

        La restricción única de la tabla evita repetir la misma alerta si
        el arrendador edita o reactiva la publicación.
        """
        if self.alertas is None or self.companeros is None:
            return
        if alojamiento.estado != "activo":
            return
        oferta = self._oferta_publicacion(alojamiento)
        for perfil in self.companeros.perfiles_activos():
            if perfil.buscador_id == alojamiento.arrendador_id:
                continue
            demanda = self._perfil_demanda(perfil)
            evaluacion = evaluar_publicacion(demanda, oferta)
            if not evaluacion.compatible:
                continue
            if (
                demanda.presupuesto_max is not None
                and oferta.precio > demanda.presupuesto_max
            ):
                continue
            self.alertas.crear(
                perfil.buscador_id,
                alojamiento.alojamiento_id,
                evaluacion.puntaje,
                evaluacion.motivos,
            )

    def recomendados(self, uid: int, limite: int = 6) -> RecomendacionesBuscador:
        """Publicaciones ordenadas para el perfil de un buscador.

        Sin perfil activo se devuelven las más recientes sin puntaje. Con
        perfil activo se descartan solo las incompatibilidades duras
        declaradas por el arrendador y el resto se ordena por afinidad.
        El catálogo completo sigue disponible en ``buscar``.
        """
        activos = self.alojamientos.activos(limite=100)
        perfil = self.companeros.por_buscador(uid) if self.companeros else None

        if perfil is None or perfil.estado != "activo":
            recientes = tuple(
                RecomendacionAlojamiento(alojamiento=a)
                for a in activos[:limite]
            )
            return RecomendacionesBuscador(
                personalizado=False,
                perfil_activo=False,
                total_catalogo=len(activos),
                recomendaciones=recientes,
            )

        demanda = self._perfil_demanda(perfil)

        evaluadas: list[tuple[Alojamiento, int, tuple[str, ...]]] = []
        for alojamiento in activos:
            oferta = self._oferta_publicacion(alojamiento)
            evaluacion = evaluar_publicacion(demanda, oferta)
            if not evaluacion.compatible:
                continue
            evaluadas.append(
                (alojamiento, evaluacion.puntaje, evaluacion.motivos)
            )

        evaluadas.sort(
            key=lambda fila: (-fila[1], fila[0].alojamiento_id)
        )
        recomendaciones = tuple(
            RecomendacionAlojamiento(
                alojamiento=alojamiento,
                puntaje=puntaje,
                motivos=motivos,
            )
            for alojamiento, puntaje, motivos in evaluadas[:limite]
        )
        return RecomendacionesBuscador(
            personalizado=True,
            perfil_activo=True,
            total_catalogo=len(activos),
            recomendaciones=recomendaciones,
        )

    def registrar_vista(
        self, alojamiento_id: int, usuario_id: int | None = None
    ) -> None:
        """Registra una vista real de detalle, sin bloquear la respuesta."""
        if self.demanda is None:
            return
        obj = self.alojamientos.por_id(alojamiento_id)
        if obj is None or obj.estado != "activo":
            return
        # Las visitas del propio arrendador no cuentan como demanda.
        if usuario_id is not None and obj.arrendador_id == usuario_id:
            return
        self.demanda.registrar(alojamiento_id, "vista", usuario_id)

    def registrar_contacto(self, uid: int, alojamiento_id: int) -> None:
        """Registra que un buscador intentó contactar al arrendador."""
        obj = self.detalle(alojamiento_id)
        if obj.arrendador_id == uid:
            raise Prohibido("No puedes contactar tu propia publicación")
        if self.demanda is not None:
            self.demanda.registrar(alojamiento_id, "contacto", uid)

    def panel_demanda(self, uid: int) -> PanelDemanda:
        """Demanda real y potencial de las publicaciones del arrendador.

        Solo devuelve conteos agregados: no expone qué buscador vio o
        contactó cada publicación.
        """
        publicaciones = self.alojamientos.de_arrendador(uid)
        ids = [p.alojamiento_id for p in publicaciones]
        desde = datetime.now(timezone.utc) - timedelta(days=DIAS_DEMANDA)
        conteos = (
            self.demanda.conteos(ids, desde) if self.demanda else {}
        )
        perfiles = (
            self.companeros.perfiles_activos() if self.companeros else []
        )
        demandas_perfil = [
            self._perfil_demanda(perfil) for perfil in perfiles
        ]

        filas: list[DemandaPublicacion] = []
        buscadores_compatibles: set[int] = set()
        for publicacion in publicaciones:
            oferta = self._oferta_publicacion(publicacion)
            compatibles = 0
            # Una publicación inactiva no es visible: no tiene demanda
            # potencial, aunque conserve su historial de vistas.
            if publicacion.estado == "activo":
                for perfil, demanda_perfil in zip(
                    perfiles, demandas_perfil, strict=False
                ):
                    if self._compatible(demanda_perfil, oferta):
                        compatibles += 1
                        buscadores_compatibles.add(perfil.buscador_id)
            conteo = conteos.get(
                publicacion.alojamiento_id, ConteoEventos()
            )
            filas.append(
                DemandaPublicacion(
                    alojamiento_id=publicacion.alojamiento_id,
                    titulo=publicacion.titulo,
                    estado=publicacion.estado,
                    precio=publicacion.precio,
                    vistas=conteo.vistas,
                    contactos=conteo.contactos,
                    vistas_recientes=conteo.vistas_recientes,
                    contactos_recientes=conteo.contactos_recientes,
                    buscadores_compatibles=compatibles,
                    precio_promedio_zona=self.alojamientos.promedio_precio_zona(
                        publicacion.distrito_id,
                        publicacion.distrito,
                        publicacion.tipo,
                        publicacion.alojamiento_id,
                    ),
                    ultima_actividad=conteo.ultima_actividad,
                )
            )

        filas.sort(
            key=lambda fila: (
                fila.estado != "activo",
                -fila.vistas_recientes,
                -fila.vistas,
                fila.alojamiento_id,
            )
        )
        return PanelDemanda(
            total_publicaciones=len(filas),
            publicaciones_activas=sum(
                1 for fila in filas if fila.estado == "activo"
            ),
            total_vistas=sum(fila.vistas for fila in filas),
            total_contactos=sum(fila.contactos for fila in filas),
            total_vistas_recientes=sum(
                fila.vistas_recientes for fila in filas
            ),
            total_contactos_recientes=sum(
                fila.contactos_recientes for fila in filas
            ),
            total_buscadores_compatibles=len(buscadores_compatibles),
            publicaciones=tuple(filas),
        )

    @staticmethod
    def _motivos_alerta(texto: str | None) -> tuple[str, ...]:
        if not texto:
            return ()
        try:
            datos = json.loads(texto)
        except (TypeError, ValueError):
            return ()
        if not isinstance(datos, list):
            return ()
        return tuple(str(motivo) for motivo in datos)

    def alertas_buscador(
        self, uid: int, limite: int = 20
    ) -> AlertasBuscador:
        """Alertas del buscador con la publicación que las originó."""
        if self.alertas is None:
            return AlertasBuscador(total=0, no_leidas=0)
        items: list[AlertaPublicacion] = []
        for registro in self.alertas.listar(uid, limite):
            alojamiento = self.alojamientos.por_id(registro.alojamiento_id)
            if alojamiento is None:
                continue
            items.append(
                AlertaPublicacion(
                    alerta_id=registro.alerta_id,
                    alojamiento=alojamiento,
                    puntaje=registro.puntaje,
                    motivos=self._motivos_alerta(registro.motivos),
                    leida=registro.leida,
                    creada_en=registro.creada_en,
                )
            )
        return AlertasBuscador(
            total=self.alertas.contar(uid),
            no_leidas=self.alertas.contar_no_leidas(uid),
            items=tuple(items),
        )

    def marcar_alerta(self, uid: int, alerta_id: int) -> int:
        if self.alertas is None or not self.alertas.marcar_leida(
            uid, alerta_id
        ):
            raise NoEncontrado("Alerta no encontrada")
        return self.alertas.contar_no_leidas(uid)

    def marcar_todas_alertas(self, uid: int) -> int:
        if self.alertas is None:
            return 0
        return self.alertas.marcar_todas(uid)

    def detalle(self, alojamiento_id: int) -> Alojamiento:
        obj = self.alojamientos.por_id(alojamiento_id)
        if obj is None or obj.estado != "activo":
            raise NoEncontrado("Alojamiento no disponible")
        return obj

    def imagenes(self, alojamiento_id: int) -> list[ImagenAlojamiento]:
        obj = self.alojamientos.por_id(alojamiento_id)
        if obj is None or obj.estado != "activo":
            raise NoEncontrado("Publicación no disponible")
        return self.alojamientos.imagenes_de(alojamiento_id)

    def ruta_imagen(self, imagen_id: int) -> str:
        imagen = self.alojamientos.imagen_por_id(imagen_id)
        if imagen is None:
            raise NoEncontrado("Imagen no encontrada")
        obj = self.alojamientos.por_id(imagen.alojamiento_id)
        if obj is None or obj.estado != "activo":
            raise NoEncontrado("Imagen no publicada")
        return imagen.ruta_archivo

    def contacto(self, alojamiento_id: int) -> ContactoArrendador:
        """Datos de contacto del propietario de una publicación activa.

        Solo se exponen a usuarios autenticados (la capa API exige sesión).
        """
        obj = self.alojamientos.por_id(alojamiento_id)
        if obj is None or obj.estado != "activo":
            raise NoEncontrado("Alojamiento no disponible")
        propietario = self.alojamientos.propietario_de(alojamiento_id)
        if propietario is None:
            raise NoEncontrado("Arrendador no encontrado")
        return ContactoArrendador(
            arrendador_id=propietario.usuario_id,
            nombre_completo=propietario.nombre_completo,
            telefono=propietario.telefono,
            correo=propietario.correo,
        )

    def crear(self, uid: int, datos: AlojamientoEntrada) -> Alojamiento:
        if not self.alojamientos.comodidades_validas(datos.comodidad_ids):
            raise ValidacionInvalida("Una comodidad no existe")
        valores = datos.model_dump(exclude={"comodidad_ids"})
        self._normalizar_ubicacion(valores, parcial=False)
        self._validar_politicas(valores)
        nuevo = Alojamiento(
            arrendador_id=uid,
            destacado=False,
            **valores,
        )
        self.alojamientos.agregar(nuevo)
        self.alojamientos.asignar_comodidades(
            nuevo.alojamiento_id, datos.comodidad_ids
        )
        self._registrar_alertas(nuevo)
        return nuevo

    def _validar_politicas(
        self, valores: dict, obj: Alojamiento | None = None
    ) -> None:
        """Valida edades, capacidad y normas, considerando la edición parcial."""
        actual = lambda clave: valores.get(
            clave, getattr(obj, clave, None) if obj is not None else None
        )
        edad_min = actual("edad_min")
        edad_max = actual("edad_max")
        if (
            edad_min is not None
            and edad_max is not None
            and edad_min > edad_max
        ):
            raise ValidacionInvalida(
                "La edad mínima no puede superar a la edad máxima"
            )
        capacidad = actual("capacidad_max")
        if capacidad is not None and not 1 <= capacidad <= 20:
            raise ValidacionInvalida(
                "La capacidad debe estar entre 1 y 20 personas"
            )
        normas = actual("normas")
        if normas is not None and len(normas) > 500:
            raise ValidacionInvalida(
                "Las normas no pueden superar los 500 caracteres"
            )

    def _normalizar_ubicacion(self, valores: dict, parcial: bool) -> None:
        """Traduce UBIGEO/tipo a ids y mantiene el texto histórico.

        En creación exige ubicación y tipo (por id o por texto). En edición
        parcial solo valida los campos presentes.
        """
        distrito_id = valores.get("distrito_id")
        tipo_id = valores.get("tipo_id")

        if distrito_id is not None:
            distrito = self.alojamientos.distrito(distrito_id)
            if distrito is None:
                raise ValidacionInvalida("El distrito indicado no existe")
            valores["distrito"] = distrito.nombre
        elif not parcial and not valores.get("distrito"):
            raise ValidacionInvalida("Indica el distrito del alojamiento")

        if tipo_id is not None:
            tipo = self.alojamientos.tipo(tipo_id)
            if tipo is None or not tipo.activo:
                raise ValidacionInvalida(
                    "El tipo de alojamiento no existe o está inactivo"
                )
            valores["tipo"] = tipo.codigo
        elif not parcial and not valores.get("tipo"):
            raise ValidacionInvalida("Indica el tipo de alojamiento")

    def modificar(
        self, uid: int, alojamiento_id: int, datos: AlojamientoEditar
    ) -> Alojamiento:
        obj = self.alojamientos.por_id(alojamiento_id)
        if obj is None:
            raise NoEncontrado("Publicación no encontrada")
        if obj.arrendador_id != uid:
            raise Prohibido("Solo el propietario puede modificar esta publicación")

        cambios = datos.model_dump(exclude_unset=True)
        ids = cambios.pop("comodidad_ids", None)
        if ids is not None and not self.alojamientos.comodidades_validas(ids):
            raise ValidacionInvalida("Una comodidad no existe")
        self._normalizar_ubicacion(cambios, parcial=True)
        self._validar_politicas(cambios, obj)
        normas = cambios.get("normas")
        if isinstance(normas, str):
            cambios["normas"] = normas.strip() or None
        for clave, valor in cambios.items():
            setattr(obj, clave, valor)
        if ids is not None:
            self.alojamientos.asignar_comodidades(obj.alojamiento_id, ids)
        self._registrar_alertas(obj)
        return obj

    def desactivar(self, uid: int, alojamiento_id: int) -> Alojamiento:
        obj = self.alojamientos.por_id(alojamiento_id)
        if obj is None:
            raise NoEncontrado("Publicación no encontrada")
        if obj.arrendador_id != uid:
            raise Prohibido("No eres el propietario")
        obj.estado = "inactivo"
        return obj

    def registrar_imagen(
        self, uid: int, alojamiento_id: int, ruta: str
    ) -> ImagenAlojamiento:
        obj = self.alojamientos.por_id(alojamiento_id)
        if obj is None or obj.arrendador_id != uid:
            raise NoEncontrado("Publicación propia no encontrada")
        imagen = ImagenAlojamiento(
            alojamiento_id=alojamiento_id,
            ruta_archivo=ruta,
            orden=0,
        )
        self.alojamientos.agregar_imagen(imagen)
        return imagen
