"""
Serviços do app Core - EstudoFlow.

Módulo contendo toda a lógica de negócio do aplicativo:
- Sistema de níveis e XP (gamificação)
- Cálculo de streak (dias consecutivos)
- Conquistas e suas condições de desbloqueio
- Revisão espaçada (Spaced Repetition)
- Processamento de ganho de XP com bônus de nível

FUNÇÕES DE NÍVEL/XP:
- xp_para_nivel: calcula XP necessário para atingir um nível
- nivel: retorna o nível atual baseado no XP total
- titulo_nivel: retorna o título textual do nível (ex: "Estudante")
- nivel_info: retorna informações completas do nível atual

FUNÇÕES DE GAMIFICAÇÃO:
- calcular_streak: calcula dias consecutivos de atividade
- xp_hoje: soma XP ganho no dia atual
- calcular_precisao: calcula taxa de acertos nos exercícios
- progresso_materia: calcula % de conclusão de uma matéria

FUNÇÕES DE CONQUISTAS:
- condicao_atendida: verifica se uma conquista foi desbloqueada
- verificar_conquistas: desbloqueia conquistas cujas condições foram atendidas
- processar_ganho_xp: adiciona XP, verifica conquistas e aplica bônus de nível

FUNÇÕES DE REVISÃO ESPAÇADA:
- registrar_revisao: agenda ou atualiza revisão para um exercício
- questoes_para_revisao: lista exercícios pendentes de revisão

Algoritmo de revisão espaçada (behavior escolhido pelo produto):
- Erro → revisão para AMANHÃ (1 dia)
- Acerto → espaçamento progressivamente maior (1º acerto: 1 dia; 2º: 3 dias)
- Domínio → remoção da revisão (3 acertos seguidos)

FUNÇÕES AUXILIARES:
- registrar_historico: cria registro no histórico de atividades
- conceder_bonus_nivel: aplica bônus de XP ao subir de nível
"""

from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.core.models import (
    AulaConcluida,
    Conquista,
    ConquistaUsuario,
    Historico,
    Revisao,
    Tentativa,
)


# ==============================================================================
# CONSTANTES DO SISTEMA DE NÍVEIS
# ==============================================================================

# Títulos dos níveis, do 1 ao 12 (após isso, mantém "Lenda")
NIVEIS_TITULOS = [
    "Iniciante",     # Nível 1
    "Estudante",     # Nível 2
    "Aprendiz",      # Nível 3
    "Curioso",       # Nível 4
    "Dedicado",      # Nível 5
    "Persistente",   # Nível 6
    "Focado",        # Nível 7
    "Especialista",  # Nível 8
    "Mestre",        # Nível 9
    "Veterano",      # Nível 10
    "Erudito",       # Nível 11
    "Lenda",         # Nível 12+
]

# ==============================================================================
# CONSTANTES DA REVISÃO ESPAÇADA
# ==============================================================================

# Quantidade de acertos seguidos necessários para considerar a questão dominada
ACERTOS_PARA_DOMINIO = 3

# Espaçamento em dias após cada acerto seguido (antes de dominar)
# 1º acerto seguido → revisão em 1 dia; 2º acerto seguido → revisão em 3 dias
REVISAO_DIAS_POR_ACERTO = {1: 1, 2: 3}


# ==============================================================================
# SISTEMA DE NÍVEIS E XP
# ==============================================================================


def xp_para_nivel(n):
    """
    Calcula o XP mínimo necessário para atingir o nível n.

    Fórmula: 50 * n * (n - 1)
    Exemplos:
        Nível 1: 50 * 1 * 0 = 0 XP
        Nível 2: 50 * 2 * 1 = 100 XP
        Nível 3: 50 * 3 * 2 = 300 XP
        Nível 4: 50 * 4 * 3 = 600 XP

    Args:
        n: Nível desejado

    Returns:
        int: XP mínimo para atingir o nível n
    """
    return 50 * n * (n - 1)


