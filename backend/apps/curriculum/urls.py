"""URLs do app Curriculum - EstudoFlow."""

from django.urls import path

from apps.curriculum.views import (
    courses_view,
    curricula_detalhe_view,
    curricula_subjects_view,
    curricula_topics_view,
    curricula_view,
    institutions_view,
)

app_name = "curriculum"

urlpatterns = [
    path("curricula/", curricula_view, name="api-curricula"),
    path("curricula/<int:curriculo_id>/", curricula_detalhe_view, name="api-curricula-detalhe"),
    path("curricula/subjects/", curricula_subjects_view, name="api-curricula-subjects"),
    path("curricula/topics/", curricula_topics_view, name="api-curricula-topics"),
    path("institutions/", institutions_view, name="api-institutions"),
    path("courses/", courses_view, name="api-courses"),
]