"""
Modelos de dados do app Curriculum - StudyFlow.

Este módulo contém a estrutura do "Curriculum Engine", a camada que
representa os currículos educacionais usados pelo StudyFlow.

O princípio fundamental (ver docs/CURRICULUM_ENGINE.md):
    CURRÍCULO        ≠        CONTEÚDO GERADO PELA IA

O currículo vem de fontes oficiais ou dados curados (BNCC, currículos de
redes, matrizes de instituições). A estrutura curricular NÃO é inventada
pelo sistema — ela é importada, versionada e rastreada (source).

HIERARQUIA GENÉRICA (Fundamental, Médio e Superior usam a mesma base):

    EducationLevel (Ensino Fundamental / Médio / Superior)
        └── Curriculum (versão da estrutura, com fonte e vigência)
              ├── AcademicStage (ano/série ou semestre/período)
              └── SubjectArea (área do conhecimento)
              CurriculumSubject (matéria/disciplina/componente)
                  └── CurriculumUnit (unidade temática / objeto de
                      conhecimento / tópico — pode ter pai e anos)
                        └── LearningObjective (habilidade/objetivo)

ENSINO SUPERIOR:
    Institution → Course → Curriculum → AcademicStage (semestre)
    → CurriculumSubject (disciplina) → CurriculumUnit (tópicos)

INTEGRAÇÃO COM O SISTEMA ATUAL:
    CurriculumSubject.materia → FK Materia (apps.core): o currículo define
    a estrutura; a Materia é a entidade usada pela aplicação (aulas e
    exercícios continuam vinculados ao sistema existente).
"""

from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import Materia

# ==============================================================================
# NÍVEL DE ENSINO
# ==============================================================================


class EducationLevel(models.Model):
    """Etapa de ensino (Ensino Fundamental, Ensino Médio, Ensino Superior)."""

    codigo = models.CharField("Código", max_length=20, unique=True)
    nome = models.CharField("Nome", max_length=50)
    ordem = models.IntegerField("Ordem", default=0)

    class Meta:
        ordering = ["ordem", "id"]

    def __str__(self):
        return self.nome


# ==============================================================================
# FONTE CURRICULAR (RASTREABILIDADE)
# ==============================================================================


class CurriculumSource(models.Model):
    """
    Origem de um currículo importado.

    Toda estrutura importada deve possuir rastreabilidade (fonte, versão,
    URL oficial e licença). Permite atualizar currículos posteriormente
    sem perder a procedência dos dados. O tipo ajuda a identificar se a
    fonte é oficial (BNCC, Secretarias), institucional (matriz de curso)
    ou dados de demonstração/semente.
    """

    TIPOS = (
        ("oficial", "Oficial"),
        ("institucional", "Institucional"),
        ("curado", "Curadoria manual"),
        ("seed", "Dados de demonstração"),
    )

    codigo = models.CharField("Código", max_length=50, unique=True)
    nome = models.CharField("Nome", max_length=100)
    tipo = models.CharField("Tipo", max_length=20, choices=TIPOS, default="oficial")
    url = models.URLField("URL", blank=True)
    versao = models.CharField("Versão", max_length=50, blank=True)
    nota_uso = models.TextField("Nota de licença/uso", blank=True)
    importado_em = models.DateTimeField("Importado em", auto_now_add=True)
    ultima_verificacao = models.DateTimeField("Última verificação", null=True, blank=True)
    ativo = models.BooleanField("Ativo", default=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} ({self.versao})" if self.versao else self.nome


# ==============================================================================
# ENSINO SUPERIOR: INSTITUIÇÃO E CURSO
# ==============================================================================


