"""Importador do Ensino Superior (instituições, cursos e currículos).

Dados iniciais são DEMONSTRATIVOS (marcados como fonte tipo "seed" na fonte
VEJA_TAMBEM) para validar o fluxo Instituição -> Curso -> Currículo ->
Semestre -> Disciplina -> Tópico. Em produção, a instituição fornece o
currículo oficial via JSON (--arquivo), sem scraping e sem credenciais.
"""

from apps.curriculum.importers.base import ImportadorCurriculoBase

# ----------------------------------------------------------------------
# FIAP - exemplo demonstrativo (estrutura genérica por eixos/semestres).
# ----------------------------------------------------------------------
INSTITUICOES = [
    {
        "nome": "FIAP - Faculdade de Informática e Administração Paulista",
        "sigla": "FIAP",
        "tipo": "IES privada",
        "codigo_emec": "",
        "uf": "SP",
        "cidade": "São Paulo",
        "url": "https://www.fiap.com.br/",
    },
    {
        "nome": "FAAP",
        "sigla": "FAAP",
        "tipo": "IES privada",
        "codigo_emec": "",
        "uf": "SP",
        "cidade": "São Paulo",
        "url": "https://www.faap.br/",
    },
]

CURSOS = [
    {
        "instituicao": "FIAP - Faculdade de Informática e Administração Paulista",
        "nome": "Análise e Desenvolvimento de Sistemas",
        "codigo_emec": "",
        "grau": "Tecnólogo",
        "duracao_semestres": 6,
        "url": "https://www.fiap.com.br/graduacao/analise-e-desenvolvimento-de-sistemas/",
    },
    {
        "instituicao": "FIAP - Faculdade de Informática e Administração Paulista",
        "nome": "Ciência da Computação",
        "codigo_emec": "",
        "grau": "Bacharelado",
        "duracao_semestres": 8,
        "url": "https://www.fiap.com.br/graduacao/ciencia-da-computacao/",
    },
]

SEMESTRES_ADS = [
    {
        "eixo": "Programação",
        "disciplinas": [
            {"nome": "Lógica de Programação (Python)", "semestres": [1]},
            {"nome": "Programação Orientada a Objetos (Java)", "semestres": [2, 3]},
            {"nome": "Estruturas de Dados e Algoritmos", "semestres": [3, 4]},
            {"nome": "Programação Web (Back-end)", "semestres": [4, 5]},
        ],
    },
    {
        "eixo": "Desenvolvimento Web",
        "disciplinas": [
            {"nome": "Front-end (HTML, CSS, JavaScript)", "semestres": [1, 2]},
            {"nome": "Frameworks e SPA (React/Angular)", "semestres": [3, 4]},
            {"nome": "APIs e Integrações", "semestres": [4, 5]},
        ],
    },
    {
        "eixo": "Banco de Dados",
        "disciplinas": [
            {"nome": "Modelagem de Dados (SQL)", "semestres": [2, 3]},
            {"nome": "Bancos NoSQL e Data Engenharia", "semestres": [4, 5]},
        ],
    },
    {
        "eixo": "Engenharia de Software",
        "disciplinas": [
            {"nome": "Metodologias Ágeis e Gerência de Projeto", "semestres": [3]},
            {"nome": "Arquitetura de Software e Testes", "semestres": [5, 6]},
        ],
    },
    {
        "eixo": "DevOps e Cloud",
        "disciplinas": [
            {"nome": "Fundamentos de DevOps e Cloud", "semestres": [4, 5]},
            {"nome": "Containers, CI/CD e Infra as Code", "semestres": [5, 6]},
        ],
    },
    {
        "eixo": "Mobile",
        "disciplinas": [
            {"nome": "Desenvolvimento Mobile (Flutter/Kotlin)", "semestres": [5, 6]},
        ],
    },
    {
        "eixo": "Cybersegurança",
        "disciplinas": [
            {"nome": "Fundamentos de Segurança da Informação", "semestres": [5]},
        ],
    },
    {
        "eixo": "Gestão e Inovação",
        "disciplinas": [
            {"nome": "Inovação, Empreendedorismo e Tecnologia", "semestres": [6]},
            {"nome": "TCC - Projeto Integrador", "semestres": [6]},
        ],
    },
]


