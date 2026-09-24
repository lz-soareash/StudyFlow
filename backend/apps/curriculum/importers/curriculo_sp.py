"""Importador Currículo SP - Ensino Médio (estrutura de referência).

Obs.: conteúdo do "Currículo em Ação" de São Paulo (itinerários, disciplinas
eletivas, projetos) exige os arquivos oficiais do estado. Este importador
fornece a base nacional (BNCC EM) como estrutura de trabalho e suporta a
importação completa via arquivo JSON (sem scraping, sem credenciais):

    python manage.py importar_curriculo --fonte sp --arquivo curriculo_sp.json
"""

from apps.curriculum.importers.base import ImportadorCurriculoBase

ANOS_EM = [1, 2, 3]

# Áreas do Ensino Médio (BNCC) + competências específicas de referência.
AREAS_EM = [
    {
        "codigo": "lgg", "nome": "Linguagens e suas Tecnologias",
        "competencias": [
            "Compreender o funcionamento das diferentes linguagens e práticas culturais e mobilizar esse conhecimento para recepção e produção de discursos.",
            "Utilizar as diversas linguagens em diferentes contextos, valorizando-as como fenômeno social, cultural e estético.",
            "Compreender e analisar os processos de produção e circulação de discursos, nas diferentes linguagens.",
            "Ser protagonista e produtor de práticas de linguagem nas diferentes esferas sociais.",
        ],
    },
    {
        "codigo": "mat", "nome": "Matemática e suas Tecnologias",
        "competencias": [
            "Utilizar estratégias, conceitos, definições e procedimentos matemáticos para interpretar, construir modelos e resolver problemas.",
            "Propor ou participar de ações para investigar desafios do mundo contemporâneo, avaliando criticamente hipóteses e resultados.",
            "Utilizar estratégias, conceitos e procedimentos matemáticos para interpretar situações em diversos contextos cotidianos, científicos e sociais.",
        ],
    },
    {
        "codigo": "cnt", "nome": "Ciências da Natureza e suas Tecnologias",
        "competencias": [
            "Analisar fenômenos naturais e processos tecnológicos, com base nas interações e relações entre matéria e energia.",
            "Analisar e utilizar modelos científicos propostos, questionando seus pressupostos e avaliando a abrangência e a limitação das explicações.",
            "Investigar situações-problema e avaliar aplicações do conhecimento científico e tecnológico e suas implicações políticas, sociais e ambientais.",
        ],
    },
    {
        "codigo": "chs", "nome": "Ciências Humanas e Sociais Aplicadas",
        "competencias": [
            "Analisar processos políticos, econômicos, sociais, ambientais e culturais nos âmbitos local, regional, nacional e mundial em diferentes tempos e espaços.",
            "Analisar e utilizar fontes e narrativas expressas em diversas linguagens para interpretar ideias filosóficas, históricas e geográficas.",
            "Relacionar o exercício da cidadania e os direitos humanos aos processos socioespaciais, aos arranjos políticos e econômicos e às produções culturais.",
        ],
    },
]

HABILIDADES_EM = [
    # ---- Linguagens (comp. 1) ----
    {"codigo": "EM13LGG101", "unidade": "Competência 1", "area": "lgg",
     "descricao": "Compreender e analisar os processos de produção e de circulação de discursos, nas diferentes linguagens, para fazer escolhas fundamentadas em função de interesses pessoais e coletivos.",
     "natureza": "habilidade", "ano": None},
    {"codigo": "EM13LGG201", "unidade": "Competência 2", "area": "lgg",
     "descricao": "Utilizar as diversas linguagens (artísticas, corporais e verbais) em diferentes contextos, valorizando-as como fenômeno social, histórico, cultural e estético.",
     "natureza": "habilidade", "ano": None},
    {"codigo": "EM13LGG301", "unidade": "Competência 3", "area": "lgg",
     "descricao": "Participar de processos de produção individual e colaborativa de discursos, considerando as novas ferramentas e plataformas a fim de alcançar diferentes audiências.",
     "natureza": "habilidade", "ano": None},
    # ---- Matemática (comp. 1) ----
    {"codigo": "EM13MAT101", "unidade": "Competência 1", "area": "mat",
     "descricao": "Interpretar criticamente situações econômicas, sociais e fatos relativos às Ciências da Natureza que envolvam a variação de grandezas, pela análise dos gráficos das funções representadas e das taxas de variação.",
     "natureza": "habilidade", "ano": None},
    {"codigo": "EM13MAT201", "unidade": "Competência 2", "area": "mat",
     "descricao": "Propor ou participar de ações para investigar desafios do mundo contemporâneo, de forma colaborativa e com criatividade, enfrentando situações-problema sob múltiplas perspectivas.",
     "natureza": "habilidade", "ano": None},
    # ---- Ciências da Natureza (comp. 1) ----
    {"codigo": "EM13CNT101", "unidade": "Competência 1", "area": "cnt",
     "descricao": "Analisar e representar, com ou sem o uso de dispositivos e de aplicativos digitais específicos, as transformações e conservações em sistemas que envolvam quantidade de matéria, de energia e de movimento.",
     "natureza": "habilidade", "ano": None},
    {"codigo": "EM13CNT201", "unidade": "Competência 2", "area": "cnt",
     "descricao": "Analisar e discutir usos sociais, políticos e econômicos do conhecimento científico e tecnológico, mobilizando argumentos e contra-argumentos em situações de debate e de tomada de decisão.",
     "natureza": "habilidade", "ano": None},
    # ---- Ciências Humanas (comp. 1) ----
    {"codigo": "EM13CHS101", "unidade": "Competência 1", "area": "chs",
     "descricao": "Identificar, analisar e comparar diferentes fontes e narrativas expressas em diversas linguagens, com vistas à compreensão de ideias filosóficas e de processos históricos e geográficos.",
     "natureza": "habilidade", "ano": None},
    {"codigo": "EM13CHS301", "unidade": "Competência 3", "area": "chs",
     "descricao": "Relacionar o exercício da cidadania e os direitos humanos aos processos socioespaciais, aos arranjos políticos e econômicos e às produções culturais.",
     "natureza": "habilidade", "ano": None},
]


