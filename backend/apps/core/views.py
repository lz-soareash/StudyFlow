"""
Views do app Core - EstudoFlow.

Endpoints da API principal do aplicativo, organizados por funcionalidade:

DASHBOARD:
- dashboard_view: dados do painel principal (stats, matérias, conquistas)

MATÉRIAS:
- materias_view: lista todas as matérias ativas
- materia_detalhe_view: detalhe de uma matéria com suas aulas

AULAS:
- aula_detalhe_view: detalhe de uma aula (conteúdo, status, exercícios)
- aula_concluir_view: marca aula como concluída e distribui XP
- aula_favoritar_view: alterna status de favorito na aula
- aula_anotacao_view: salva anotação pessoal na aula

EXERCÍCIOS:
- exercicios_view: lista exercícios (opcionalmente filtrando por aula)
- exercicio_responder_view: processa resposta e retorna resultado

REVISÕES:
- revisoes_view: lista exercícios pendentes de revisão espaçada

CONQUISTAS:
- conquistas_view: lista todas as conquistas com status de desbloqueio

FAVORITOS:
- favoritos_view: lista aulas favoritadas pelo usuário

PERFIL:
- perfil_view: dados completos do perfil (GET) e atualização de meta (PUT)
"""

from django.db.models import Count
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.core.models import (
    Anotacao,
    Aula,
    AulaConcluida,
    Conquista,
    Favorito,
    Historico,
    Materia,
    Tentativa,
)
from apps.core.serializers import (
    _aula_bloqueada,
    serializer_aula,
    serializer_conquista,
    serializer_exercicio,
    serializer_materia,
    serializer_materia_detalhe,
)
from apps.core.services import (
    calcular_precisao,
    calcular_streak,
    nivel_info,
    processar_ganho_xp,
    progresso_materia,
    questoes_para_revisao,
    registrar_historico,
    registrar_revisao,
    xp_hoje,
)


# ==============================================================================
# FUNÇÕES AUXILIARES
# ==============================================================================


def _lista_conquistas(user):
    """
    Retorna a lista completa de conquistas serializadas para um usuário.

    Inclui todas as conquistas (bloqueadas e desbloqueadas) para que
    o frontend possa exibir o progresso do usuário.

    Args:
        user: Usuário logado

    Returns:
        list de dicts com dados de cada conquista + status de desbloqueio
    """
    return [serializer_conquista(c, user) for c in Conquista.objects.all().order_by("ordem", "id")]


def _materias_do_usuario(user):
    """
    Retorna as matérias ativas de acordo com o nível de estudo do usuário.

    O usuário informa seu nível de estudo no cadastro (Ensino Fundamental,
    Ensino Médio ou Superior). Se houver matérias do nível correspondente,
    apenas elas são exibidas. Para o nível Superior (sem matérias próprias)
    ou quando nada corresponde, todas as matérias ativas são exibidas.

    Args:
        user: Usuário logado

    Returns:
        QuerySet de Materia filtrado pelo nível de estudo
    """
    queryset = Materia.objects.filter(ativa=True)
    nivel = (user.nivel or "").strip()
    if nivel:
        correspondentes = queryset.filter(nivel=nivel)
        if correspondentes.exists():
            return correspondentes
    return queryset


def _feitas_por_materia(user, materias):
    """
    Conta as aulas concluídas do usuário por matéria em uma única consulta.

    Usado para calcular o progresso de várias matérias sem N+1 queries.

    Args:
        user: Usuário logado
        materias: Iterável de Materia

    Returns:
        dict {materia_id: total de aulas concluídas}
    """
    ids = [m.id for m in materias]
    if not ids:
        return {}
    resultado = (
        AulaConcluida.objects
        .filter(usuario=user, aula__materia_id__in=ids)
        .values("aula__materia_id")
        .annotate(total=Count("id"))
    )
    return {r["aula__materia_id"]: r["total"] for r in resultado}


# ==============================================================================
# DASHBOARD
# ==============================================================================


