# core/models.py

from django.db import models


class EmpresaRemitente(models.Model):
    """
    Empresa que genera los envíos (tienda online, centro de distribución, etc.).
    """

    nombre = models.CharField(max_length=150)
    identificador_fiscal = models.CharField(max_length=30, blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Empresa remitente"
        verbose_name_plural = "Empresas remitentes"
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Envio(models.Model):
    """
    Envío de última milla. El estado refleja la fase del flujo operativo
    en la que se encuentra, siguiendo las fases estándar de última milla.
    """

    class Estado(models.TextChoices):
        ETIQUETA_CREADA = 'etiqueta_creada', 'etiqueta creada'
        EN_DEPOSITO_LOCAL = 'en_deposito_local', 'en depósito local'
        DESPACHADO = 'despachado', 'despachado'
        EN_REPARTO = 'en_reparto', 'en reparto'
        ENTREGADO = 'entregado', 'entregado'
        INCIDENCIA = 'incidencia', 'incidencia'

    empresa = models.ForeignKey(
        EmpresaRemitente,
        on_delete=models.PROTECT,
        related_name='envios',
    )
    codigo_seguimiento = models.CharField(
        max_length=40,
        unique=True,
        help_text="Identificador público del envío, ej: ENV-3390"
    )
    destinatario = models.CharField(max_length=150)
    direccion_destino = models.CharField(max_length=255)
    cantidad_bultos = models.PositiveIntegerField(default=1)
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.ETIQUETA_CREADA,
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Envío"
        verbose_name_plural = "Envíos"
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['codigo_seguimiento']),
        ]

    def __str__(self):
        return f"{self.codigo_seguimiento} ({self.estado})"


class MovimientoOperativo(models.Model):
    """
    Evento dentro del flujo logístico de un envío. La confirmación de un
    despacho crea uno de tipo DESPACHO: ese registro ES la constancia
    persistente de la acción.
    """

    class TipoEvento(models.TextChoices):
        ETIQUETA_CREADA = 'etiqueta_creada', 'Etiqueta creada'
        EN_DEPOSITO_LOCAL = 'en_deposito_local', 'Ingreso a depósito local'
        DESPACHO = 'despacho', 'Despacho confirmado'
        EN_REPARTO = 'en_reparto', 'Salida a reparto'
        ENTREGA = 'entrega', 'Entrega'
        INCIDENCIA = 'incidencia', 'Incidencia'

    envio = models.ForeignKey(
        Envio,
        on_delete=models.CASCADE,
        related_name='movimientos',
    )
    codigo = models.CharField(
        max_length=40,
        unique=True,
        help_text="Identificador público del movimiento, ej: MOV-9931"
    )
    tipo_evento = models.CharField(max_length=20, choices=TipoEvento.choices)
    descripcion = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Movimiento operativo"
        verbose_name_plural = "Movimientos operativos"
        ordering = ['fecha']

    def __str__(self):
        return f"{self.codigo} - {self.get_tipo_evento_display()}"