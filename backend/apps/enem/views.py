"""
Views do app Enem - EstudoFlow.

Endpoints que expõem a integração com a API pública de questões do ENEM:

PROVAS:
- provas_view: lista todas as provas disponíveis (por ano)

QUESTÕES:
- questoes_view: lista questões de uma prova (com paginação e filtros)
- questao_detalhe_view: retorna uma questão específica pelo índice

TREINO (gamificação):
- enem_status_view: estatísticas do usuário (acertos, erros, precisão)
- enem_responder_view: processa a resposta de uma questão e distribui XP
"""

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.core.services import processar_ganho_xp, registrar_historico
from apps.enem.models import TentativaEnem
from apps.enem.services import EnemApiError, listar_provas, listar_questoes, obter_questao

# XP concedido por questão do ENEM acertada
XP_POR_QUESTAO_ENEM = 10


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


# ==============================================================================
# TREINO DO ENEM (GAMIFICAÇÃO)
# ==============================================================================


@api_view(["GET"])
def enem_status_view(request):
    """
    Retorna as estatísticas do usuário nos treinos do ENEM.

    Permite ao frontend exibir o desempenho global: total de questões
    respondidas, acertos, erros e precisão, além de um resumo por disciplina.

    Returns:
        200: {total, acertos, erros, precisao, disciplinas: [{disciplina, total, acertos}]}
    """
    user = request.user
    tentativas = list(TentativaEnem.objects.filter(usuario=user))
    total = len(tentativas)
    acertos = sum(1 for t in tentativas if t.acertou)

    por_disciplina = {}
    for t in tentativas:
        d = por_disciplina.setdefault(t.disciplina, {"total": 0, "acertos": 0})
        d["total"] += 1
        d["acertos"] += 1 if t.acertou else 0

    return Response({
        "total": total,
        "acertos": acertos,
        "erros": total - acertos,
        "precisao": round((acertos / total) * 100) if total else 0,
        "disciplinas": [
            {"disciplina": nome, **dados}
            for nome, dados in sorted(por_disciplina.items(), key=lambda x: -x[1]["total"])
        ],
    })


@api_view(["POST"])
def enem_responder_view(request):
    """
    Processa a resposta de uma questão do ENEM e distribui XP.

    Body (JSON):
        ano: int - Ano da prova (ex: 2023)
        indice: int - Índice da questão (ex: 136)
        alternativa: str - Letra escolhida (A, B, C, D ou E)

    Regras de XP:
    - Acertou pela primeira vez: +10 XP (e verificações de conquistas)
    - Já havia acertado antes: não ganha XP novamente (evita farming)
    - Errou: não ganha XP, mas registra a tentativa

    Returns:
        200: {acertou, xp_ganho, ja_respondida, alternativa_correta, contexto, desbloqueadas}
        400: Dados inválidos
        502: API do ENEM indisponível
    """
    user = request.user

    # ---- Validação dos parâmetros ----
    try:
        ano = int(request.data.get("ano"))
        indice = int(request.data.get("indice"))
    except (TypeError, ValueError):
        return Response(
            {"detail": "ano e indice são obrigatórios."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    alternativa = (request.data.get("alternativa") or "").strip().upper()
    if not alternativa or alternativa not in "ABCDE":
        return Response(
            {"detail": "alternativa obrigatória (A, B, C, D ou E)."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # ---- Busca a questão na API (com cache) ----
    try:
        questao = obter_questao(ano, indice)
    except EnemApiError as erro:
        return Response({"erro": str(erro)}, status=status.HTTP_502_BAD_GATEWAY)

    alternativa_correta = (questao.get("correctAlternative") or "").upper()
    acertou = alternativa == alternativa_correta
    disciplina = questao.get("discipline") or ""

    # ---- Registra a tentativa (cada questão conta apenas uma vez) ----
    # Em corrida (dois cliques simultâneos), o get_or_create pode levantar
    # IntegrityError na segunda chamada; tratamos como "já respondida".
    from django.db import IntegrityError

    try:
        tentativa, criada = TentativaEnem.objects.get_or_create(
            usuario=user,
            ano=ano,
            indice=indice,
            defaults={
                "disciplina": disciplina,
                "alternativa": alternativa,
                "acertou": acertou,
                "xp_ganho": XP_POR_QUESTAO_ENEM if acertou else 0,
            },
        )
    except IntegrityError:
        tentativa = TentativaEnem.objects.get(usuario=user, ano=ano, indice=indice)
        criada = False

    ja_respondida = not criada
    xp_efetivo = 0

    if ja_respondida:
        # Já respondeu antes: não duplica XP de acerto
        xp_efetivo = 0
    else:
        xp_efetivo = XP_POR_QUESTAO_ENEM if acertou else 0

    # ---- Distribui XP / histórica ----
    desbloqueadas = []
    if acertou and xp_efetivo > 0:
        desbloqueadas = processar_ganho_xp(
            user,
            xp_efetivo,
            "QUESTAO",
            f"Acertou uma questão ENEM {ano} (q{indice})",
        )
    elif not acertou:
        registrar_historico(
            user,
            "QUESTAO",
            f"Treinou uma questão ENEM {ano} (q{indice})",
            0,
        )

    return Response({
        "acertou": acertou,
        "xp_ganho": xp_efetivo,
        "ja_respondida": ja_respondida,
        "alternativa_correta": alternativa_correta,
        "contexto": questao.get("context", ""),
        "introducao_alternativas": questao.get("alternativesIntroduction", ""),
        "desbloqueadas": [
            {"codigo": c.codigo, "nome": c.nome, "xp_recompensa": c.xp_recompensa}
            for c in desbloqueadas
        ],
    })
