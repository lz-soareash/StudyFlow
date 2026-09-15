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

    As disciplinas são normalizadas em objetos {value, label}, pois a
    API externa retorna um array de objetos com esses campos (ex:
    {"value": "matematica", "label": "Matemática e suas Tecnologias"}).
    O frontend exibe a label e usa o value para filtrar as questões.

    Returns:
        list de dicts com título, ano, disciplinas e línguas de cada prova
    """
    provas = _requisicao_get("/exams")
    for prova in provas:
        disciplinas = prova.get("disciplines") or []
        prova["disciplines"] = [
            {"value": d.get("value", str(d)), "label": d.get("label", str(d))}
            for d in disciplinas
        ]
    return provas


def listar_questoes(ano, limit=None, offset=None, disciplina=None, linguagem=None):
    """
    Retorna as questões de uma prova do ENEM, com paginação e filtros opcionais.

    A API externa só suporta paginar por offset e filtrar por idioma (language).
    O filtro por disciplina é realizado localmente sobre o conjunto completo
    de questões da prova (baixado por paginação e cacheado em memória).

    Args:
        ano: Ano da prova (ex: 2023)
        limit: Quantidade máxima de questões retornadas (padrão: 50)
        offset: Deslocamento para paginação (ex: 135)
        disciplina: Filtra por disciplina (ex: "matematica")
        linguagem: Filtra língua estrangeira (ex: "ingles" ou "espanhol")

    Returns:
        dict com metadados da prova ("metadata") e lista "questions"
    """
    questoes = _todas_questoes(ano, linguagem)

    if disciplina:
        alvo = disciplina.lower()
        questoes = [q for q in questoes if (q.get("discipline") or "").lower() == alvo]

    offset = int(offset) if offset else 0
    limit = int(limit) if limit else 50
    fatia = questoes[offset : offset + limit]

    return {
        "metadata": {
            "limit": limit,
            "offset": offset,
            "total": len(questoes),
            "hasMore": (offset + limit) < len(questoes),
        },
        "questions": fatia,
    }


@lru_cache(maxsize=64)
def _todas_questoes(ano, linguagem=None):
    """
    Baixa e retorna todas as questões de uma prova, paginando a API externa.

    A API pública limita o tamanho de cada página (50 questões por página),
    por isso é necessário percorrer todas as páginas via offset. O resultado
    completo é cacheado em memória.

    Args:
        ano: Ano da prova (ex: 2023)
        linguagem: Filtra língua estrangeira (ex: "ingles")

    Returns:
        list com todas as questões da prova
    """
    base = f"/exams/{ano}/questions"
    questao_por_indice = {}
    anonimos = 0
    offset = 0
    while True:
        caminho = f"{base}?limit=50&offset={offset}"
        if linguagem:
            caminho += f"&language={linguagem}"
        dados = _requisicao_get(caminho)
        pagina = dados.get("questions") or []
        if not pagina:
            break
        for questao in pagina:
            indice = questao.get("index")
            if indice is None:
                anonimos += 1
                indice = f"extra-{ano}-{anonimos}"
            questao_por_indice[indice] = questao
        if not dados.get("metadata", {}).get("hasMore"):
            break
        offset += len(pagina)
    return list(questao_por_indice.values())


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
