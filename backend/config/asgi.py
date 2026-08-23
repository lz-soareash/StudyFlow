"""
Ponto de entrada ASGI (Asynchronous Server Gateway Interface) do projeto StudyFlow.

Usado por servidores assíncronos como Daphne ou Uvicorn para suportar
WebSocket e outros protocolos assíncronos. Configura o módulo de settings padrão.
"""

import os

from django.core.asgi import get_asgi_application

# Define o módulo de configurações padrão do Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# Aplicação ASGI para processamento assíncrono de requisições
application = get_asgi_application()
