## Preview
![alt text](./img/image.png)
![alt text](./img/image-1.png)
![alt text](./img/image-2.png)
![alt text](./img/image-3.png)

## Acerca del proyecto

Implementé una funcionalidad crítica en sistemas de logística de última milla usados por operadores que ejecutan despachos diarios para múltiples empresas remitentes. En este contexto, un despacho confirmado impacta inventario, estado del envío y trazabilidad operativa. El negocio necesita que esos cambios ocurran juntos o no ocurran.

La funcionalidad permite confirmar un despacho operativo desde el sistema administrativo. Confirmar un despacho implica marcar un envío como despachado, registrar un movimiento operativo asociado y dejar constancia persistente de la acción. Esa confirmación representa un punto de no retorno dentro del flujo logístico.

El sistema recibe una acción explícita para confirmar un despacho. A partir de esa acción se ejecutan múltiples cambios persistentes que forman una única operación lógica. Todos los cambios deben aplicarse de forma consistente. Si alguno falla, el sistema debe conservar el estado previo sin exponer resultados parciales.

La operación impacta varias piezas del dominio. El envío cambia de estado. Se crea un nuevo movimiento operativo que deja registro del despacho. La información persistida debe reflejar exactamente una confirmación completa o ninguna.

La implementación utiliza control transaccional para agrupar los cambios. El dominio define qué significa un despacho válido y en qué condiciones puede confirmarse. La infraestructura asegura que los cambios se apliquen como una unidad indivisible.

La funcionalidad se expone mediante una view que recibe la intención de confirmar un despacho. La view delega la operación a un servicio de dominio. La respuesta comunica si la confirmación fue exitosa o si fue rechazada por reglas del dominio o por fallos operativos.

El flujo modifica estado. La consistencia es prioritaria. La operación nunca deja datos intermedios visibles. El sistema siempre responde con el resultado real de la operación.

Restricciones técnicas:

- Usar control transaccional provisto por Django.

- Usar servicios de dominio para orquestar la operación.

- No distribuir lógica de negocio en la view.

- No retornar entidades del dominio.

- La respuesta es JSON estructurado.

Criterio de éxito:

- Un despacho confirmado aplica todos los cambios esperados.

- Un fallo durante la operación no deja estado parcial.

- El estado persistido refleja exactamente lo ocurrido.

- Cambiar el orden o fallar un paso altera el resultado sin corromper datos.

El valor para el negocio está en la confianza operativa. Esta funcionalidad garantiza que una acción crítica del día a día logístico se registre de forma coherente, auditable y segura.

## Configuración del proyecto

Este proyecto utiliza variables de entorno para gestionar datos sensibles (como `SECRET_KEY` y credenciales de base de datos), evitando exponerlos en el control de versiones.

### Requisitos previos

- Python 3.x
- pip

### Instalación

1. Cloná el repositorio:
```bash
   git clone https://github.com/luccamaidana/confirmacion-transaccional-despacho-django
   cd orden-retiro-django
```

2. Creá y activá un entorno virtual:
```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instalá las dependencias:
```bash
   pip install -r requirements.txt
```

4. Creá un archivo `.env` en la raíz del proyecto, usando `.env.example` como referencia, y completá tus propios valores:

5. Ejecutá el servidor de desarrollo:
```bash
   python manage.py runserver
```

### Seguridad

Las credenciales y claves sensibles se gestionan mediante `python-decouple` y un archivo `.env` (excluido del repositorio vía `.gitignore`), siguiendo buenas prácticas de seguridad en proyectos Django.