@api_view(["GET"])
def dashboard_view(request):
    """
    Retorna os dados do painel principal do usuário.

    Inclui:
    - Dados do usuário: nome, XP, nível, streak, XP de hoje, precisão
    - Primeiras 6 matérias ativas com progresso
    - Quantidade de revisões pendentes
    - Últimas 3 conquistas desbloqueadas

    Returns:
        200: JSON com dados do dashboard
    """
    user = request.user
    historico = list(Historico.objects.filter(usuario=user).order_by("data"))
    info = nivel_info(user.xp)
    revisoes_pendentes = len(questoes_para_revisao(user))
    materias = list(_materias_do_usuario(user)[:6])
    feitas = _feitas_por_materia(user, materias)

    return Response({
        "usuario": {
            "nome": user.get_full_name() or user.email,
            "xp": user.xp,
            "meta_diaria_xp": user.meta_diaria_xp,
            "nivel_info": info,
            "streak": calcular_streak(historico),
            "xp_hoje": xp_hoje(historico),
            "precisao": calcular_precisao(user.tentativas.all())["precisao"],
            "aulas_concluidas": user.aulas_concluidas.count(),
        },
        "materias": [serializer_materia(m, user, feitas=feitas.get(m.id)) for m in materias],
        "revisoes_pendentes": revisoes_pendentes,
        "conquistas_recentes": [c for c in _lista_conquistas(user) if c["desbloqueada"]][:3],
    })


# ==============================================================================
# MATÉRIAS
# ==============================================================================


@api_view(["GET"])
def materias_view(request):
    """
    Lista todas as matérias ativas do sistema.

    Returns:
        200: Lista de matérias com dados básicos e progresso do usuário
    """
    user = request.user
    materias = list(_materias_do_usuario(user))
    feitas = _feitas_por_materia(user, materias)
    return Response([
        serializer_materia(m, user, feitas=feitas.get(m.id))
        for m in materias
    ])


@api_view(["GET"])
def materia_detalhe_view(request, materia_id):
    """
    Retorna detalhes de uma matéria específica, incluindo a lista de aulas.

    A lista de aulas inclui status de conclusão, favorito e anotação
    para cada aula, além de indicar qual é a próxima aula a ser feita.

    Args:
        materia_id: ID da matéria

    Returns:
        200: JSON com dados da matéria e suas aulas
        404: Matéria não encontrada ou inativa
    """
    materia = Materia.objects.filter(id=materia_id, ativa=True).first()
    if not materia:
        return Response({"detail": "Matéria não encontrada."}, status=status.HTTP_404_NOT_FOUND)
    return Response(serializer_materia_detalhe(materia, request.user))


# ==============================================================================
# AULAS
# ==============================================================================


@api_view(["GET"])
def aula_detalhe_view(request, aula_id):
    """
    Retorna detalhes de uma aula, incluindo conteúdo completo e status.

    Inclui:
    - Dados da aula (título, descrição, conteúdo, XP, dificuldade)
    - Status: se está concluída, favoritada, anotação do usuário
    - Nome e cor da matéria pai
    - Quantidade de exercícios vinculados

    Args:
        aula_id: ID da aula

    Returns:
        200: JSON com dados completos da aula
        404: Aula não encontrada ou inativa
    """
    aula = Aula.objects.filter(id=aula_id, ativa=True).select_related("materia").first()
    if not aula:
        return Response({"detail": "Aula não encontrada."}, status=status.HTTP_404_NOT_FOUND)

    # Bloqueia o acesso a aulas ainda não liberadas na trilha
    if _aula_bloqueada(aula.id, aula.materia_id, request.user):
        return Response(
            {"detail": "Aula bloqueada. Conclua as aulas anteriores para desbloqueá-la."},
            status=status.HTTP_403_FORBIDDEN,
        )

    return Response(serializer_aula(aula, request.user))