class ImportadorSuperior(ImportadorCurriculoBase):
    """
    Importa instituições, cursos e o currículo demonstração do Superior.

    Argumentos:
        use_demo: se True (padrão), importa o curriculo "fiap-ads" demonstração.
    """

    fonte_codigo = "superior-demo"
    fonte_nome = "Ensino Superior (dados demonstrativos)"
    fonte_tipo = "seed"
    fonte_versao = "2026-1 (demo)"
    fonte_nota_uso = (
        "DADOS DEMONSTRATIVOS (demo) - não representam o currículo oficial da "
        "instituição. Substituir pelos dados oficiais via JSON (--arquivo)."
    )

    def __init__(self, dry_run=False, stdout=None, use_demo=True):
        super().__init__(dry_run=dry_run, stdout=stdout)
        self.use_demo = use_demo

    def dados(self):
        assuntos = []
        unidades = []
        objetivos = []

        for ordem, eixo in enumerate(SEMESTRES_ADS, start=1):
            assuntos.append({
                "curriculo": "fiap-ads",
                "etapa": None,
                "area": "Tecnologia da Informação",
                "nome": eixo["eixo"],
                "codigo": "eixo-" + eixo["eixo"].split()[0].lower(),
                "descricao": eixo["eixo"],
                "ordem": ordem,
                "materia": None,
            })
            for disciplina in eixo["disciplinas"]:
                unidades.append({
                    "assunto": eixo["eixo"],
                    "pai": None,
                    "nome": disciplina["nome"],
                    "codigo": "",
                    "anos": disciplina["semestres"],
                    "ordem": 1,
                })
                objetivos.append({
                    "unidade": disciplina["nome"],
                    "codigo": f"OBJ-{_slug(disciplina['nome'])[:24]}-{min(disciplina['semestres'])}",
                    "descricao": f"Ao concluir {disciplina['nome'].lower()}, aplicar seus fundamentos em projetos práticos da área.",
                    "natureza": "objetivo",
                    "ano": min(disciplina["semestres"]),
                })

        return {
            "fonte": {
                "codigo": self.fonte_codigo,
                "nome": self.fonte_nome,
                "tipo": self.fonte_tipo,
                "url": "",
                "versao": self.fonte_versao,
                "nota_uso": self.fonte_nota_uso,
            },
            "niveis": [{"codigo": "superior", "nome": "Ensino Superior", "ordem": 4}],
            "instituicoes": INSTITUICOES,
            "cursos": CURSOS,
            "curriculos": [
                {
                    "codigo": "fiap-ads",
                    "nome": "FIAP - Análise e Desenvolvimento de Sistemas",
                    "nivel": "superior",
                    "curso": "FIAP? como assim|Análise e Desenvolvimento de Sistemas",
                    "versao": "2026-demo",
                    "vigente_de": "2026-01-01",
                    "status": "ativo",
                    "eh_padrao": True,
                    "descricao": "Currículo demonstrativo do curso de Análise e Desenvolvimento de Sistemas.",
                },
            ],
            "etapas": [
                {"curriculo": "fiap-ads", "nome": f"{n}º semestre", "tipo": "semestre", "sequencia": n}
                for n in range(1, 7)
            ],
            "areas": [
                {"codigo": "ti", "nome": "Tecnologia da Informação",
                 "descricao": "Conhecimentos de computação e áreas correlatas."},
            ],
            "assuntos": assuntos,
            "unidades": unidades,
            "objetivos": objetivos,
        }


def _slug(texto):
    """Slug simples para códigos de objetivo (sem acentos/espaços)."""
    acentos = {
        "ç": "c", "ã": "a", "á": "a", "é": "e", "ê": "e", "í": "i",
        "ó": "o", "õ": "o", "ô": "o", "ú": "u", "â": "a",
    }
    texto = "".join(acentos.get(c, c) for c in texto.lower())
    return "".join(c if c.isalnum() else "-" for c in texto)