class Institution(models.Model):
    """Instituição de ensino superior (universidade, faculdade, instituto)."""

    nome = models.CharField("Nome", max_length=255, unique=True)
    sigla = models.CharField("Sigla", max_length=20, blank=True)
    tipo = models.CharField("Tipo", max_length=50, blank=True)
    codigo_emec = models.CharField("Código e-MEC", max_length=30, blank=True)
    uf = models.CharField("UF", max_length=2, blank=True)
    cidade = models.CharField("Cidade", max_length=100, blank=True)
    url = models.URLField("URL", blank=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.sigla or self.nome


class Course(models.Model):
    """Curso de ensino superior (ex: Ciência da Computação da FIAP)."""

    GRADUACOES = (
        ("bacharelado", "Bacharelado"),
        ("licenciatura", "Licenciatura"),
        ("tecnologo", "Tecnólogo"),
    )

    instituicao = models.ForeignKey(
        Institution, on_delete=models.CASCADE, related_name="cursos"
    )
    nome = models.CharField("Nome", max_length=255)
    codigo_emec = models.CharField("Código e-MEC", max_length=30, blank=True)
    area = models.ForeignKey(
        "SubjectArea", on_delete=models.SET_NULL, null=True, blank=True, related_name="cursos"
    )
    grau = models.CharField("Grau", max_length=20, choices=GRADUACOES, blank=True)
    duracao_semestres = models.IntegerField("Duração (semestres)", default=8)
    url = models.URLField("URL", blank=True)

    class Meta:
        ordering = ["instituicao", "nome"]
        constraints = [
            models.UniqueConstraint(
                fields=["instituicao", "nome"],
                name="uniq_curso_instituicao_nome",
            )
        ]

    def __str__(self):
        return f"{self.nome} · {self.instituicao}"


# ==============================================================================
# CURRÍCULO
# ==============================================================================


class Curriculum(models.Model):
    """
    Versão de um currículo educacional.

    Currículos mudam; por isso a estrutura não é tratada como imutável:
    cada Curriculum tem versão, vigência (effective_from/effective_until),
    fonte e status. Nesta fase já é possível coexistirem duas versões do
    mesmo nível (ex: BNCC antiga e atualizada) sem quebra de dados.

    Para o Ensino Superior, o currículo representa a matriz curricular de
    um curso (course); para Fundamental/Médio é o currículo base do nível.
    """

    STATUS = (
        ("rascunho", "Rascunho"),
        ("ativo", "Ativo"),
        ("arquivado", "Arquivado"),
    )

    codigo = models.CharField("Código", max_length=60, unique=True)
    nome = models.CharField("Nome", max_length=200)
    descricao = models.TextField("Descrição", blank=True)
    nivel = models.ForeignKey(EducationLevel, on_delete=models.PROTECT, related_name="curriculos")
    fonte = models.ForeignKey(CurriculumSource, on_delete=models.PROTECT, related_name="curriculos")
    curso = models.ForeignKey(
        Course, on_delete=models.SET_NULL, null=True, blank=True, related_name="curriculos"
    )
    versao = models.CharField("Versão", max_length=50, blank=True)
    vigente_de = models.DateField("Vigente de", null=True, blank=True)
    vigente_ate = models.DateField("Vigente até", null=True, blank=True)
    status = models.CharField("Status", max_length=20, choices=STATUS, default="ativo")
    eh_padrao = models.BooleanField("É o padrão do nível", default=False)
    criado_em = models.DateTimeField("Criado em", auto_now_add=True)

    class Meta:
        ordering = ["nivel", "codigo"]

    def __str__(self):
        return self.nome

    @property
    def instituicao(self):
        """Instituição do curso associado (Ensino Superior) ou None."""
        return self.curso.instituicao if self.curso else None


# ==============================================================================
# ETAPA ACADÊMICA (ANO/SÉRIE OU SEMESTRE/PERÍODO)
# ==============================================================================


class AcademicStage(models.Model):
    """
    Etapa dentro de um currículo.

    Para Fundamental/Médio representa o ano ou série (1º ano ... 9º ano,
    1ª série ... 3ª série). Para o Superior representa semestre ou período
    (1º semestre ... 8º semestre). O tipo ('ano', 'serie', 'semestre',
    'periodo') diferencia o contexto; a sequência é a posição numérica.
    """

    TIPOS = (
        ("ano", "Ano"),
        ("serie", "Série"),
        ("semestre", "Semestre"),
        ("periodo", "Período"),
        ("geral", "Abrangência geral"),
    )

    curriculo = models.ForeignKey(Curriculum, on_delete=models.CASCADE, related_name="etapas")
    nome = models.CharField("Nome", max_length=50)
    tipo = models.CharField("Tipo", max_length=20, choices=TIPOS, default="ano")
    sequencia = models.IntegerField("Sequência", default=0)
    ordem = models.IntegerField("Ordem", default=0)

    class Meta:
        ordering = ["curriculo", "ordem"]
        constraints = [
            models.UniqueConstraint(
                fields=["curriculo", "ordem"],
                name="uniq_etapa_curriculo_ordem",
            )
        ]

    def __str__(self):
        return self.nome


# ==============================================================================
# ÁREA DO CONHECIMENTO
# ==============================================================================


class SubjectArea(models.Model):
    """Área do conhecimento (ex: Linguagens e suas Tecnologias, Ciências)."""

    codigo = models.CharField("Código", max_length=20, unique=True, null=True, blank=True)
    nome = models.CharField("Nome", max_length=150, unique=True)
    descricao = models.TextField("Descrição", blank=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


# ==============================================================================
# MATÉRIA CURRICULAR
# ==============================================================================


class CurriculumSubject(models.Model):
    """
    Matéria/disciplina/componente dentro de um currículo.

    Pode estar vinculada a uma etapa acadêmica (disciplina de um semestre,
    no Superior) ou abranger o currículo inteiro (componente da BNCC, no
    Fundamental/Médio — os anos são distribuídos pelas unidades/objetivos).

    Integração com o sistema atual: `materia` aponta para a Materia do
    apps.core (ex: "Matemática" → Materia Matemática). O currículo define
    a estrutura; a Materia é a entidade usada pela aplicação, então aulas
    e exercícios continuam vinculados ao sistema existente sem duplicação.
    """

    curriculo = models.ForeignKey(
        Curriculum, on_delete=models.CASCADE, related_name="assuntos"
    )
    etapa = models.ForeignKey(
        AcademicStage,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="materias",
    )
    area = models.ForeignKey(
        SubjectArea, on_delete=models.SET_NULL, null=True, blank=True, related_name="materias"
    )
    nome = models.CharField("Nome", max_length=150)
    codigo = models.CharField("Código", max_length=50, blank=True)
    descricao = models.TextField("Descrição", blank=True)
    ordem = models.IntegerField("Ordem", default=0)
    materia = models.ForeignKey(
        Materia,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="vinculos_curriculares",
    )

    class Meta:
        ordering = ["curriculo", "ordem", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["curriculo", "etapa", "nome"],
                name="uniq_assunto_curriculo_etapa_nome",
            )
        ]

    def __str__(self):
        if self.etapa:
            return f"{self.nome} ({self.etapa.nome})"
        return self.nome


# ==============================================================================
# UNIDADE CURRICULAR / TÓPICO
# ==============================================================================


class CurriculumUnit(models.Model):
    """
    Unidade temática, objeto de conhecimento ou tópico.

    No Fundamental/Médio representa a unidade temática/objeto de
    conhecimento (ex: "Números", "Sistema de numeração decimal"). No
    Superior representa o tópico da ementa de uma disciplina.

    - `pai` permite hierarquia (unidade temática → objeto de conhecimento).
    - `anos` lista os anos/séries aos quais a unidade se aplica
      (ex: [1, 2, 3]); vazio no Superior (semestres são as etapas).
    - `objetivos`: LearningObjective vinculados.
    """

    assunto = models.ForeignKey(
        CurriculumSubject, on_delete=models.CASCADE, related_name="unidades"
    )
    pai = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="subunidades"
    )
    nome = models.CharField("Nome", max_length=200)
    codigo = models.CharField("Código", max_length=50, blank=True)
    descricao = models.TextField("Descrição", blank=True)
    anos = models.JSONField("Anos", default=list, blank=True)
    ordem = models.IntegerField("Ordem", default=0)

    class Meta:
        ordering = ["assunto", "ordem", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["assunto", "nome"],
                name="uniq_unidade_assunto_nome",
            )
        ]

    def __str__(self):
        return self.nome