class ImportadorCurriculoSP(ImportadorCurriculoBase):
    """
    Estrutura de referência do Ensino Médio (fundamento nacional BNCC).

    Estado SP: usar os arquivos oficiais completos do Currículo em Ação
    via --arquivo (nunca via scraping / credenciais).
    """

    fonte_codigo = "curriculo-sp-em"
    fonte_nome = "Currículo SP - Ensino Médio (estrutura de referência)"
    fonte_tipo = "curado"
    fonte_versao = "2022 (BNCC EM + organização de referência)"
    fonte_nota_uso = (
        "Base estrutural nacional (áreas, competências e amostra de habilidades EM13). "
        "Itinerários formativos e disciplinas do Currículo em Ação (SP) devem ser "
        "importados de arquivos oficiais via --arquivo."
    )

    def dados(self):
        assuntos = [
            {
                "curriculo": "bncc-medio",
                "etapa": None,
                "area": area["nome"],
                "nome": area["nome"],
                "codigo": "area-" + area["codigo"],
                "descricao": f"Área de conhecimento do Ensino Médio: {area['nome']}.",
                "ordem": ordem,
                "materia": _materia_em(area["codigo"]),
            }
            for ordem, area in enumerate(AREAS_EM, start=1)
        ]

        unidades = [
            {
                "assunto": _nome_area(h["area"]),
                "pai": None,
                "nome": h["unidade"],
                "codigo": f"{h['area']}-{h['unidade'].replace(' ', '-').lower()}-decomp",
                "anos": ANOS_EM,
                "ordem": 1,
            }
            for h in HABILIDADES_EM
        ]

        objetivos = [
            {
                "unidade": f"{_nome_area(h['area'])}|{h['unidade']}",
                "codigo": h["codigo"],
                "descricao": h["descricao"],
                "natureza": h["natureza"],
                "ano": h["ano"],
            }
            for h in HABILIDADES_EM
        ]

        return {
            "fonte": {
                "codigo": self.fonte_codigo,
                "nome": self.fonte_nome,
                "tipo": self.fonte_tipo,
                "url": "",
                "versao": self.fonte_versao,
                "nota_uso": self.fonte_nota_uso,
            },
            "niveis": [{"codigo": "medio", "nome": "Ensino Médio", "ordem": 3}],
            "curriculos": [
                {
                    "codigo": "bncc-medio",
                    "nome": "BNCC - Ensino Médio",
                    "nivel": "medio",
                    "curso": None,
                    "versao": "2018",
                    "vigente_de": "2018-01-01",
                    "status": "ativo",
                    "eh_padrao": True,
                    "descricao": "Currículo de referência do Ensino Médio (BNCC).",
                },
            ],
            "etapas": [
                {"curriculo": "bncc-medio", "nome": f"{n}ª série", "tipo": "serie", "sequencia": n}
                for n in ANOS_EM
            ],
            "areas": [
                {"codigo": area["codigo"], "nome": area["nome"],
                 "descricao": "Área de conhecimento do Ensino Médio."}
                for area in AREAS_EM
            ],
            "assuntos": assuntos,
            "unidades": unidades,
            "objetivos": objetivos,
        }


def _nome_area(codigo):
    return next(area["nome"] for area in AREAS_EM if area["codigo"] == codigo)


_MATERIA_EM = {
    "lgg": "Língua Portuguesa|Ensino Médio",
    "mat": "Matemática|Ensino Médio",
    "cnt": "Biologia|Ensino Médio",
    "chs": "História|Ensino Médio",
}


def _materia_em(codigo):
    return _MATERIA_EM.get(codigo)