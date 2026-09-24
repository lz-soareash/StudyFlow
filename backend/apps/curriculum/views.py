"""
Views do app Curriculum - EstudoFlow.

Endpoints da API de currículos:

LISTAGEM:
- curricula_view: lista currículos (filtros: nivel, curso)
- curricula_detalhe_view: detalhe de um currículo com etapas e assuntos
- curricula_subjects_view: lista matérias curriculares (filtro: curriculo, etapa, area)
- curricula_topics_view: lista tópicos/unidades (filtro: assunto, curriculo)
- institutions_view: lista instituições de ensino superior
- courses_view: lista cursos (filtro: instituição)
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.curriculum.models import (
    AcademicStage,
    Course,
    Curriculum,
    CurriculumSource,
    CurriculumSubject,
    CurriculumUnit,
    EducationLevel,
    Institution,
    LearningObjective,
    SubjectArea,
)
from apps.curriculum.serializers import (
    serializer_assunto,
    serializer_curriculo,
    serializer_curriculo_completo,
    serializer_curso,
    serializer_etapa_academica,
    serializer_fonte_curricular,
    serializer_instituicao,
    serializer_objetivo,
    serializer_unidade,
)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def curricula_view(request):
    """
    Lista currículos ativos.

    Query params:
        nivel (str): código do nível ('fundamental', 'medio', 'superior')
        curso (int): ID do curso (ensino superior)
    """
    qs = Curriculum.objects.filter(status="ativo").select_related("nivel", "fonte", "curso")

    nivel = request.query_params.get("nivel")
    if nivel:
        qs = qs.filter(nivel__codigo=nivel)

    curso = request.query_params.get("curso")
    if curso:
        qs = qs.filter(curso_id=curso)

    dados = [serializer_curriculo(c) for c in qs]
    return Response(dados)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def curricula_detalhe_view(request, curriculo_id):
    """
    Detalhe de um currículo com etapas e assuntos.
    """
    try:
        curriculo = Curriculum.objects.select_related("nivel", "fonte", "curso").get(id=curriculo_id)
    except Curriculum.DoesNotExist:
        return Response({"erro": "Currículo não encontrado."}, status=status.HTTP_404_NOT_FOUND)

    dados = serializer_curriculo_completo(curriculo)
    return Response(dados)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def curricula_subjects_view(request):
    """
    Lista matérias curriculares (CurriculumSubject).

    Query params:
        curriculum (int): ID do currículo
        etapa (int): ID da etapa acadêmica
        area (str): nome da área
    """
    qs = CurriculumSubject.objects.select_related("curriculo", "area", "etapa").all()

    curriculum = request.query_params.get("curriculum")
    if curriculum:
        qs = qs.filter(curriculo_id=curriculum)

    etapa = request.query_params.get("etapa")
    if etapa:
        qs = qs.filter(etapa_id=etapa)

    area = request.query_params.get("area")
    if area:
        qs = qs.filter(area__nome__icontains=area)

    dados = [serializer_assunto(a) for a in qs]
    return Response(dados)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def curricula_topics_view(request):
    """
    Lista tópicos/unidades curriculares.

    Query params:
        subject (int): ID do assunto/materia curricular
        curriculum (int): ID do currículo
    """
    qs = CurriculumUnit.objects.select_related("assunto", "assunto__curriculo").all()

    subject = request.query_params.get("subject")
    if subject:
        qs = qs.filter(assunto_id=subject)

    curriculum = request.query_params.get("curriculum")
    if curriculum:
        qs = qs.filter(assunto__curriculo_id=curriculum)

    dados = [serializer_unidade(u) for u in qs]
    return Response(dados)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def institutions_view(request):
    """
    Lista instituições de ensino superior.
    """
    qs = Institution.objects.all()
    dados = [serializer_instituicao(i) for i in qs]
    return Response(dados)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def courses_view(request):
    """
    Lista cursos de ensino superior.

    Query params:
        institution (int): ID da instituição
    """
    qs = Course.objects.select_related("instituicao").all()

    institution = request.query_params.get("institution")
    if institution:
        qs = qs.filter(instituicao_id=institution)

    dados = [serializer_curso(c) for c in qs]
    return Response(dados)