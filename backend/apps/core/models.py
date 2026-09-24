"""
Modelos de dados do app Core - EstudoFlow.

Este módulo contém todos os modelos do banco de dados que representam
a estrutura educacional e de gamificação do aplicativo.

MODELOS EDUCACIONAIS:
- Materia: disciplina de estudo (ex: Matemática, Português)
- Aula: aula dentro de uma matéria, com conteúdo textual
- Exercicio: questão de múltipla escolha vinculada a uma matéria/aula
- Alternativa: alternativa de resposta para um exercício

MODELOS DE USUÁRIO (relacionados ao progresso):
- AulaConcluida: registro de que o usuário concluiu uma aula
- Tentativa: registro de uma tentativa de resposta a exercício
- Favorito: aula marcada como favorita pelo usuário
- Anotacao: anotação pessoal do usuário em uma aula

MODELOS DE GAMIFICAÇÃO:
- Conquista: definição de uma conquista desbloqueável
- ConquistaUsuario: registro de conquista desbloqueada por um usuário
- Revisao: agendamento de revisão espaçada de exercícios a dominar
- Historico: log de atividades do usuário (aulas, questões, conquistas)
"""

from django.conf import settings
from django.db import models


# ==============================================================================
# MODELOS EDUCACIONAIS
# ==============================================================================


class Materia(models.Model):
    """
    Representa uma disciplina de estudo (ex: Matemática, História).

    Cada matéria contém várias aulas e exercícios, e pode pertencer
    a um nível de ensino (Ensino Fundamental ou Ensino Médio).

    Attributes:
        nome: Nome da matéria (ex: "Matemática")
        descricao: Descrição curta sobre o conteúdo abordado
        icone: Emoji representativo da matéria (ex: "📐")
        cor: Cor hexadecimal para a interface (ex: "#7C3AED")
        dificuldade: Nível de dificuldade geral (Fácil, Médio, Difícil)
        nivel: Nível de ensino (Ensino Fundamental, Ensino Médio)
        ordem: Ordem de exibição na listagem
        ativa: Se True, a matéria aparece para os usuários
    """
    nome = models.CharField("Nome", max_length=100)
    descricao = models.TextField("Descrição", blank=True)
    icone = models.CharField("Ícone", max_length=20, default="📘")
    cor = models.CharField("Cor", max_length=20, default="#7C3AED")
    dificuldade = models.CharField("Dificuldade", max_length=20, default="Médio")
    nivel = models.CharField("Nível de ensino", max_length=30, default="Ensino Médio")
    ordem = models.IntegerField(default=0)
    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ["ordem", "id"]

    def __str__(self):
        return self.nome


class Aula(models.Model):
    """
    Representa uma aula dentro de uma matéria.

    Contém o conteúdo textual completo da aula, tempo estimado
    de estudo e XP (pontos de experiência) que o usuário ganha ao concluir.

    Attributes:
        materia: Matéria à qual esta aula pertence (FK)
        titulo: Título da aula (ex: "Equação do Primeiro Grau")
        descricao: Breve descrição do conteúdo
        conteudo: Texto completo da aula (pode conter \n para parágrafos)
        dificuldade: Nível de dificuldade desta aula específica
        tempo: Tempo estimado de estudo em minutos
        xp_recompensa: Quantidade de XP ganho ao concluir
        ordem: Ordem de exibição dentro da matéria
        ativa: Se True, a aula aparece para os usuários
    """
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
    """
    Representa uma questão de múltipla escolha.

    Pode estar vinculada a uma matéria e opcionalmente a uma aula específica.
    Cada exercício possui várias alternativas (múltipla escolha).

    Attributes:
        materia: Matéria à qual o exercício pertence (FK)
        aula: Aula vinculada (opcional, pode ser nula)
        pergunta: Texto da pergunta
        explicacao: Explicação exibida após o usuário responder
        dificuldade: Nível de dificuldade (Fácil, Médio, Difícil)
        xp_recompensa: XP ganho ao acertar
        ordem: Ordem de exibição
        ativa: Se True, o exercício aparece para os usuários
    """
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
    """
    Representa uma alternativa de resposta para um exercício.

    Cada exercício possui 4 alternativas, sendo apenas uma correta.

    Attributes:
        exercicio: Exercício ao qual esta alternativa pertence (FK)
        texto: Texto da alternativa exibido ao usuário
        correta: Se True, esta é a resposta correta
        ordem: Ordem de exibição das alternativas
    """
    exercicio = models.ForeignKey(Exercicio, on_delete=models.CASCADE, related_name="alternativas")
    texto = models.CharField("Texto", max_length=255)
    correta = models.BooleanField("Correta", default=False)
    ordem = models.IntegerField(default=0)

    class Meta:
        ordering = ["ordem", "id"]

    def __str__(self):
        return self.texto


# ==============================================================================
# MODELOS DE GAMIFICAÇÃO - CONQUISTAS
# ==============================================================================


class Conquista(models.Model):
    """
    Define uma conquista desbloqueável no sistema de gamificação.

    Cada conquista tem um código único que define a condição para
    ser desbloqueada (verificado em services.condicao_atendida).

    Attributes:
        codigo: Código único da conquista (ex: "PRIMEIRA_AULA", "STREAK_7")
        nome: Nome exibido ao usuário (ex: "Primeiro Passo")
        descricao: Descrição do que o usuário precisa fazer
        icone: Classe de ícone Bootstrap Icons (ex: "bi-trophy")
        xp_recompensa: XP bônus ao desbloquear
        ordem: Ordem de exibição
    """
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