@api_view(["POST"])
def aula_concluir_view(request, aula_id):
    """
    Marca uma aula como concluída e distribui XP ao usuário.

    Se a aula já foi concluída anteriormente, retorna sem alterar nada.
    Ao concluir, o sistema:
    1. Cria registro de conclusão
    2. Adiciona XP ao usuário (processar_ganho_xp)
    3. Verifica se novas conquistas foram desbloqueadas

    Args:
        aula_id: ID da aula a ser concluída

    Returns:
        200: {ja_concluida: bool, xp_ganho: int, desbloqueadas: list}
        404: Aula não encontrada
    """
    user = request.user
    aula = Aula.objects.filter(id=aula_id, ativa=True).first()
    if not aula:
        return Response({"detail": "Aula não encontrada."}, status=status.HTTP_404_NOT_FOUND)

    # Bloqueia a conclusão de aulas fora da sequência da trilha
    if _aula_bloqueada(aula.id, aula.materia_id, user):
        return Response(
            {"detail": "Aula bloqueada. Conclua as aulas anteriores para desbloqueá-la."},
            status=status.HTTP_403_FORBIDDEN,
        )

    # Verifica se a aula já foi concluída antes
    if AulaConcluida.objects.filter(usuario=user, aula=aula).exists():
        return Response({"ja_concluida": True, "xp_ganho": 0, "desbloqueadas": []})

    # Registra a conclusão de forma idempotente (evita XP duplicado em
    # caso de refresh ou clique duplo — a constraint unique_together garante
    # a consistência e o get_or_create evita 500 em corridas concorrentes)
    _, criado = AulaConcluida.objects.get_or_create(usuario=user, aula=aula)
    if not criado:
        return Response({"ja_concluida": True, "xp_ganho": 0, "desbloqueadas": []})

    desbloqueadas = processar_ganho_xp(
        user,
        aula.xp_recompensa,
        "AULA",
        f"Aula concluída: {aula.titulo}",
    )
    return Response({
        "ja_concluida": False,
        "xp_ganho": aula.xp_recompensa,
        "desbloqueadas": [
            {"codigo": c.codigo, "nome": c.nome, "xp_recompensa": c.xp_recompensa}
            for c in desbloqueadas
        ],
    })


@api_view(["POST"])
def aula_favoritar_view(request, aula_id):
    """
    Alterna o status de favorito de uma aula (toggle).

    Se a aula já estiver favoritada, remove o favorito.
    Se não estiver, adiciona como favorita.

    Args:
        aula_id: ID da aula

    Returns:
        200: {favoritada: bool}
        404: Aula não encontrada
    """
    user = request.user
    aula = Aula.objects.filter(id=aula_id).first()
    if not aula:
        return Response({"detail": "Aula não encontrada."}, status=status.HTTP_404_NOT_FOUND)

    favorito, criado = Favorito.objects.get_or_create(usuario=user, aula=aula)
    if not criado:
        favorito.delete()  # Remove o favorito existente

    return Response({"favoritada": criado})


@api_view(["POST"])
def aula_anotacao_view(request, aula_id):
    """
    Salva ou atualiza uma anotação pessoal em uma aula.

    Cada aula pode ter apenas uma anotação por usuário.
    Se já existir, o texto é atualizado (update_or_create).

    Args:
        aula_id: ID da aula

    Body (JSON):
        texto: str - Conteúdo da anotação

    Returns:
        200: {texto: str} - Anotação salva
        404: Aula não encontrada
    """
    user = request.user
    aula = Aula.objects.filter(id=aula_id).first()
    if not aula:
        return Response({"detail": "Aula não encontrada."}, status=status.HTTP_404_NOT_FOUND)

    texto = request.data.get("texto", "")
    anotacao, _ = Anotacao.objects.update_or_create(
        usuario=user, aula=aula, defaults={"texto": texto}
    )
    return Response({"texto": anotacao.texto})


# ==============================================================================
# EXERCÍCIOS
# ==============================================================================


@api_view(["GET"])
def exercicios_view(request):
    """
    Lista exercícios disponíveis, opcionalmente filtrando por aula ou matéria.

    Para cada exercício, inclui se o usuário já o respondeu antes.

    Query Params:
        aula: ID da aula para filtrar exercícios (opcional)
        materia: ID da matéria para filtrar exercícios (opcional)

    Returns:
        200: Lista de exercícios serializados
    """
    user = request.user
    aula_id = request.query_params.get("aula")
    materia_id = request.query_params.get("materia")
    # Conjunto de IDs já respondidos (uma única consulta em vez de N por exercício)
    respondidos = set(user.tentativas.values_list("exercicio_id", flat=True))
    exercicios = []
    for e in _exercicios_do_banco():
        if aula_id and str(e.aula_id) != str(aula_id):
            continue
        if materia_id and str(e.materia_id) != str(materia_id):
            continue
        item = serializer_exercicio(e)
        item["respondido_antes"] = e.id in respondidos
        exercicios.append(item)
    return Response(exercicios)


