"""
Serializers do app Core - EstudoFlow.

Funções responsáveis por converter os modelos do banco de dados em
dicionários JSON para envio ao frontend. Cada serializer inclui:
- Dados básicos do modelo
- Dados calculados (status, progresso, relacionamentos)

SERIALIZERS:
- serializer_materia: dados básicos de uma matéria com progresso
- serializer_materia_detalhe: matéria completa com lista de aulas
- serializer_aula: dados de uma aula com status do usuário
- serializer_exercicio: exercício com alternativas
- serializer_conquista: conquista com status de desbloqueio
"""

from apps.core.models import (
    Anotacao,
    Aula,
    AulaConcluida,
    Conquista,
    ConquistaUsuario,
    Favorito,
    Revisao,
    Tentativa,
)
from apps.core.services import progresso_materia


# ==============================================================================
# FUNÇÃO AUXILIAR: SERIALIZAÇÃO BÁSICA DE AULA
# ==============================================================================


def _aula_basica(aula, user, concluidas=None, favoritadas=None, anotacoes=None):
    """
    Serializa os dados básicos de uma aula para um usuário específico.

    Inclui:
    - Dados da aula (id, título, descrição, XP, dificuldade, tempo)
    - Status personalizado do usuário (concluída, favoritada, anotação)

    Os parâmetros `concluidas`, `favoritadas` e `anotacoes` (conjuntos/dicts
    de IDs pré-computados) evitam N+1 queries quando várias aulas são
    serializadas de uma vez.

    Args:
        aula: Instância do modelo Aula
        user: Usuário logado (para verificar status)
        concluidas: Conjunto de IDs de aulas concluídas (opcional)
        favoritadas: Conjunto de IDs de aulas favoritadas (opcional)
        anotacoes: Dict {aula_id: texto} de anotações (opcional)

    Returns:
        dict com dados da aula e status do usuário
    """
    if concluidas is not None:
        concluida = aula.id in concluidas
    else:
        concluida = AulaConcluida.objects.filter(usuario=user, aula=aula).exists()

    if favoritadas is not None:
        favoritada = aula.id in favoritadas
    else:
        favoritada = Favorito.objects.filter(usuario=user, aula=aula).exists()

    if anotacoes is not None:
        anotacao = anotacoes.get(aula.id, "")
    else:
        anotacao_obj = Anotacao.objects.filter(usuario=user, aula=aula).first()
        anotacao = anotacao_obj.texto if anotacao_obj else ""

    return {
        "id": aula.id,
        "materia_id": aula.materia_id,
        "titulo": aula.titulo,
        "descricao": aula.descricao,
        "dificuldade": aula.dificuldade,
        "tempo": aula.tempo,
        "xp_recompensa": aula.xp_recompensa,
        "ordem": aula.ordem,
        "concluida": concluida,
        "favoritada": favoritada,
        "anotacao": anotacao,
        "exercicios": aula.exercicios.filter(ativa=True).count(),
    }


# ==============================================================================
# SERIALIZERS DE MATÉRIA
# ==============================================================================


def serializer_materia(materia, user, feitas=None):
    """
    Serializa dados básicos de uma matéria.

    Inclui:
    - Dados da matéria (id, nome, descrição, ícone, cor, dificuldade)
    - Contagem de aulas e exercícios ativos
    - Progresso do usuário (0-100%)

    Args:
        materia: Instância do modelo Materia
        user: Usuário logado
        feitas: Aulas concluídas pelo usuário (opcional — evita N+1 em listas)

    Returns:
        dict com dados da matéria e progresso
    """
    return {
        "id": materia.id,
        "nome": materia.nome,
        "descricao": materia.descricao,
        "icone": materia.icone,
        "cor": materia.cor,
        "dificuldade": materia.dificuldade,
        "aulas": materia.aulas.filter(ativa=True).count(),
        "exercicios": materia.exercicios.filter(ativa=True).count(),
        "progresso": progresso_materia(user, materia, feitas=feitas),
    }