# ==============================================================================
# MODELOS DE PROGRESSO DO USUÁRIO
# ==============================================================================


class AulaConcluida(models.Model):
    """
    Registra que um usuário concluiu uma aula.

    Criado quando o usuário clica em "Marcar como concluída".
    Usado para calcular progresso,XP e desbloquear conquistas.

    Attributes:
        usuario: Usuário que concluiu (FK)
        aula: Aula concluída (FK)
        concluida_em: Data/hora da conclusão (auto)
    """
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="aulas_concluidas")
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name="conclusoes")
    concluida_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "aula")  # Um usuário só pode concluir uma aula uma vez


class Tentativa(models.Model):
    """
    Registra uma tentativa de resposta a exercício.

    Cada vez que o usuário responde uma questão, um registro é criado.
    Usado para calcular precisão, gerar revisões e verificar conquistas.

    Attributes:
        usuario: Usuário que respondeu (FK)
        exercicio: Exercício respondido (FK)
        acertou: Se True, o usuário acertou a questão
        xp_ganho: XP ganho nesta tentativa (0 se errou)
        data: Data/hora da tentativa (auto)
    """
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tentativas")
    exercicio = models.ForeignKey(Exercicio, on_delete=models.CASCADE, related_name="tentativas")
    acertou = models.BooleanField(default=False)
    xp_ganho = models.IntegerField(default=0)
    data = models.DateTimeField(auto_now_add=True)


class Favorito(models.Model):
    """
    Registra que um usuário favoritou uma aula.

    Permite ao usuário salvar aulas para estudar depois.

    Attributes:
        usuario: Usuário que favoritou (FK)
        aula: Aula favoritada (FK)
        criado_em: Data/hora do favorito (auto)
    """
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favoritos")
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name="favoritos")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "aula")  # Um usuário só pode favoritar uma aula uma vez


class Anotacao(models.Model):
    """
    Armazena anotações pessoais do usuário em uma aula.

    Cada aula pode ter apenas uma anotação por usuário,
    que é atualizada (não duplicada) a cada salvamento.

    Attributes:
        usuario: Usuário dono da anotação (FK)
        aula: Aula da anotação (FK)
        texto: Conteúdo da anotação
        atualizada_em: Data/hora da última atualização (auto)
    """
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="anotacoes")
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name="anotacoes")
    texto = models.TextField(blank=True)
    atualizada_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("usuario", "aula")


# ==============================================================================
# MODELOS DE REVISÃO ESPAÇADA
# ==============================================================================


class Revisao(models.Model):
    """
    Agenda revisão espaçada para exercícios ainda não dominados.

    Implementa o algoritmo de repetição espaçada (Spaced Repetition):
    - Se o usuário errar: agenda revisão para amanhã
    - Se acertar: espaça progressivamente (1º acerto: 1 dia; 2º: 3 dias)
    - Se acertar 3 vezes seguidas: remove da revisão (dominou o conteúdo)

    Attributes:
        usuario: Usuário para quem a revisão está agendada (FK)
        exercicio: Exercício que precisa de revisão (FK)
        proxima_revisao: Data em que o exercício deve ser revisado
        erros: Número total de erros nesta questão
        acertos_seguidos: Número de acertos consecutivos (remove ao atingir 3)
    """
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="revisoes")
    exercicio = models.ForeignKey(Exercicio, on_delete=models.CASCADE, related_name="revisoes")
    proxima_revisao = models.DateField()
    erros = models.IntegerField(default=0)
    acertos_seguidos = models.IntegerField(default=0)

    class Meta:
        unique_together = ("usuario", "exercicio")


# ==============================================================================
# MODELO DE HISTÓRICO DE ATIVIDADES
# ==============================================================================


class Historico(models.Model):
    """
    Registra todas as atividades do usuário no sistema.

    Cada ação significativa (concluir aula, acertar questão, desbloquear conquista)
    gera um registro no histórico. Usado para:
    - Exibir feed de atividades no perfil
    - Calcular streak (dias consecutivos)
    - Calcular XP ganho hoje

    Attributes:
        usuario: Usuário que realizou a atividade (FK)
        tipo: Tipo da atividade (AULA, QUESTAO, CONQUISTA, NIVEL)
        descricao: Descrição legível da atividade
        xp: XP ganho nesta atividade
        data: Data/hora da atividade (auto)
    """
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="historico")
    tipo = models.CharField("Tipo", max_length=20)
    descricao = models.CharField("Descrição", max_length=255, blank=True)
    xp = models.IntegerField(default=0)
    data = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["data"]


# ==============================================================================
# MODELO DE CONQUISTA DO USUÁRIO
# ==============================================================================


class ConquistaUsuario(models.Model):
    """
    Registra uma conquista desbloqueada por um usuário.

    Criado quando as condições de uma conquista são atendidas.
    Usado para evitar desbloqueio duplicado e exibir conquistas no perfil.

    Attributes:
        usuario: Usuário que desbloqueou a conquista (FK)
        conquista: Conquista desbloqueada (FK)
        desbloqueada_em: Data/hora do desbloqueio (auto)
    """
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conquistas")
    conquista = models.ForeignKey(Conquista, on_delete=models.CASCADE, related_name="usuarios")
    desbloqueada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "conquista")
