"""Importador BNCC - Ensino Fundamental (fonte oficial, dados curados)."""

from apps.curriculum.dados.bncc_fundamental import estruturar
from apps.curriculum.importers.base import ImportadorCurriculoBase


class ImportadorBNCC(ImportadorCurriculoBase):
    """
    Importa a estrutura da BNCC - Ensino Fundamental.

    Tipicamente invocado via: python manage.py importar_curriculo --fonte bncc
    """

    fonte_codigo = "bncc"
    fonte_nome = "BNCC - Base Nacional Comum Curricular"
    fonte_tipo = "oficial"
    fonte_versao = "2018-04-17 (homologação)"
    fonte_url = "https://www.gov.br/mec/pt-br/assuntos/educacao-infantil-e-ensino-fundamental/base-nacional-comum-curricular"
    fonte_nota_uso = (
        "Curadoria de referência: estrutura completa (áreas, componentes, "
        "unidades temáticas, objetos de conhecimento) e amostra de habilidades "
        "publicadas. Para produção, importar os arquivos oficiais completos "
        "via --arquivo (JSON relacional)."
    )

    def dados(self):
        return estruturar()