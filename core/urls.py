# core/urls.py

from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path(
        'api/envios/<str:codigo_seguimiento>/confirmar-despacho/',
        views.confirmar_despacho_view,
        name='confirmar_despacho',
    ),
]