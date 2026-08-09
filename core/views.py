# core/views.py

import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .services import confirmar_despacho, EnvioInexistente, DespachoNoValido


@csrf_exempt
@require_POST
def confirmar_despacho_view(request, codigo_seguimiento):
    """
    POST /api/envios/<codigo_seguimiento>/confirmar-despacho/

    La view solo coordina la request y la response. Toda la lógica de
    negocio (validaciones, transacción, creación del movimiento) vive
    en el servicio de dominio confirmar_despacho().
    """

    observaciones = ""
    if request.body:
        try:
            payload = json.loads(request.body)
            observaciones = payload.get('observaciones', '')
        except json.JSONDecodeError:
            return JsonResponse(
                {'confirmado': False, 'error': 'El cuerpo de la request no es JSON válido.'},
                status=400,
            )

    try:
        resultado = confirmar_despacho(
            codigo_seguimiento=codigo_seguimiento,
            observaciones=observaciones,
        )
        return JsonResponse(resultado, status=200)

    except EnvioInexistente as error:
        return JsonResponse(
            {'confirmado': False, 'error': str(error)},
            status=404,
        )

    except DespachoNoValido as error:
        return JsonResponse(
            {
                'confirmado': False,
                'error': str(error),
                'estado_actual': error.estado_actual,
            },
            status=409,
        )

    except Exception:
        return JsonResponse(
            {'confirmado': False, 'error': 'Ocurrió un error inesperado al confirmar el despacho.'},
            status=500,
        )