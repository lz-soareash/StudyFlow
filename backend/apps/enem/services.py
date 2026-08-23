"""
Serviços do app Enem - EstudoFlow.

Módulo de integração com a API pública de questões do ENEM (api.enem.dev):

FUNÇÕES:
- listar_provas: retorna todas as provas disponíveis (por ano)
- listar_questoes: retorna as questões de uma prova (com paginação e filtros)
- obter_questao: retorna uma questão específica de uma prova

Observações:
- As respostas da API externa são cacheadas em memória para reduzir
  chamadas repetidas e melhorar o tempo de resposta.
"""

import json
from functools import lru_cache
from urllib.parse import urlencode
from urllib.request import Request, urlopen

# URL base da API pública do ENEM
ENEM_API_BASE_URL = "https://api.enem.dev/v1"

# Tempo limite (em segundos) para cada chamada à API externa
ENEM_API_TIMEOUT = 15


class EnemApiError(Exception):
    """Erro retornado quando a API externa do ENEM falha ou está indisponível."""


@lru_cache(maxsize=128)
def _requisicao_get(caminho):
    """
    Realiza uma requisição GET à API do ENEM e retorna o JSON decodificado.

    O caminho é relativo à base (ex: "/exams"). Os resultados são cacheados
    em memória (lru_cache), pois as provas e questões do ENEM não mudam.

    Args:
        caminho: Caminho do endpoint (ex: "/exams/2023/questions?limit=10")

    Returns:
        dict/list com o JSON de resposta da API

    Raises:
        EnemApiError: se a API estiver indisponível ou responder com erro
    """
    url = f"{ENEM_API_BASE_URL}{caminho}"
    try:
        requisicao = Request(url, headers={"Accept": "application/json", "User-Agent": "StudyFlow/0.1"})
        with urlopen(requisicao, timeout=ENEM_API_TIMEOUT) as resposta:
            return json.loads(resposta.read().decode("utf-8"))
    except Exception as erro:
        raise EnemApiError(f"Falha ao consultar a API do ENEM ({url}): {erro}") from erro


def listar_provas():
    """
    Retorna a lista de todas as provas do ENEM disponíveis na API.

    Returns:
        list de dicts com título, ano, disciplinas e línguas de cada prova
    """
    return _requisicao_get("/exams")


def listar_questoes(ano, limit=None, offset=None, disciplina=None, linguagem=None):
    """
    Retorna as questões de uma prova do ENEM, com paginação e filtros opcionais.

    Args:
        ano: Ano da prova (ex: 2023)
        limit: Quantidade máxima de questões retornadas (padrão da API: 50)
        offset: Deslocamento para paginação (ex: 135)
        disciplina: Filtra por disciplina (ex: "matematica")
        linguagem: Filtra língua estrangeira (ex: "ingles" ou "espanhol")

    Returns:
        dict com metadados da prova ("metadata") e lista "questions"
    """
    parametros = {"limit": limit, "offset": offset, "discipline": disciplina, "language": linguagem}
    query = urlencode({k: v for k, v in parametros.items() if v not in (None, "")})
    caminho = f"/exams/{ano}/questions" + (f"?{query}" if query else "")
    return _requisicao_get(caminho)


def obter_questao(ano, indice):
    """
    Retorna uma questão específica de uma prova do ENEM pelo índice.

    Args:
        ano: Ano da prova (ex: 2022)
        indice: Índice da questão dentro da prova (começa em 135)

    Returns:
        dict com os dados completos da questão (título, alternativas, etc.)
    """
    return _requisicao_get(f"/exams/{ano}/questions/{indice}")
