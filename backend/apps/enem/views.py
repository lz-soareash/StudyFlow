"""
Views do app Enem - EstudoFlow.

Endpoints que expõem a integração com a API pública de questões do ENEM:

PROVAS:
- provas_view: lista todas as provas disponíveis (por ano)

QUESTÕES:
- questoes_view: lista questões de uma prova (com paginação e filtros)
- questao_detalhe_view: retorna uma questão específica pelo índice
"""

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.enem.services import EnemApiError, listar_provas, listar_questoes, obter_questao


# ==============================================================================
# PROVAS
# ==============================================================================


@api_view(["GET"])
def provas_view(request):
    """
    Retorna a lista de todas as provas do ENEM disponíveis.

    Exemplo de resposta:
    [
        {
            "title": "ENEM 2023",
            "year": 2023,
            "disciplines": [...],
            "languages": [...]
        },
        ...
    ]
    """
    try:
        return Response(listar_provas())
    except EnemApiError as erro:
        return Response({"erro": str(erro)}, status=status.HTTP_502_BAD_GATEWAY)


# ==============================================================================
# QUESTÕES
# ==============================================================================


@api_view(["GET"])
def questoes_view(request, ano):
    """
    Retorna as questões de uma prova do ENEM.

    Parâmetros de query (opcionais):
    - limit: quantidade máxima de questões (padrão da API: 50)
    - offset: deslocamento para paginação (ex: 135)
    - disciplina: filtra por disciplina (ex: matematica)
    - linguagem: filtra língua estrangeira (ex: ingles ou espanhol)

    Exemplo: /api/enem/provas/2023/questoes/?limit=10&disciplina=matematica
    """
    try:
        dados = listar_questoes(
            ano,
            limit=request.query_params.get("limit"),
            offset=request.query_params.get("offset"),
            disciplina=request.query_params.get("disciplina"),
            linguagem=request.query_params.get("linguagem"),
        )
        return Response(dados)
    except EnemApiError as erro:
        return Response({"erro": str(erro)}, status=status.HTTP_502_BAD_GATEWAY)


@api_view(["GET"])
def questao_detalhe_view(request, ano, indice):
    """
    Retorna uma questão específica de uma prova do ENEM pelo índice.

    Exemplo: /api/enem/provas/2022/questoes/140/
    """
    try:
        return Response(obter_questao(ano, indice))
    except EnemApiError as erro:
        return Response({"erro": str(erro)}, status=status.HTTP_502_BAD_GATEWAY)
