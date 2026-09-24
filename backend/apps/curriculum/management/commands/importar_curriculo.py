"""Management command: importar_curriculo - Curriculum Engine.

Uso:
    python manage.py importar_curriculo --fonte bncc
    python manage.py importar_curriculo --fonte bncc --dry-run
    python manage.py importar_curriculo --fonte superior
    python manage.py importar_curriculo --arquivo curriculo_sp.json [--dry-run]

Nenhuma credencial, token ou dado sensível é usado/armazenado por este comando.
"""

import json
import os

from django.core.management.base import BaseCommand, CommandError

from apps.curriculum.importers.base import ImportadorCurriculoBase, importar_estrutura_relacional

FONTES = {
    "bncc": "apps.curriculum.importers.bncc.ImportadorBNCC",
    "sp": "apps.curriculum.importers.curriculo_sp.ImportadorCurriculoSP",
    "superior": "apps.curriculum.importers.higher_education.ImportadorSuperior",
}


def _carregar_classe(caminho):
    modulo, classe = caminho.rsplit(".", 1)
    modulo_obj = __import__(modulo, fromlist=[classe])
    return getattr(modulo_obj, classe)


class Command(BaseCommand):
    help = "Importa estruturas curriculares (BNCC, Currículo SP, Ensino Superior)."

    def add_arguments(self, parser):
        parser.add_argument("--fonte", choices=list(FONTES), help="Importador a executar.")
        parser.add_argument("--arquivo", help="Arquivo JSON no formato relacional comum.")
        parser.add_argument("--dry-run", action="store_true",
                            help="Simula a importação sem gravar nada no banco.")

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        fonte = options.get("fonte")
        arquivo = options.get("arquivo")

        if arquivo:
            importador = self._importador_de_arquivo(arquivo, dry_run)
        elif fonte:
            classe = _carregar_classe(FONTES[fonte])
            importador = classe(dry_run=dry_run, stdout=self.stdout.write)
        else:
            raise CommandError(
                "Informe --fonte (bncc, sp, superior) ou --arquivo <caminho.json>."
            )

        relatorio = importador.executar()

        if dry_run:
            self.stdout.write(self.style.WARNING(
                "(dry-run concluído - nenhuma alteração foi gravada no banco)"
            ))

        self.stdout.write(self.style.SUCCESS(relatorio.resumo()))
        if relatorio.erros:
            self.stdout.write(self.style.ERROR(f"Erros ignorados: {relatorio.erros}"))

    def _importador_de_arquivo(self, caminho, dry_run):
        if not os.path.isfile(caminho):
            raise CommandError(f"Arquivo não encontrado: {caminho}")
        with open(caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        importador = ImportadorCurriculoBase(dry_run=dry_run, stdout=self.stdout.write)
        dados_originais = importador.dados

        def dados_com_json():
            return dados

        importador.dados = dados_com_json
        return importador