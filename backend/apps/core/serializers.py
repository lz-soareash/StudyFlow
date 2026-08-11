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


def _aula_basica(aula, user):
    concluida = AulaConcluida.objects.filter(usuario=user, aula=aula).exists()
    favoritada = Favorito.objects.filter(usuario=user, aula=aula).exists()
    anotacao = Anotacao.objects.filter(usuario=user, aula=aula).first()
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
        "anotacao": anotacao.texto if anotacao else "",
    }


def serializer_materia(materia, user):
    return {
        "id": materia.id,
        "nome": materia.nome,
        "descricao": materia.descricao,
        "icone": materia.icone,
        "cor": materia.cor,
        "dificuldade": materia.dificuldade,
        "aulas": materia.aulas.filter(ativa=True).count(),
        "exercicios": materia.exercicios.filter(ativa=True).count(),
        "progresso": progresso_materia(user, materia),
    }


def serializer_materia_detalhe(materia, user):
    data = serializer_materia(materia, user)
    aulas = list(materia.aulas.filter(ativa=True).order_by("ordem", "id"))
    concluidas = set(
        AulaConcluida.objects.filter(usuario=user, aula__materia=materia).values_list("aula_id", flat=True)
    )
    proxima_nao_concluida = next((a for a in aulas if a.id not in concluidas), None)
    data["aulas"] = [
        {
            **_aula_basica(aula, user),
            "atual": aula.id not in concluidas and aula.id == (proxima_nao_concluida.id if proxima_nao_concluida else None),
        }
        for aula in aulas
    ]
    return data


def serializer_aula(aula, user):
    data = _aula_basica(aula, user)
    data["materia_nome"] = aula.materia.nome
    data["materia_cor"] = aula.materia.cor
    data["conteudo"] = aula.conteudo
    data["exercicios"] = aula.exercicios.filter(ativa=True).count()
    return data


def serializer_exercicio(exercicio):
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


def serializer_conquista(conquista, user):
    desbloqueada = ConquistaUsuario.objects.filter(usuario=user, conquista=conquista).exists()
    return {
        "codigo": conquista.codigo,
        "nome": conquista.nome,
        "descricao": conquista.descricao,
        "icone": conquista.icone,
        "xp_recompensa": conquista.xp_recompensa,
        "desbloqueada": desbloqueada,
    }
