from django.core.management.base import BaseCommand

from apps.core.data import AULAS, CONQUISTAS, EXERCICIOS, MATERIAS
from apps.core.models import Alternativa, Aula, Conquista, Exercicio, Materia


class Command(BaseCommand):
    help = "Popula o banco com as matérias, aulas, exercícios e conquistas."

    def handle(self, *args, **options):
        for materia_id, nome, descricao, icone, cor, dificuldade, ordem in MATERIAS:
            Materia.objects.update_or_create(
                id=materia_id,
                defaults={
                    "nome": nome,
                    "descricao": descricao,
                    "icone": icone,
                    "cor": cor,
                    "dificuldade": dificuldade,
                    "ordem": ordem,
                    "ativa": True,
                },
            )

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
            exercicio.alternativas.all().delete()
            Alternativa.objects.bulk_create(
                [
                    Alternativa(exercicio=exercicio, texto=texto, correta=correta)
                    for texto, correta in alternativas
                ]
            )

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

        self.stdout.write(self.style.SUCCESS(
            f"Seed concluído: {len(MATERIAS)} matérias, {len(AULAS)} aulas, "
            f"{len(EXERCICIOS)} exercícios, {len(CONQUISTAS)} conquistas."
        ))
