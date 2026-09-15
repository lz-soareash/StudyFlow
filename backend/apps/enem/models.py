"""
Modelos de dados do app Enem - EstudoFlow.

Registra as tentativas do usuário nas questões do ENEM vindas da API
pública (api.enem.dev), permitindo:
- Rastrear acertos/erros e precisão do usuário nas questões do ENEM
- Garantir que cada questão só conte uma vez (UniqueConstraint)
- Distribuir XP por acerto e destravar conquistas

Como as questões do ENEM NÃO são armazenadas no banco (vêm da API
externa), este modelo guarda apenas um registro mínimo da tentativa,
suficiente para estatísticas e para evitar XP duplicado.
"""

from django.conf import settings
from django.db import models


class TentativaEnem(models.Model):
    """
    Registra uma tentativa de resposta a uma questão do ENEM.

    Attributes:
        usuario: Usuário que respondeu (FK)
        ano: Ano da prova (ex: 2023)
        indice: Índice da questão dentro da prova (ex: 136)
        disciplina: Disciplina da questão (ex: matematica, linguagens)
        alternativa: Letra da alternativa escolhida (A, B, C, D ou E)
        acertou: Se True, o usuário acertou a questão
        xp_ganho: XP ganho nesta tentativa (0 se errou)
        data: Data/hora da tentativa (auto)

    Constraints:
        Um usuário só pode responder cada questão (ano + índice) uma vez.
    """

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tentativas_enem",
    )
    ano = models.IntegerField("Ano")
    indice = models.IntegerField("Índice da questão")
    disciplina = models.CharField("Disciplina", max_length=50, blank=True, default="")
    alternativa = models.CharField("Alternativa", max_length=1, blank=True, default="")
    acertou = models.BooleanField("Acertou", default=False)
    xp_ganho = models.IntegerField("XP", default=0)
    data = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data"]
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "ano", "indice"],
                name="uniq_tentativa_enem_usuario_questao",
            )
        ]

    def __str__(self):
        return (
            f"{self.usuario.email} · ENEM {self.ano} q{self.indice} · "
            f"{'acertou' if self.acertou else 'errou'}"
        )