def nivel(xp):
    """
    Calcula o nível atual baseado no XP total do usuário.

    Percorre os níveis incrementalmente até encontrar o maior nível
    cujo XP mínimo é menor ou igual ao XP atual.

    Args:
        xp: XP total do usuário

    Returns:
        int: Nível atual (mínimo 1)
    """
    n = 1
    while xp >= xp_para_nivel(n + 1):
        n += 1
    return n


def titulo_nivel(n):
    """
    Retorna o título textual do nível.

    O título é usado na interface para dar personalização ao progresso.
    Níveis acima de 12 sempre retornam "Lenda".

    Args:
        n: Número do nível

    Returns:
        str: Título do nível (ex: "Estudante", "Mestre", "Lenda")
    """
    idx = max(0, min(int(n) - 1, len(NIVEIS_TITULOS) - 1))
    return NIVEIS_TITULOS[idx]


def nivel_info(xp):
    """
    Retorna informações completas sobre o nível atual do usuário.

    Inclui:
    - Número do nível
    - Título textual
    - XP base (mínimo para este nível)
    - XP para o próximo nível
    - XP faltando para subir
    - Progresso percentual (0-100%) entre o nível atual e o próximo

    Args:
        xp: XP total do usuário

    Returns:
        dict com informações do nível
    """
    n = nivel(xp)
    xp_base = xp_para_nivel(n)
    xp_proximo = xp_para_nivel(n + 1)
    intervalo = max(1, xp_proximo - xp_base)
    progresso = max(0, min(100, round(((xp - xp_base) / intervalo) * 100)))
    return {
        "nivel": n,
        "titulo": titulo_nivel(n),
        "xp_base": xp_base,
        "xp_proximo": xp_proximo,
        "xp_faltando": max(0, xp_proximo - xp),
        "progresso": progresso,
    }


# ==============================================================================
# CÁLCULOS DE GAMIFICAÇÃO
# ==============================================================================


def calcular_streak(historico):
    """
    Calcula a sequência (streak) de dias consecutivos de atividade.

    O streak conta quantos dias seguidos o usuário realizou alguma atividade.
    Se o usuário não tem atividade hoje, verifica se ontem teve.
    Se não teve nem hoje nem ontem, o streak é zero.

    Args:
        historico: Lista de objetos Historico do usuário (ordenados por data)

    Returns:
        int: Número de dias consecutivos com atividade
    """
    # Converte as datas do histórico para objetos date (no fuso horário do Django)
    datas = {timezone.localtime(h.data).date() if hasattr(h, "data") else h for h in historico}
    if not datas:
        return 0

    hoje = timezone.localdate()
    if hoje not in datas:
        # Verifica se ontem teve atividade (para manter streak vivo)
        ontem = hoje - timedelta(days=1)
        if ontem not in datas:
            return 0
        dia = ontem
    else:
        dia = hoje

    # Conta dias consecutivos para trás
    streak = 0
    while dia in datas:
        streak += 1
        dia -= timedelta(days=1)
    return streak


def xp_hoje(historico):
    """
    Soma todo o XP ganho pelo usuário no dia de hoje.

    Args:
        historico: Lista de objetos Historico do usuário

    Returns:
        int: Total de XP ganho hoje
    """
    hoje = timezone.localdate()
    return sum(h.xp for h in historico if timezone.localtime(h.data).date() == hoje)


def calcular_precisao(tentativas):
    """
    Calcula a taxa de acertos nos exercícios respondidos.

    Args:
        tentativas: QuerySet ou lista de objetos Tentativa

    Returns:
        dict com total de tentativas, acertos, erros e percentual de precisão
    """
    total = len(tentativas)
    if total == 0:
        return {"total": 0, "acertos": 0, "erros": 0, "precisao": 0}
    acertos = sum(1 for t in tentativas if t.acertou)
    return {
        "total": total,
        "acertos": acertos,
        "erros": total - acertos,
        "precisao": round((acertos / total) * 100),
    }


