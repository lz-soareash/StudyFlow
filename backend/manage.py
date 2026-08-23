#!/usr/bin/env python
"""
Ponto de entrada de linha de comando do Django para o projeto StudyFlow.

Permite executar comandos de gerenciamento como:
  python manage.py runserver      - Inicia o servidor de desenvolvimento
  python manage.py migrate        - Aplica migrações do banco de dados
  python manage.py seed_studyflow - Popula o banco com dados iniciais
  python manage.py createsuperuser - Cria um usuário administrador
"""

import os
import sys


def main():
    """Configura o módulo de settings padrão e executa o comando solicitado."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
