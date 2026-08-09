# core/services.py

import random

from django.db import transaction, IntegrityError

from .models import Envio, MovimientoOperativo


class EnvioInexistente(Exception):
    """El envío indicado no existe en el sistema."""
    pass


class DespachoNoValido(Exception):
    """
    La confirmación fue rechazada por una regla del dominio: el envío
    no se encuentra en la fase que habilita el despacho.
    """
    def __init__(self, mensaje, estado_actual):
        super().__init__(mensaje)
        self.estado_actual = estado_actual


ESTADO_HABILITANTE = Envio.Estado.EN_DEPOSITO_LOCAL
INTENTOS_GENERACION_CODIGO = 5


def _generar_codigo_movimiento():
    """
    Genera un identificador público para el movimiento, ej: MOV-9931.
    No se usa el id interno de la base a propósito, para no acoplar la
    trazabilidad operativa a detalles de infraestructura.
    """
    numero = random.randint(1000, 9999)
    return f"MOV-{numero}"


def _crear_movimiento_con_codigo_unico(envio, tipo_evento, descripcion=""):
    """
    Crea el movimiento operativo reintentando la generación del código
    ante una colisión de unicidad. Cada intento corre en su propio
    savepoint (atomic anidado): una colisión puntual no invalida la
    transacción externa que agrupa toda la confirmación.
    """
    for _ in range(INTENTOS_GENERACION_CODIGO):
        codigo = _generar_codigo_movimiento()
        try:
            with transaction.atomic():
                return MovimientoOperativo.objects.create(
                    envio=envio,
                    codigo=codigo,
                    tipo_evento=tipo_evento,
                    descripcion=descripcion,
                )
        except IntegrityError:
            continue

    raise RuntimeError(
        "No se pudo generar un código de movimiento único tras varios intentos."
    )


def confirmar_despacho(codigo_seguimiento, observaciones=""):
    """
    Servicio de dominio: confirma el despacho de un envío.

    Reglas:
    - El envío debe existir.
    - El envío debe estar en la fase EN_DEPOSITO_LOCAL. Cualquier otra
      fase rechaza la operación.

    Efectos (todos o ninguno, en una única transacción):
    - El envío pasa a DESPACHADO.
    - Se crea un MovimientoOperativo de tipo DESPACHO: es la constancia
      persistente de la confirmación.

    No retorna entidades del dominio: devuelve un diccionario plano,
    listo para que la view arme la respuesta HTTP.
    """
    with transaction.atomic():
        try:
            envio = Envio.objects.select_for_update().get(
                codigo_seguimiento=codigo_seguimiento
            )
        except Envio.DoesNotExist:
            raise EnvioInexistente(
                f"No existe un envío con código '{codigo_seguimiento}'."
            )

        if envio.estado != ESTADO_HABILITANTE:
            raise DespachoNoValido(
                mensaje=(
                    f"El envío '{codigo_seguimiento}' no puede despacharse "
                    f"desde el estado '{envio.get_estado_display()}'."
                ),
                estado_actual=envio.get_estado_display(),
            )

        estado_anterior = envio.get_estado_display()

        envio.estado = Envio.Estado.DESPACHADO
        envio.save(update_fields=['estado'])

        movimiento = _crear_movimiento_con_codigo_unico(
            envio=envio,
            tipo_evento=MovimientoOperativo.TipoEvento.DESPACHO,
            descripcion=observaciones,
        )

        return {
            'envio': envio.codigo_seguimiento,
            'estado_anterior': estado_anterior,
            'estado_nuevo': envio.get_estado_display(),
            'movimiento_creado': movimiento.codigo,
            'confirmado': True,
        }