def progresso_materia(usuario, materia, feitas=None):
    """
    Calcula o progresso de conclusão de uma matéria (0-100%).

    Baseia-se na proporção de aulas concluídas em relação ao total.

    Args:
        usuario: Usuário logado
        materia: Matéria a calcular o progresso
        feitas: Total de aulas concluídas (opcional — evita nova consulta
                quando o chamador já calculou o valor em lote)

    Returns:
        int: Percentual de conclusão (0 a 100)
    """
    aulas = materia.aulas.filter(ativa=True)
    total = aulas.count()
    if total == 0:
        return 0
    if feitas is None:
        feitas = AulaConcluida.objects.filter(usuario=usuario, aula__materia=materia).count()
    return round((feitas / total) * 100)


# ==============================================================================
# SISTEMA DE CONQUISTAS
# ==============================================================================


def condicao_atendida(usuario, codigo):
    """
    Verifica se as condições para desbloquear uma conquista foram atendidas.

    Cada código de conquista tem uma condição diferente:
    - PRIMEIRA_AULA: concluiu pelo menos 1 aula
    - CINCO_AULAS: concluiu pelo menos 5 aulas
    - VINTE_AULAS: concluiu pelo menos 20 aulas
    - MATERIA_100: concluiu 100% de qualquer matéria
    - PRIMEIRA_QUESTAO: respondeu pelo menos 1 exercício
    - CINCO_QUESTOES: respondeu pelo menos 5 exercícios
    - VINTE_QUESTOES: respondeu pelo menos 20 exercícios
    - CEM_QUESTOES: respondeu pelo menos 100 exercícios
    - PRIMEIRO_ACERTO: acertou pelo menos 1 questão
    - DEZ_ACERTOS: acertou pelo menos 10 questões
    - SEM_ERRO: acertou 5 questões consecutivas
    - XP_100, XP_500, XP_1000: atingiu marcos de XP
    - NIVEL_5: atingiu nível 5
    - STREAK_3, STREAK_7: sequência de 3 ou 7 dias

    Args:
        usuario: Usuário logado
        codigo: Código da conquista a verificar

    Returns:
        bool: True se as condições foram atendidas
    """
    aulas_feitas = AulaConcluida.objects.filter(usuario=usuario).count()
    tentativas = list(Tentativa.objects.filter(usuario=usuario).order_by("data"))
    acertos = sum(1 for t in tentativas if t.acertou)
    historico = list(Historico.objects.filter(usuario=usuario).order_by("data"))

    # --- Conquistas de AULAS ---
    if codigo == "PRIMEIRA_AULA":
        return aulas_feitas >= 1
    if codigo == "CINCO_AULAS":
        return aulas_feitas >= 5
    if codigo == "VINTE_AULAS":
        return aulas_feitas >= 20

    # Conquista especial: matéria 100% concluída
    if codigo == "MATERIA_100":
        from apps.core.models import Materia
        for materia in Materia.objects.filter(ativa=True):
            total = materia.aulas.filter(ativa=True).count()
            if total == 0:
                continue
            feitas = AulaConcluida.objects.filter(usuario=usuario, aula__materia=materia).count()
            if feitas >= total:
                return True
        return False

    # --- Conquistas de EXERCÍCIOS ---
    if codigo == "PRIMEIRA_QUESTAO":
        return len(tentativas) >= 1
    if codigo == "CINCO_QUESTOES":
        return len(tentativas) >= 5
    if codigo == "VINTE_QUESTOES":
        return len(tentativas) >= 20
    if codigo == "CEM_QUESTOES":
        return len(tentativas) >= 100

    # --- Conquistas de ACERTOS ---
    if codigo == "PRIMEIRO_ACERTO":
        return acertos >= 1
    if codigo == "DEZ_ACERTOS":
        return acertos >= 10

    # Acertou 5 questões seguidas (sem erros)
    if codigo == "SEM_ERRO":
        consecutivas = 0
        for t in tentativas[-100:]:  # Verifica as últimas 100 tentativas
            consecutivas = consecutivas + 1 if t.acertou else 0
            if consecutivas >= 5:
                return True
        return False

    # --- Conquistas de XP ---
    if codigo == "XP_100":
        return usuario.xp >= 100
    if codigo == "XP_500":
        return usuario.xp >= 500
    if codigo == "XP_1000":
        return usuario.xp >= 1000

    # --- Conquistas de NÍVEL ---
    if codigo == "NIVEL_5":
        return nivel(usuario.xp) >= 5

    # --- Conquistas de STREAK ---
    if codigo == "STREAK_3":
        return calcular_streak(historico) >= 3
    if codigo == "STREAK_7":
        return calcular_streak(historico) >= 7

    # Código de conquista não reconhecido
    return False


