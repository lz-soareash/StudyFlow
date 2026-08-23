"""
Serializers do app Accounts - EstudoFlow.

Responsáveis por converter os objetos do banco de dados em JSON
e incluir dados calculados de gamificação (XP, nível, streak, precisão).

- serializer_usuario: serializa dados completos do usuário para o frontend
- UserSerializer: serializer DRF genérico (usado internamente)
"""

from rest_framework import serializers

from apps.accounts.models import User
from apps.core.services import (
    calcular_precisao,
    calcular_streak,
    nivel_info,
    xp_hoje,
)


def serializer_usuario(user):
    """
    Serializa os dados do usuário com informações de gamificação.

    Calcula e inclui:
    - Dados básicos: id, nome, e-mail, nível de estudo, XP, data de criação
    - Nível atual: número do nível, título (ex: "Estudante"), XP para o próximo nível
    - Sequência (streak): dias consecutivos de atividade
    - XP ganho hoje: total de XP obtido no dia atual
    - Precisão: porcentagem de acertos nos exercícios
    - Progresso: aulas concluídas e conquistas desbloqueadas

    Args:
        user: Instância do modelo User

    Returns:
        dict com todos os dados serializados do usuário
    """
    tentativas = user.tentativas.all()
    historico = list(user.historico.all().order_by("data"))
    info = nivel_info(user.xp)

    return {
        # --- Dados básicos do perfil ---
        "id": user.id,
        "nome": user.get_full_name() or user.email,
        "email": user.email,
        "nivel": user.nivel,
        "xp": user.xp,
        "meta_diaria_xp": user.meta_diaria_xp,
        "criado_em": user.criado_em.isoformat(),
        # --- Dados de gamificação ---
        "nivel_info": {
            "nivel": info["nivel"],
            "titulo": info["titulo"],
            "xp_faltando": info["xp_faltando"],
            "progresso": info["progresso"],
            "xp_proximo": info["xp_proximo"],
        },
        "streak": calcular_streak(historico),
        "xp_hoje": xp_hoje(historico),
        "precisao": calcular_precisao(tentativas)["precisao"],
        # --- Estatísticas de progresso ---
        "aulas_concluidas": user.aulas_concluidas.count(),
        "conquistas": user.conquistas.count(),
    }


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer DRF do modelo User.

    Usado para operações padrão do DRF (listagem, criação, etc.)
    com campos básicos do usuário.
    """

    class Meta:
        model = User
        fields = ("id", "nome", "email", "nivel", "xp", "meta_diaria_xp", "criado_em")