# ==============================================================================
# OBJETIVO DE APRENDIZAGEM / HABILIDADE
# ==============================================================================


class LearningObjective(models.Model):
    """
    Habilidade ou objetivo de aprendizagem.

    No Fundamental/Médio representa a habilidade da BNCC (ex: EF01MA01).
    O código oficial é o identificador natural (base da idempotência).
    O campo `ano` guarda o ano/série da habilidade (extraído do código
    nos dados oficiais ou informado na importação).
    """

    NATUREZAS = (
        ("habilidade", "Habilidade"),
        ("objetivo", "Objetivo"),
    )

    unidade = models.ForeignKey(
        CurriculumUnit, on_delete=models.CASCADE, related_name="objetivos"
    )
    codigo = models.CharField("Código", max_length=50)
    descricao = models.TextField("Descrição")
    natureza = models.CharField("Natureza", max_length=20, choices=NATUREZAS, default="habilidade")
    ano = models.IntegerField("Ano", null=True, blank=True)

    class Meta:
        ordering = ["codigo"]
        constraints = [
            models.UniqueConstraint(
                fields=["unidade", "codigo"],
                name="uniq_objetivo_unidade_codigo",
            )
        ]

    def clean(self):
        if self.ano is not None and (self.ano < 0 or self.ano > 20):
            raise ValidationError({"ano": "Ano inválido."})

    def __str__(self):
        return f"{self.codigo} · {self.descricao[:50]}"