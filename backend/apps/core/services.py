from datetime import date, timedelta

from django.conf import settings
from django.db import transaction

from apps.core.models import (
    AulaConcluida,
    Conquista,
    ConquistaUsuario,
    Historico,
    Revisao,
    Tentativa,
)

NIVEIS_TITULOS = [
    "Iniciante",
    "Estudante",
    "Aprendiz",
    "Curioso",
    "Dedicado",
    "Persistente",
    "Focado",
    "Especialista",
    "Mestre",
    "Veterano",
    "Erudito",
    "Lenda",
]


def xp_para_nivel(n):
    return 50 * n * (n - 1)


def nivel(xp):
    n = 1
    while xp >= xp_para_nivel(n + 1):
        n += 1
    return n


def titulo_nivel(n):
    idx = max(0, min(int(n) - 1, len(NIVEIS_TITULOS) - 1))
    return NIVEIS_TITULOS[idx]


def nivel_info(xp):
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


def calcular_streak(historico):
    datas = {h.data.astimezone().date() if hasattr(h, "data") else h for h in historico}
    if not datas:
        return 0
    hoje = date.today()
    if hoje not in datas:
        ontem = hoje - timedelta(days=1)
        if ontem not in datas:
            return 0
        dia = ontem
    else:
        dia = hoje
    streak = 0
    while dia in datas:
        streak += 1
        dia -= timedelta(days=1)
    return streak


def xp_hoje(historico):
    hoje = date.today()
    return sum(h.xp for h in historico if h.data.astimezone().date() == hoje)


def calcular_precisao(tentativas):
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


def progresso_materia(usuario, materia):
    aulas = materia.aulas.filter(ativa=True)
    total = aulas.count()
    if total == 0:
        return 0
    feitas = AulaConcluida.objects.filter(usuario=usuario, aula__materia=materia).count()
    return round((feitas / total) * 100)


def condicao_atendida(usuario, codigo):
    aulas_feitas = AulaConcluida.objects.filter(usuario=usuario).count()
    tentativas = list(Tentativa.objects.filter(usuario=usuario).order_by("data"))
    acertos = sum(1 for t in tentativas if t.acertou)
    historico = list(Historico.objects.filter(usuario=usuario).order_by("data"))

    if codigo == "PRIMEIRA_AULA":
        return aulas_feitas >= 1
    if codigo == "CINCO_AULAS":
        return aulas_feitas >= 5
    if codigo == "VINTE_AULAS":
        return aulas_feitas >= 20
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
    if codigo == "PRIMEIRA_QUESTAO":
        return len(tentativas) >= 1
    if codigo == "CINCO_QUESTOES":
        return len(tentativas) >= 5
    if codigo == "VINTE_QUESTOES":
        return len(tentativas) >= 20
    if codigo == "CEM_QUESTOES":
        return len(tentativas) >= 100
    if codigo == "PRIMEIRO_ACERTO":
        return acertos >= 1
    if codigo == "DEZ_ACERTOS":
        return acertos >= 10
    if codigo == "SEM_ERRO":
        consecutivas = 0
        for t in tentativas[-100:]:
            consecutivas = consecutivas + 1 if t.acertou else 0
            if consecutivas >= 5:
                return True
        return False
    if codigo == "XP_100":
        return usuario.xp >= 100
    if codigo == "XP_500":
        return usuario.xp >= 500
    if codigo == "XP_1000":
        return usuario.xp >= 1000
    if codigo == "NIVEL_5":
        return nivel(usuario.xp) >= 5
    if codigo == "STREAK_3":
        return calcular_streak(historico) >= 3
    if codigo == "STREAK_7":
        return calcular_streak(historico) >= 7
    return False


def registrar_historico(usuario, tipo, descricao="", xp=0):
    return Historico.objects.create(usuario=usuario, tipo=tipo, descricao=descricao, xp=xp)


def verificar_conquistas(usuario):
    desbloqueadas = []
    for conquista in Conquista.objects.all().order_by("ordem"):
        if ConquistaUsuario.objects.filter(usuario=usuario, conquista=conquista).exists():
            continue
        if not condicao_atendida(usuario, conquista.codigo):
            continue
        ConquistaUsuario.objects.create(usuario=usuario, conquista=conquista)
        desbloqueadas.append(conquista)
        if conquista.xp_recompensa > 0:
            usuario.xp += conquista.xp_recompensa
            usuario.save(update_fields=["xp"])
            registrar_historico(usuario, "CONQUISTA", f"Conquista desbloqueada: {conquista.nome}", conquista.xp_recompensa)
    return desbloqueadas


def conceder_bonus_nivel(usuario, nivel_antes):
    bonus = getattr(settings, "XP_BONUS_NIVEL", 50)
    while True:
        atual = nivel(usuario.xp)
        if atual <= nivel_antes:
            break
        usuario.xp += bonus
        usuario.save(update_fields=["xp"])
        registrar_historico(usuario, "NIVEL", f"Você subiu para o nível {atual} ({titulo_nivel(atual)})", bonus)
        nivel_antes = atual


@transaction.atomic
def processar_ganho_xp(usuario, quantidade, tipo="", descricao=""):
    nivel_base = nivel(usuario.xp)

    if quantidade > 0:
        usuario.xp += quantidade
        usuario.save(update_fields=["xp"])

    if tipo and descricao:
        registrar_historico(usuario, tipo, descricao, quantidade)

    conceder_bonus_nivel(usuario, nivel_base)

    desbloqueadas = verificar_conquistas(usuario)

    conceder_bonus_nivel(usuario, nivel(usuario.xp))

    return desbloqueadas


def registrar_revisao(usuario, exercicio, acertou):
    revisao, criada = Revisao.objects.get_or_create(
        usuario=usuario,
        exercicio=exercicio,
        defaults={"proxima_revisao": date.today()},
    )

    if acertou:
        revisao.acertos_seguidos += 1
        if not criada and revisao.acertos_seguidos >= 2:
            revisao.delete()
            return None
        dias = 1 if criada else 3
        revisao.proxima_revisao = date.today() + timedelta(days=dias)
        revisao.save()
    else:
        revisao.erros += 1
        revisao.acertos_seguidos = 0
        revisao.proxima_revisao = date.today() + timedelta(days=1)
        revisao.save()

    return revisao


def questoes_para_revisao(usuario):
    from apps.core.models import Exercicio

    ids = Revisao.objects.filter(
        usuario=usuario,
        proxima_revisao__lte=date.today(),
    ).values_list("exercicio_id", flat=True)
    return list(Exercicio.objects.filter(id__in=ids, ativa=True).order_by("id"))
