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


def _lista_conquistas(user):
    return [serializer_conquista(c, user) for c in Conquista.objects.all().order_by("ordem", "id")]


@api_view(["GET"])
def dashboard_view(request):
    user = request.user
    historico = list(Historico.objects.filter(usuario=user).order_by("data"))
    info = nivel_info(user.xp)

    revisoes_pendentes = len(questoes_para_revisao(user))

    return Response({
        "usuario": {
            "nome": user.get_full_name() or user.email,
            "xp": user.xp,
            "meta_diaria_xp": user.meta_diaria_xp,
            "nivel_info": info,
            "streak": calcular_streak(historico),
            "xp_hoje": xp_hoje(historico),
            "precisao": calcular_precisao(user.tentativas.all()),
            "aulas_concluidas": user.aulas_concluidas.count(),
        },
        "materias": [serializer_materia(m, user) for m in Materia.objects.filter(ativa=True).order_by("ordem", "id")[:6]],
        "revisoes_pendentes": revisoes_pendentes,
        "conquistas_recentes": [c for c in _lista_conquistas(user) if c["desbloqueada"]][:3],
    })


@api_view(["GET"])
def materias_view(request):
    return Response([
        serializer_materia(m, request.user)
        for m in Materia.objects.filter(ativa=True).order_by("ordem", "id")
    ])


@api_view(["GET"])
def materia_detalhe_view(request, materia_id):
    materia = Materia.objects.filter(id=materia_id, ativa=True).first()
    if not materia:
        return Response({"detail": "Matéria não encontrada."}, status=status.HTTP_404_NOT_FOUND)
    return Response(serializer_materia_detalhe(materia, request.user))


@api_view(["GET"])
def aula_detalhe_view(request, aula_id):
    aula = Aula.objects.filter(id=aula_id, ativa=True).select_related("materia").first()
    if not aula:
        return Response({"detail": "Aula não encontrada."}, status=status.HTTP_404_NOT_FOUND)
    return Response(serializer_aula(aula, request.user))


@api_view(["POST"])
def aula_concluir_view(request, aula_id):
    user = request.user
    aula = Aula.objects.filter(id=aula_id, ativa=True).first()
    if not aula:
        return Response({"detail": "Aula não encontrada."}, status=status.HTTP_404_NOT_FOUND)

    if AulaConcluida.objects.filter(usuario=user, aula=aula).exists():
        return Response({"ja_concluida": True, "xp_ganho": 0, "desbloqueadas": []})

    AulaConcluida.objects.create(usuario=user, aula=aula)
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
    user = request.user
    aula = Aula.objects.filter(id=aula_id).first()
    if not aula:
        return Response({"detail": "Aula não encontrada."}, status=status.HTTP_404_NOT_FOUND)
    favorito, criado = Favorito.objects.get_or_create(usuario=user, aula=aula)
    if not criado:
        favorito.delete()
    return Response({"favoritada": criado})


@api_view(["POST"])
def aula_anotacao_view(request, aula_id):
    user = request.user
    aula = Aula.objects.filter(id=aula_id).first()
    if not aula:
        return Response({"detail": "Aula não encontrada."}, status=status.HTTP_404_NOT_FOUND)
    texto = request.data.get("texto", "")
    anotacao, _ = Anotacao.objects.update_or_create(
        usuario=user, aula=aula, defaults={"texto": texto}
    )
    return Response({"texto": anotacao.texto})


@api_view(["GET"])
def exercicios_view(request):
    user = request.user
    aula_id = request.query_params.get("aula")
    queryset = user.tentativas.values_list("exercicio_id", flat=True)
    exercicios = []
    for e in _exercicios_do_banco():
        if aula_id and str(e.aula_id) != str(aula_id):
            continue
        item = serializer_exercicio(e)
        item["respondido_antes"] = e.id in queryset
        exercicios.append(item)
    return Response(exercicios)


def _exercicios_do_banco():
    from apps.core.models import Exercicio

    return Exercicio.objects.filter(ativa=True).order_by("ordem", "id").prefetch_related("alternativas")


@api_view(["POST"])
def exercicio_responder_view(request, exercicio_id):
    user = request.user
    from apps.core.models import Exercicio

    exercicio = Exercicio.objects.filter(id=exercicio_id, ativa=True).prefetch_related("alternativas").first()
    if not exercicio:
        return Response({"detail": "Exercício não encontrado."}, status=status.HTTP_404_NOT_FOUND)

    alternativas = list(exercicio.alternativas.all())
    try:
        alternativa_index = int(request.data.get("alternativa_index"))
    except (TypeError, ValueError):
        return Response({"detail": "alternativa_index obrigatório."}, status=status.HTTP_400_BAD_REQUEST)

    if alternativa_index < 0 or alternativa_index >= len(alternativas):
        return Response({"detail": "Alternativa inválida."}, status=status.HTTP_400_BAD_REQUEST)

    alternativa = alternativas[alternativa_index]
    acertou = alternativa.correta
    xp_ganho = exercicio.xp_recompensa if acertou else 0

    Tentativa.objects.create(
        usuario=user,
        exercicio=exercicio,
        acertou=acertou,
        xp_ganho=xp_ganho,
    )

    registrar_revisao(user, exercicio, acertou)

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


@api_view(["GET"])
def revisoes_view(request):
    user = request.user
    return Response([serializer_exercicio(e) for e in questoes_para_revisao(user)])


@api_view(["GET"])
def conquistas_view(request):
    return Response(_lista_conquistas(request.user))


@api_view(["GET"])
def favoritos_view(request):
    user = request.user
    aulas = Aula.objects.filter(favoritos__usuario=user, ativa=True).select_related("materia").order_by("id")
    return Response([serializer_aula(a, user) for a in aulas])


@api_view(["GET", "PUT"])
def perfil_view(request):
    user = request.user
    if request.method == "PUT":
        meta = request.data.get("meta_diaria_xp")
        if meta and int(meta) > 0:
            user.meta_diaria_xp = int(meta)
            user.save(update_fields=["meta_diaria_xp"])

    historico = list(Historico.objects.filter(usuario=user).order_by("-data"))
    materias = [serializer_materia(m, user) for m in Materia.objects.filter(ativa=True).order_by("ordem", "id")]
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
            "precisao": calcular_precisao(user.tentativas.all()),
        },
        "materias": materias,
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
