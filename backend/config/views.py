"""
Views de configuração do projeto StudyFlow.

Responsáveis por servir os arquivos estáticos do frontend (HTML, CSS, JS)
diretamente pelo servidor Django, sem precisar de um servidor web separado.
"""

import mimetypes
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404

# Diretório onde estão os arquivos do frontend
FRONTEND_DIR = Path(settings.BASE_DIR).parent / "frontend"


def serve_frontend(request, path=""):
    """
    Serve arquivos HTML, CSS, JS e outros do frontend.

    - Se nenhum caminho for informado (URL raiz), redireciona para login.html
    - Verifica se o arquivo existe dentro do diretório do frontend (previne traversal)
    - Retorna o arquivo com o tipo MIME correto (text/html, text/css, etc.)

    Args:
        request: Requisição HTTP do Django
        path: Caminho do arquivo solicitado (ex: 'login.html', 'assets/css/styles.css')

    Returns:
        FileResponse com o conteúdo do arquivo ou Http404 se não encontrado

    Raises:
        Http404: Se o arquivo não existir ou estiver fora do diretório do frontend
    """
    # Página padrão quando acessa a raiz do site
    if not path:
        path = "login.html"

    # Resolve o caminho absoluto e verifica se está dentro do diretório do frontend
    target = (FRONTEND_DIR / path).resolve()
    if FRONTEND_DIR.resolve() not in target.parents or not target.is_file():
        raise Http404

    # Retorna o arquivo com o tipo MIME correto
    content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
    return FileResponse(open(target, "rb"), content_type=content_type)
