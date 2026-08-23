"""
Dados de demonstração do app Core - EstudoFlow.

Este módulo cria um usuário de exemplo (Ana Demo) com dados pré-populados
para que novos usuários possam explorar o aplicativo sem criar uma conta.

O usuário demo inclui:
- 7 aulas concluídas ao longo de 3 dias
- 12 tentativas de exercícios (10 acertos, 2 erros)
- 11 registros de histórico
- 3 aulas favoritadas
- 2 anotações
- 3 exercícios agendados para revisão
- 7 conquistas desbloqueadas
"""

from datetime import date, timedelta

from django.db import transaction

from apps.accounts.models import User
from apps.core.models import (
    Anotacao,
    Aula,
    AulaConcluida,
    Conquista,
    ConquistaUsuario,
    Favorito,
    Historico,
    Revisao,
    Tentativa,
)

# E-mail do usuário de demonstração
DEMO_EMAIL = "demo@studyflow.com"


# ==============================================================================
# FUNÇÕES AUXILIARES
# ==============================================================================


def _dia_atras(dias):
    """
    Retorna a data de 'dias' dias atrás a partir de hoje.

    Usada para simular atividades ao longo dos últimos dias.

    Args:
        dias: Número de dias para subtrair da data atual

    Returns:
        date: Data calculada
    """
    return date.today() - timedelta(days=dias)


# ==============================================================================
# CRIAÇÃO DO USUÁRIO DEMO
# ==============================================================================


@transaction.atomic
def criar_usuario_demo():
    """
    Cria ou retorna o usuário de demonstração.

    Se o usuário demo já existir (pelo e-mail), retorna o existente.
    Caso contrário, cria um novo com todos os dados de exemplo.

    Usado pelo endpoint /api/auth/demo/ para login rápido.

    Returns:
        User: Usuário demo (criado ou existente)
    """
    user = User.objects.filter(email=DEMO_EMAIL).first()
    if not user:
        user = User.objects.create_user(
            email=DEMO_EMAIL,
            password="demo12345",
            first_name="Ana",
            last_name="Demo",
            nivel="Ensino Médio",
            xp=320,
            meta_diaria_xp=75,
        )
        _popular_demo(user)
    return user


# ==============================================================================
# POPULAÇÃO DOS DADOS DE DEMONSTRAÇÃO
# ==============================================================================