def serializer_materia_detalhe(materia, user):
    """
    Serializa dados completos de uma matéria, incluindo lista de aulas.

    A lista de aulas inclui:
    - Todos os dados básicos de cada aula
    - Indicador 'atual': True se for a próxima aula não concluída
    - Status de conclusão individual de cada aula

    Args:
        materia: Instância do modelo Materia
        user: Usuário logado

    Returns:
        dict com dados da matéria e lista de aulas detalhadas
    """
    data = serializer_materia(materia, user)
    aulas = list(materia.aulas.filter(ativa=True).order_by("ordem", "id"))

    # Conjunto de IDs de aulas já concluídas pelo usuário
    concluidas = set(
        AulaConcluida.objects.filter(usuario=user, aula__materia=materia).values_list("aula_id", flat=True)
    )

    # Identifica qual é a próxima aula não concluída (para indicar "aula atual")
    proxima_nao_concluida = next((a for a in aulas if a.id not in concluidas), None)

    data["aulas"] = []
    # Pré-computa status das aulas em lote (evita N+1 por aula: concluída,
    # favoritada e anotação passam a ser consultadas de uma única vez)
    favoritadas = set(
        Favorito.objects.filter(usuario=user, aula__in=aulas).values_list("aula_id", flat=True)
    )
    anotacoes = dict(
        Anotacao.objects.filter(usuario=user, aula__in=aulas).values_list("aula_id", "texto")
    )
    for indice, aula in enumerate(aulas):
        concluida = aula.id in concluidas
        atual = not concluida and aula.id == (proxima_nao_concluida.id if proxima_nao_concluida else None)
        # Bloqueada: ainda não concluída e existe alguma aula anterior não concluída
        bloqueada = not concluida and any(a.id not in concluidas for a in aulas[:indice])
        data["aulas"].append({
            **_aula_basica(aula, user, concluidas, favoritadas, anotacoes),
            "atual": atual,
            "bloqueada": bloqueada,
        })
    return data


# ==============================================================================
# SERIALIZERS DE AULA
# ==============================================================================


def serializer_aula(aula, user):
    """
    Serializa dados completos de uma aula para exibição individual.

    Inclui dados básicos da aula mais:
    - Nome e cor da matéria pai
    - Conteúdo textual completo
    - Quantidade de exercícios vinculados

    Args:
        aula: Instância do modelo Aula
        user: Usuário logado

    Returns:
        dict com dados completos da aula
    """
    data = _aula_basica(aula, user)
    data["materia_nome"] = aula.materia.nome
    data["materia_cor"] = aula.materia.cor
    data["conteudo"] = aula.conteudo
    data["exercicios"] = aula.exercicios.filter(ativa=True).count()
    data["bloqueada"] = _aula_bloqueada(aula.id, aula.materia_id, user)
    return data


# ==============================================================================
# SERIALIZADOR DE AULA (BLOQUEIO DA TRILHA)
# ==============================================================================


def _aula_bloqueada(aula_id, materia_id, user):
    """
    Verifica se uma aula está bloqueada na trilha para o usuário.

    Uma aula está bloqueada se ainda não foi concluída e existe alguma
    aula anterior (na ordem da trilha) que também não foi concluída.
    Isso garante o fluxo sequencial: só a próxima aula pendente fica aberta.

    Args:
        aula_id: ID da aula verificada
        materia_id: ID da matéria da aula
        user: Usuário logado

    Returns:
        bool: True se a aula está bloqueada
    """
    aulas = list(Aula.objects.filter(materia_id=materia_id, ativa=True).order_by("ordem", "id"))
    indice = next((i for i, a in enumerate(aulas) if a.id == aula_id), None)
    if indice is None:
        return False

    concluidas = set(
        AulaConcluida.objects.filter(usuario=user, aula__materia_id=materia_id).values_list("aula_id", flat=True)
    )
    return aula_id not in concluidas and any(a.id not in concluidas for a in aulas[:indice])


# ==============================================================================
# SERIALIZERS DE EXERCÍCIO
# ==============================================================================


def serializer_exercicio(exercicio):
    """
    Serializa um exercício com suas alternativas.

    Retorna dados do exercício mais a lista de alternativas
    (apenas o texto, sem indicar qual está correta para evitar fraude).

    Args:
        exercicio: Instância do modelo Exercicio (com alternativas pré-carregadas)

    Returns:
        dict com dados do exercício e lista de alternativas
    """
    return {
        "id": exercicio.id,
        "materia_id": exercicio.materia_id,
        "aula_id": exercicio.aula_id,
        "pergunta": exercicio.pergunta,
        "explicacao": exercicio.explicacao,
        "dificuldade": exercicio.dificuldade,
        "xp_recompensa": exercicio.xp_recompensa,
        "alternativas": [
            {"texto": alternativa.texto}
            for alternativa in exercicio.alternativas.all()
        ],
    }


# ==============================================================================
# SERIALIZERS DE CONQUISTA
# ==============================================================================


def serializer_conquista(conquista, user):
    """
    Serializa uma conquista com status de desbloqueio para o usuário.

    Verifica se o usuário já desbloqueou esta conquista e inclui
    essa informação no retorno.

    Args:
        conquista: Instância do modelo Conquista
        user: Usuário logado

    Returns:
        dict com dados da conquista e status de desbloqueio
    """
    desbloqueada = ConquistaUsuario.objects.filter(usuario=user, conquista=conquista).exists()
    return {
        "codigo": conquista.codigo,
        "nome": conquista.nome,
        "descricao": conquista.descricao,
        "icone": conquista.icone,
        "xp_recompensa": conquista.xp_recompensa,
        "desbloqueada": desbloqueada,
    }
