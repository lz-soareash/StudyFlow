"""
Comando de management para popular o banco de dados do StudyFlow.

Executa: python manage.py seed_studyflow

Este comando popula o banco com todos os dados iniciais necessários
para o funcionamento do aplicativo:
- Matérias (28 disciplinas: 14 Ensino Médio + 14 Ensino Fundamental)
- Aulas (múltiplas aulas por matéria com conteúdo completo)
- Exercícios (questões de múltipla escolha com alternativas)
- Conquistas (17 conquistas desbloqueáveis)

Usa update_or_create para ser idempotente (pode ser executado várias vezes
sem duplicar dados).
"""

from django.core.management.base import BaseCommand

from apps.core.data import AULAS, CONQUISTAS, EXERCICIOS, MATERIAS
from apps.core.models import Alternativa, Aula, Conquista, Exercicio, Materia


class Command(BaseCommand):
    """
    Comando para popular o banco de dados com dados iniciais do StudyFlow.

    Lê os dados dos módulos MATERIAS, AULAS, EXERCICIOS e CONQUISTAS
    (definidos em apps/core/data.py) e os insere no banco de dados.
    """

    help = "Popula o banco com as matérias, aulas, exercícios e conquistas."

    def handle(self, *args, **options):
        """
        Executa o seed do banco de dados.

        Para cada tipo de dado:
        1. Itera sobre a tupla de dados do data.py
        2. Usa update_or_create para inserir ou atualizar
        3. Para exercícios, recria as alternativas (deleta as antigas)
        4. Exibe mensagem de sucesso com contadores
        """
        # --- 1. MATÉRIAS ---
        for materia_id, nome, descricao, icone, cor, dificuldade, ordem, nivel in MATERIAS:
            Materia.objects.update_or_create(
                id=materia_id,
                defaults={
                    "nome": nome,
                    "descricao": descricao,
                    "icone": icone,
                    "cor": cor,
                    "dificuldade": dificuldade,
                    "nivel": nivel,
                    "ordem": ordem,
                    "ativa": True,
                },
            )

        # --- 2. AULAS ---
        for aula_id, materia_id, titulo, descricao, conteudo, dificuldade, tempo, xp, ordem in AULAS:
            Aula.objects.update_or_create(
                id=aula_id,
                defaults={
                    "materia_id": materia_id,
                    "titulo": titulo,
                    "descricao": descricao,
                    "conteudo": conteudo,
                    "dificuldade": dificuldade,
                    "tempo": tempo,
                    "xp_recompensa": xp,
                    "ordem": ordem,
                    "ativa": True,
                },
            )

        # --- 3. EXERCÍCIOS E ALTERNATIVAS ---
        for exercicio_id, materia_id, aula_id, pergunta, explicacao, dificuldade, xp, alternativas in EXERCICIOS:
            exercicio, _ = Exercicio.objects.update_or_create(
                id=exercicio_id,
                defaults={
                    "materia_id": materia_id,
                    "aula_id": aula_id,
                    "pergunta": pergunta,
                    "explicacao": explicacao,
                    "dificuldade": dificuldade,
                    "xp_recompensa": xp,
                    "ativa": True,
                },
            )
            # Recria as alternativas (deleta as antigas e insere as novas)
            exercicio.alternativas.all().delete()
            Alternativa.objects.bulk_create(
                [
                    Alternativa(exercicio=exercicio, texto=texto, correta=correta)
                    for texto, correta in alternativas
                ]
            )

        # --- 4. CONQUISTAS ---
        for codigo, nome, descricao, icone, xp, ordem in CONQUISTAS:
            Conquista.objects.update_or_create(
                codigo=codigo,
                defaults={
                    "nome": nome,
                    "descricao": descricao,
                    "icone": icone,
                    "xp_recompensa": xp,
                    "ordem": ordem,
                },
            )

        # Mensagem de sucesso com contadores
        self.stdout.write(self.style.SUCCESS(
            f"Seed concluído: {len(MATERIAS)} matérias, {len(AULAS)} aulas, "
            f"{len(EXERCICIOS)} exercícios, {len(CONQUISTAS)} conquistas."
        ))