def _exercicios_do_banco():
    """
    Retorna todos os exercícios ativos do banco, com alternativas pré-carregadas.

    Usa prefetch_related para otimizar a consulta das alternativas,
    evitando N+1 queries.

    Returns:
        QuerySet de Exercicio com alternativas pré-carregadas
    """
    from apps.core.models import Exercicio
    return Exercicio.objects.filter(ativa=True).order_by("ordem", "id").prefetch_related("alternativas")


@api_view(["POST"])
def exercicio_responder_view(request, exercicio_id):
    """
    Processa a resposta de um exercício e retorna o resultado.

    O fluxo é:
    1. Valida a alternativa selecionada
    2. Verifica se está correta
    3. Cria registro da Tentativa
    4. Agenda/atualiza revisão espaçada (se errou)
    5. Se acertou, distribui XP e verifica conquistas
    6. Se errou, registra no histórico sem XP

    Args:
        exercicio_id: ID do exercício respondido

    Body (JSON):
        alternativa_index: int - Índice da alternativa selecionada (0-3)

    Returns:
        200: {acertou, xp_ganho, explicacao, alternativa_correta_index, desbloqueadas}
        400: Dados inválidos
        404: Exercício não encontrado
    """
    user = request.user
    from apps.core.models import Exercicio

    exercicio = Exercicio.objects.filter(id=exercicio_id, ativa=True).prefetch_related("alternativas").first()
    if not exercicio:
        return Response({"detail": "Exercício não encontrado."}, status=status.HTTP_404_NOT_FOUND)

    alternativas = list(exercicio.alternativas.all())

    # Valida o índice da alternativa selecionada
    try:
        alternativa_index = int(request.data.get("alternativa_index"))
    except (TypeError, ValueError):
        return Response({"detail": "alternativa_index obrigatório."}, status=status.HTTP_400_BAD_REQUEST)

    if alternativa_index < 0 or alternativa_index >= len(alternativas):
        return Response({"detail": "Alternativa inválida."}, status=status.HTTP_400_BAD_REQUEST)

    # Verifica se a resposta está correta
    alternativa = alternativas[alternativa_index]
    acertou = alternativa.correta
    xp_ganho = exercicio.xp_recompensa if acertou else 0

    # Registra a tentativa
    Tentativa.objects.create(
        usuario=user,
        exercicio=exercicio,
        acertou=acertou,
        xp_ganho=xp_ganho,
    )

    # Agenda revisão espaçada (mesmo se acertou, para manter o ciclo)
    registrar_revisao(user, exercicio, acertou)

    # Distribui XP se acertou, ou apenas registra no histórico se errou
    if acertou:
        desbloqueadas = processar_ganho_xp(
            user,
            xp_ganho,
            "QUESTAO",
            f"Acertou uma questão de {exercicio.materia.nome}",
        )
    else:
        registrar_historico(user, "QUESTAO", f"Errou uma questão de {exercicio.materia.nome}", 0)
        desbloqueadas = []

    return Response({
        "acertou": acertou,
        "xp_ganho": xp_ganho,
        "explicacao": exercicio.explicacao,
        "alternativa_correta_index": next(i for i, a in enumerate(alternativas) if a.correta),
        "desbloqueadas": [
            {"codigo": c.codigo, "nome": c.nome, "xp_recompensa": c.xp_recompensa}
            for c in desbloqueadas
        ],
    })


# ==============================================================================
# REVISÕES ESPAÇADAS
# ==============================================================================


@api_view(["GET"])
def revisoes_view(request):
    """
    Lista exercícios pendentes de revisão para o usuário.

    Retorna exercícios cuja data de revisão agendada já chegou ou passou.
    Essas são questões que o usuário errou anteriormente e precisa revisar.

    Returns:
        200: Lista de exercícios pendentes de revisão
    """
    user = request.user
    return Response([serializer_exercicio(e) for e in questoes_para_revisao(user)])


# ==============================================================================
# CONQUISTAS
# ==============================================================================


@api_view(["GET"])
def conquistas_view(request):
    """
    Lista todas as conquistas do sistema com status de desbloqueio.

    Returns:
        200: Lista de conquistas (bloqueadas e desbloqueadas)
    """
    return Response(_lista_conquistas(request.user))


# ==============================================================================
# FAVORITOS
# ==============================================================================


