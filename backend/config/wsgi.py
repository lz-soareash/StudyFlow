"""
Ponto de entrada WSGI (Web Server Gateway Interface) do projeto StudyFlow.

Usado por servidores de produção como Gunicorn ou uWSGI para se comunicar
com a aplicação Django. Configura o módulo de settings padrão do projeto.
"""

import os

from django.core.wsgi import get_wsgi_application

# Define o módulo de configurações padrão do Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# Aplicação WSGI que os servidores web utilizam para processar requisições
application = get_wsgi_application()