def verificar_conquistas(usuario):
    """
    Verifica todas as conquistas e desbloqueia as cujas condições foram atendidas.

    Para cada conquista ainda não desbloqueada:
    1. Verifica se as condições foram atendidas
    2. Se sim, cria registro de desbloqueio
    3. Adiciona XP bônus da conquista ao usuário
    4. Registra no histórico

    Args:
        usuario: Usuário logado

    Returns:
        list de conquistas desbloqueadas nesta verificação
    """
    desbloqueadas = []
    for conquista in Conquista.objects.all().order_by("ordem"):
        # Pula conquistas já desbloqueadas
        if ConquistaUsuario.objects.filter(usuario=usuario, conquista=conquista).exists():
            continue
        # Verifica se as condições foram atendidas
        if not condicao_atendida(usuario, conquista.codigo):
            continue
        # Desbloqueia a conquista de forma idempotente (evita XP duplicado em corridas)
        _, criado = ConquistaUsuario.objects.get_or_create(
            usuario=usuario, conquista=conquista
        )
        if not criado:
            continue
        desbloqueadas.append(conquista)
        # Adiciona XP bônus da conquista
        if conquista.xp_recompensa > 0:
            usuario.xp += conquista.xp_recompensa
            usuario.save(update_fields=["xp"])
            registrar_historico(usuario, "CONQUISTA", f"Conquista desbloqueada: {conquista.nome}", conquista.xp_recompensa)
    return desbloqueadas


# ==============================================================================
# PROCESSAMENTO DE XP
# ==============================================================================


def conceder_bonus_nivel(usuario, nivel_antes):
    """
    Aplica bônus de XP ao usuário se ele subiu de nível.

    O bônus é aplicado para cada nível subido (pode ser mais de um
    se o XP de uma única ação for muito alto). Cada nível ganho
    concede XP_BONUS_NIVEL (configurado em settings.py, padrão: 50 XP).

    Args:
        usuario: Usuário logado
        nivel_antes: Nível do usuário antes de ganhar XP
    """
    bonus = getattr(settings, "XP_BONUS_NIVEL", 50)
    while True:
        atual = nivel(usuario.xp)
        if atual <= nivel_antes:
            break
        # Aplica o bônus e registra no histórico
        usuario.xp += bonus
        usuario.save(update_fields=["xp"])
        registrar_historico(usuario, "NIVEL", f"Você subiu para o nível {atual} ({titulo_nivel(atual)})", bonus)
        nivel_antes = atual


@transaction.atomic
def processar_ganho_xp(usuario, quantidade, tipo="", descricao=""):
    """
    Processa o ganho de XP de forma atômica e segura.

    Fluxo:
    1. Registra o nível antes do ganho
    2. Adiciona XP ao usuário
    3. Registra no histórico
    4. Verifica e aplica bônus de nível
    5. Verifica e desbloqueia conquistas
    6. Verifica novamente bônus de nível (conquistas podem dar XP)

    Usa @transaction.atomic para garantir que todas as operações
    ocorram de forma consistente (rollback em caso de erro).

    Args:
        usuario: Usuário logado
        quantidade: XP a ser adicionado
        tipo: Tipo da atividade para o histórico (ex: "AULA", "QUESTAO")
        descricao: Descrição da atividade para o histórico

    Returns:
        list de conquistas desbloqueadas durante este processamento
    """
    nivel_base = nivel(usuario.xp)

    if quantidade > 0:
        usuario.xp += quantidade
        usuario.save(update_fields=["xp"])

    if tipo and descricao:
        registrar_historico(usuario, tipo, descricao, quantidade)

    # Aplica bônus de nível se subiu
    conceder_bonus_nivel(usuario, nivel_base)

    # Verifica conquistas (que podem dar XP extra)
    desbloqueadas = verificar_conquistas(usuario)

    # Verifica novamente bônus de nível após conquistas
    conceder_bonus_nivel(usuario, nivel(usuario.xp))

    return desbloqueadas