def _popular_demo(user):
    """
    Popula o banco de dados com atividades de exemplo para o usuário demo.

    Cria registros de:
    1. Aulas concluídas (7 aulas ao longo de 3 dias)
    2. Tentativas de exercícios (12 tentativas com mix de acertos/erros)
    3. Histórico de atividades (11 registros variados)
    4. Favoritos (3 aulas)
    5. Anotações (2 aulas com notas)
    6. Revisões agendadas (3 exercícios para revisar)
    7. Conquistas desbloqueadas (7 conquistas)

    Args:
        user: Usuário demo recém-criado
    """
    aulas = list(Aula.objects.filter(ativa=True).order_by("id"))
    por_id = {aula.id: aula for aula in aulas}

    # --- 1. AULAS CONCLUÍDAS ---
    concluidas = [
        (101, _dia_atras(3)),  # Operações Básicas (Matemática)
        (102, _dia_atras(2)),  # Frações (Matemática)
        (201, _dia_atras(2)),  # Classes Gramaticais (Português)
        (202, _dia_atras(1)),  # Interpretação de Texto (Português)
        (301, _dia_atras(1)),  # Era dos Descobrimentos (História)
        (401, _dia_atras(1)),  # Geografia Física (Geografia)
        (501, _dia_atras(0)),  # Citologia (Biologia)
    ]
    for aula_id, dia in concluidas:
        aula = por_id.get(aula_id)
        if not aula:
            continue
        AulaConcluida.objects.update_or_create(
            usuario=user, aula=aula, defaults={"concluida_em": dia}
        )

    # --- 2. TENTATIVAS DE EXERCÍCIOS ---
    # Formato: (exercicio_id, acertou, xp_ganho, dias_atras)
    tentativas = [
        (1, True, 10, 2),
        (2, True, 10, 2),
        (3, False, 0, 2),
        (4, True, 15, 1),
        (5, True, 15, 1),
        (6, False, 0, 1),
        (7, True, 10, 1),
        (8, True, 10, 0),
        (9, True, 10, 0),
        (10, True, 10, 0),
        (11, True, 10, 0),
        (12, True, 15, 0),
    ]
    from apps.core.models import Exercicio

    for exercicio_id, acertou, xp, dias in tentativas:
        exercicio = Exercicio.objects.filter(id=exercicio_id).first()
        if not exercicio:
            continue
        Tentativa.objects.create(
            usuario=user,
            exercicio=exercicio,
            acertou=acertou,
            xp_ganho=xp,
            data=_dia_atras(dias),
        )

    # --- 3. HISTÓRICO DE ATIVIDADES ---
    # Formato: (dias_atras, descrição, XP ganho)
    registros = [
        (3, "Aula concluída: Operações Básicas", 50),
        (2, "Aula concluída: Frações", 60),
        (3, "Conquista desbloqueada: Primeiro passo", 20),
        (2, "Aula concluída: Classes Gramaticais", 50),
        (1, "Conquista desbloqueada: Ritmo de estudo", 30),
        (1, "Aula concluída: Sintaxe e Concordância", 60),
        (1, "Aula concluída: Independência do Brasil", 50),
        (1, "Aula concluída: Geografia Física", 50),
        (0, "Conquista desbloqueada: Dez acertos", 40),
        (0, "Acertou uma questão de Matemática", 15),
        (0, "Aula concluída: Introdução à Biologia", 50),
    ]
    for dias, descricao, xp in registros:
        Historico.objects.create(
            usuario=user,
            tipo="AULA" if descricao.startswith("Aula") else "CONQUISTA",
            descricao=descricao,
            xp=xp,
            data=_dia_atras(dias),
        )

    # --- 4. FAVORITOS ---
    for aula_id in (202, 501, 801):
        aula = por_id.get(aula_id)
        if aula:
            Favorito.objects.get_or_create(usuario=user, aula=aula)

    # --- 5. ANOTAÇÕES ---
    anotacoes = {
        101: "Lembrar da regra: o que fizer de um lado, faça do outro!",
        501: "Célula = unidade básica da vida.",
    }
    for aula_id, texto in anotacoes.items():
        aula = por_id.get(aula_id)
        if aula:
            Anotacao.objects.get_or_create(usuario=user, aula=aula, defaults={"texto": texto})

    # --- 6. REVISÕES AGENDADAS ---
    revisoes = [
        (3, _dia_atras(0), 1, 0),
        (6, _dia_atras(0), 1, 0),
        (12, _dia_atras(2), 1, 0),
    ]
    for exercicio_id, dia, erros, seguidos in revisoes:
        exercicio = Exercicio.objects.filter(id=exercicio_id).first()
        if not exercicio:
            continue
        Revisao.objects.get_or_create(
            usuario=user,
            exercicio=exercicio,
            defaults={
                "proxima_revisao": dia,
                "erros": erros,
                "acertos_seguidos": seguidos,
            },
        )

    # --- 7. CONQUISTAS DESBLOQUEADAS ---
    codigos = [
        "PRIMEIRA_AULA",
        "CINCO_AULAS",
        "PRIMEIRA_QUESTAO",
        "CINCO_QUESTOES",
        "PRIMEIRO_ACERTO",
        "DEZ_ACERTOS",
        "XP_100",
    ]
    for codigo in codigos:
        conquista = Conquista.objects.filter(codigo=codigo).first()
        if conquista:
            ConquistaUsuario.objects.get_or_create(usuario=user, conquista=conquista)