@api_view(["GET"])
def favoritos_view(request):
    """
    Lista todas as aulas que o usuário marcou como favoritas.

    Returns:
        200: Lista de aulas favoritadas com dados completos
    """
    user = request.user
    aulas = Aula.objects.filter(favoritos__usuario=user, ativa=True).select_related("materia").order_by("id")
    return Response([serializer_aula(a, user) for a in aulas])


# ==============================================================================
# PERFIL DO USUÁRIO
# ==============================================================================


@api_view(["GET", "PUT"])
def perfil_view(request):
    """
    Gerencia os dados do perfil do usuário.

    GET: Retorna dados completos do perfil, incluindo:
        - Dados do usuário (nome, e-mail, XP, nível, streak)
        - Progresso em cada matéria
        - Conquistas (bloqueadas e desbloqueadas)
        - Últimas 50 entradas do histórico
        - Estatísticas (aulas concluídas, favoritos, anotações, precisão)

    PUT: Atualiza campos do perfil.
        Body: {meta_diaria_xp: int} — meta diária de XP (> 0)
        Body: {curriculum_id: int} — vincula um currículo ao usuário
        Body: {etapa_academica_id: int|null} — vincula uma etapa ao usuário

    Returns:
        200: Dados do perfil
    """
    user = request.user

    # PUT: atualiza campos do perfil
    if request.method == "PUT":
        meta = request.data.get("meta_diaria_xp")
        if meta is not None:
            try:
                meta = int(meta)
            except (TypeError, ValueError):
                meta = 0
            if meta > 0:
                user.meta_diaria_xp = meta
                user.save(update_fields=["meta_diaria_xp"])

        curriculum_id = request.data.get("curriculum_id")
        if curriculum_id is not None:
            from apps.curriculum.models import AcademicStage, Curriculum

            try:
                user.curriculum = Curriculum.objects.get(id=int(curriculum_id))
                user.save(update_fields=["curriculum"])
            except (Curriculum.DoesNotExist, TypeError, ValueError):
                pass

        etapa_id = request.data.get("etapa_academica_id")
        if etapa_id is not None:
            from apps.curriculum.models import AcademicStage

            if etapa_id == "" or etapa_id is None:
                user.etapa_academica = None
                user.save(update_fields=["etapa_academica"])
            else:
                try:
                    user.etapa_academica = AcademicStage.objects.get(id=int(etapa_id))
                    user.save(update_fields=["etapa_academica"])
                except (AcademicStage.DoesNotExist, TypeError, ValueError):
                    pass

    # Serializa dados do currículo vinculado
    curriculo = None
    etapa = None
    if user.curriculum:
        from apps.curriculum.serializers import serializer_curriculo, serializer_etapa_academica

        curriculo = serializer_curriculo(user.curriculum)
    if user.etapa_academica:
        from apps.curriculum.serializers import serializer_etapa_academica

        etapa = serializer_etapa_academica(user.etapa_academica)

    # Prepara os dados para a resposta
    historico = list(Historico.objects.filter(usuario=user).order_by("-data"))
    materias = list(_materias_do_usuario(user))
    feitas = _feitas_por_materia(user, materias)
    conquistas = _lista_conquistas(user)

    return Response({
        "usuario": {
            "nome": user.get_full_name() or user.email,
            "email": user.email,
            "nivel_estudo": user.nivel,
            "xp": user.xp,
            "meta_diaria_xp": user.meta_diaria_xp,
            "criado_em": user.criado_em.isoformat(),
            "nivel_info": nivel_info(user.xp),
            "streak": calcular_streak(historico),
            "xp_hoje": xp_hoje(historico),
            "precisao": calcular_precisao(user.tentativas.all())["precisao"],
            "curriculo": curriculo,
            "etapa_academica": etapa,
        },
        "materias": [serializer_materia(m, user, feitas=feitas.get(m.id)) for m in materias],
        "aulas_concluidas": user.aulas_concluidas.count(),
        "favoritos": user.favoritos.count(),
        "anotacoes": user.anotacoes.count(),
        "conquistas": conquistas,
        "historico": [
            {
                "tipo": h.tipo,
                "descricao": h.descricao,
                "xp": h.xp,
                "data": h.data.isoformat(),
            }
            for h in historico[:50]
        ],
    })
