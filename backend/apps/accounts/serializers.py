from rest_framework import serializers

from apps.accounts.models import User
from apps.core.services import (
    calcular_precisao,
    calcular_streak,
    nivel_info,
    xp_hoje,
)


def serializer_usuario(user):
    tentativas = user.tentativas.all()
    historico = list(user.historico.all().order_by("data"))
    info = nivel_info(user.xp)
    return {
        "id": user.id,
        "nome": user.get_full_name() or user.email,
        "email": user.email,
        "nivel": user.nivel,
        "xp": user.xp,
        "meta_diaria_xp": user.meta_diaria_xp,
        "criado_em": user.criado_em.isoformat(),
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
        "aulas_concluidas": user.aulas_concluidas.count(),
        "conquistas": user.conquistas.count(),
    }


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "nome", "email", "nivel", "xp", "meta_diaria_xp", "criado_em")
