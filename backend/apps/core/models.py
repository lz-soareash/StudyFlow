from django.conf import settings
from django.db import models


class Materia(models.Model):
    nome = models.CharField("Nome", max_length=100)
    descricao = models.TextField("Descrição", blank=True)
    icone = models.CharField("Ícone", max_length=20, default="📘")
    cor = models.CharField("Cor", max_length=20, default="#7C3AED")
    dificuldade = models.CharField("Dificuldade", max_length=20, default="Médio")
    ordem = models.IntegerField(default=0)
    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ["ordem", "id"]

    def __str__(self):
        return self.nome


class Aula(models.Model):
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE, related_name="aulas")
    titulo = models.CharField("Título", max_length=150)
    descricao = models.CharField("Descrição", max_length=255, blank=True)
    conteudo = models.TextField("Conteúdo", blank=True)
    dificuldade = models.CharField("Dificuldade", max_length=20, default="Médio")
    tempo = models.IntegerField("Tempo (min)", default=15)
    xp_recompensa = models.IntegerField("XP", default=50)
    ordem = models.IntegerField(default=0)
    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ["ordem", "id"]

    def __str__(self):
        return f"{self.materia.nome} - {self.titulo}"


class Exercicio(models.Model):
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE, related_name="exercicios")
    aula = models.ForeignKey(Aula, on_delete=models.SET_NULL, null=True, blank=True, related_name="exercicios")
    pergunta = models.TextField("Pergunta")
    explicacao = models.TextField("Explicação", blank=True)
    dificuldade = models.CharField("Dificuldade", max_length=20, default="FÁCIL")
    xp_recompensa = models.IntegerField("XP", default=10)
    ordem = models.IntegerField(default=0)
    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ["ordem", "id"]

    def __str__(self):
        return f"#{self.id} {self.pergunta[:60]}"


class Alternativa(models.Model):
    exercicio = models.ForeignKey(Exercicio, on_delete=models.CASCADE, related_name="alternativas")
    texto = models.CharField("Texto", max_length=255)
    correta = models.BooleanField("Correta", default=False)
    ordem = models.IntegerField(default=0)

    class Meta:
        ordering = ["ordem", "id"]

    def __str__(self):
        return self.texto


class Conquista(models.Model):
    codigo = models.CharField("Código", max_length=50, unique=True)
    nome = models.CharField("Nome", max_length=100)
    descricao = models.CharField("Descrição", max_length=255, blank=True)
    icone = models.CharField("Ícone", max_length=50, default="bi-trophy")
    xp_recompensa = models.IntegerField("XP", default=0)
    ordem = models.IntegerField(default=0)

    class Meta:
        ordering = ["ordem", "id"]

    def __str__(self):
        return self.nome


class AulaConcluida(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="aulas_concluidas")
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name="conclusoes")
    concluida_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "aula")


class Tentativa(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tentativas")
    exercicio = models.ForeignKey(Exercicio, on_delete=models.CASCADE, related_name="tentativas")
    acertou = models.BooleanField(default=False)
    xp_ganho = models.IntegerField(default=0)
    data = models.DateTimeField(auto_now_add=True)


class Favorito(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favoritos")
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name="favoritos")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "aula")


class Anotacao(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="anotacoes")
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name="anotacoes")
    texto = models.TextField(blank=True)
    atualizada_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("usuario", "aula")


class Revisao(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="revisoes")
    exercicio = models.ForeignKey(Exercicio, on_delete=models.CASCADE, related_name="revisoes")
    proxima_revisao = models.DateField()
    erros = models.IntegerField(default=0)
    acertos_seguidos = models.IntegerField(default=0)

    class Meta:
        unique_together = ("usuario", "exercicio")


class ConquistaUsuario(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conquistas")
    conquista = models.ForeignKey(Conquista, on_delete=models.CASCADE, related_name="usuarios")
    desbloqueada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "conquista")


class Historico(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="historico")
    tipo = models.CharField("Tipo", max_length=20)
    descricao = models.CharField("Descrição", max_length=255, blank=True)
    xp = models.IntegerField(default=0)
    data = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["data"]
