"""Importadores do Curriculum Engine - StudyFlow.

Pacote com a arquitetura de importadores:

    base.py            → ImportadorCurriculoBase (abstração comum)
    bncc.py            → Importador BNCC (Ensino Fundamental)
    curriculo_sp.py    → Estrutura do Ensino Médio (Currículo SP — curadoria,
                         sem scraping nem credenciais)
    higher_education.py→ Instituições, cursos e matrizes (Ensino Superior)

Cada importador:
    1. Recebe uma fonte (curada ou arquivo JSON)
    2. Valida os dados
    3. Normaliza para um formato relacional comum
    4. Evita duplicação (identificadores naturais / get_or_create)
    5. Registra a origem (CurriculumSource)
    6. Cria/atualiza entidades (bulk quando apropriado)
    7. Produz relatório da importação (logs úteis, sem dados sensíveis)
"""

from .base import ImportadorCurriculoBase, importar_estrutura_relacional
from .bncc import ImportadorBNCC
from .curriculo_sp import ImportadorCurriculoSP
from .higher_education import ImportadorSuperior

__all__ = [
    "ImportadorCurriculoBase",
    "ImportadorBNCC",
    "ImportadorCurriculoSP",
    "ImportadorSuperior",
    "importar_estrutura_relacional",
]