# ==============================================================================
# SISTEMA DE REVISÃO ESPAÇADA
# ==============================================================================


def registrar_revisao(usuario, exercicio, acertou):
    """
    Agenda ou atualiza revisão espaçada para um exercício.

    Algoritmo de repetição espaçada (behavior escolhido pelo produto):
    - Se o usuário ERROU:
        - Agenda revisão para amanhã (1 dia)
        - Reseta a contagem de acertos seguidos
    - Se o usuário ACERTOU:
        - Incrementa a contagem de acertos seguidos
        - Atingiu ACERTOS_PARA_DOMINIO (3): REMOVE a revisão (dominou)
        - Senão: agenda com espaçamento progressivo (1º acerto: 1 dia; 2º: 3 dias)

    Args:
        usuario: Usuário logado
        exercicio: Exercício respondido
        acertou: Se True, o usuário acertou

    Returns:
        Revisao criada/atualizada ou None se removida (domínio)
    """
    hoje = timezone.localdate()
    revisao, criada = Revisao.objects.get_or_create(
        usuario=usuario,
        exercicio=exercicio,
        defaults={"proxima_revisao": hoje},
    )

    if acertou:
        revisao.acertos_seguidos += 1
        # 3 acertos seguidos → domina a questão → remove da rotina de revisão
        if revisao.acertos_seguidos >= ACERTOS_PARA_DOMINIO:
            revisao.delete()
            return None
        # Espaçamento progressivo: 1º acerto em 1 dia, 2º em 3 dias
        dias = REVISAO_DIAS_POR_ACERTO.get(revisao.acertos_seguidos, 3)
        revisao.proxima_revisao = hoje + timedelta(days=dias)
        revisao.save()
    else:
        revisao.acertos_seguidos = 0  # Reseta sequência de acertos
        revisao.erros += 1
        revisao.proxima_revisao = hoje + timedelta(days=1)  # Revisão amanhã
        revisao.save()

    return revisao


def questoes_para_revisao(usuario):
    """
    Retorna exercícios pendentes de revisão para o usuário.

    Busca exercícios cuja data de revisão agendada é hoje ou anterior.
    Inclui questões que foram erradas (revisão imediata) e questões
    ainda não dominadas cujo espaçamento venceu (acertos progressivos).

    Args:
        usuario: Usuário logado

    Returns:
        list de Exercicio pendentes de revisão
    """
    from apps.core.models import Exercicio

    ids = Revisao.objects.filter(
        usuario=usuario,
        proxima_revisao__lte=timezone.localdate(),
    ).values_list("exercicio_id", flat=True)
    return list(Exercicio.objects.filter(id__in=ids, ativa=True).order_by("id"))


# ==============================================================================
# FUNÇÕES AUXILIARES
# ==============================================================================


def registrar_historico(usuario, tipo, descricao="", xp=0):
    """
    Cria um registro no histórico de atividades do usuário.

    Usado para rastrear ações como concluir aulas, acertar questões,
    desbloquear conquistas e subir de nível.

    Args:
        usuario: Usuário que realizou a atividade
        tipo: Tipo da atividade (AULA, QUESTAO, CONQUISTA, NIVEL)
        descricao: Descrição legível da atividade
        xp: XP ganho nesta atividade

    Returns:
        Historico: Registro criado
    """
    return Historico.objects.create(usuario=usuario, tipo=tipo, descricao=descricao, xp=xp)
