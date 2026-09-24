"""
Dados curados da BNCC - Ensino Fundamental.

Curadoria de referência da estrutura da BNCC (Base Nacional Comum Curricular,
Ministério da Educação). Não é a base completa oficial: contém a estrutura
(áreas, componentes, unidades temáticas, objetos de conhecimento) e uma
amostra de códigos de habilidades do texto publicado, organizados para
alimentar o Curriculum Engine de forma idempotente.

A importação completa é feita a partir dos arquivos oficiais/JSON baixados
do portal (sem scraping), para produção — ver docs/CURRICULUM_ENGINE.md.

Fonte: BRASIL. Ministério da Educação. Base Nacional Comum Curricular.
Estrutura e códigos oficiais (EF = Ensino Fundamental).
"""

ANOS_INICIAIS = [1, 2, 3, 4, 5]
ANOS_FINAIS = [6, 7, 8, 9]
ANOS_FUNDAMENTAL = [1, 2, 3, 4, 5, 6, 7, 8, 9]


def anos(*valores):
    """Lista de anos (aceita ranges: anos(1-5) gera 1..5)."""
    resultado = []
    for valor in valores:
        if isinstance(valor, tuple):
            inicio, fim = valor
            resultado.extend(range(inicio, fim + 1))
        else:
            resultado.append(valor)
    return resultado


# ==============================================================================
# ÁREAS DO CONHECIMENTO
# ==============================================================================

AREAS = [
    {"codigo": "linguagens", "nome": "Linguagens",
     "descricao": "Língua Portuguesa, Arte, Educação Física e Língua Inglesa."},
    {"codigo": "matematica", "nome": "Matemática",
     "descricao": "Raciocínio, representação, comunicação e argumentação matemática."},
    {"codigo": "natureza", "nome": "Ciências da Natureza",
     "descricao": "Conhecimentos científicos e tecnológicos sobre o mundo natural."},
    {"codigo": "humanas", "nome": "Ciências Humanas",
     "descricao": "História e Geografia."},
    {"codigo": "ensino-religioso", "nome": "Ensino Religioso",
     "descricao": "Conhecimentos religiosos, laicidade e diversidade cultural."},
]

# ==============================================================================
# COMPONENTES CURRICULARES
# ==============================================================================
# etapa ausente = componente abrangente de toda a fase (anos iniciais/finais).

COMPONENTES = [
    # --- Linguagens ---
    {"nome": "Língua Portuguesa", "area": "Linguagens",
     "anos": ANOS_FUNDAMENTAL, "materia": "Língua Portuguesa|Ensino Fundamental"},
    {"nome": "Arte", "area": "Linguagens",
     "anos": ANOS_FUNDAMENTAL, "materia": "Arte|Ensino Fundamental"},
    {"nome": "Educação Física", "area": "Linguagens",
     "anos": ANOS_FUNDAMENTAL, "materia": "Educação Física|Ensino Fundamental"},
    {"nome": "Língua Inglesa", "area": "Linguagens",
     "anos": ANOS_FINAIS, "materia": "Língua Inglesa|Ensino Fundamental"},
    # --- Matemática ---
    {"nome": "Matemática", "area": "Matemática",
     "anos": ANOS_FUNDAMENTAL, "materia": "Matemática|Ensino Fundamental"},
    # --- Ciências da Natureza ---
    {"nome": "Ciências", "area": "Ciências da Natureza",
     "anos": ANOS_FUNDAMENTAL, "materia": "Ciências|Ensino Fundamental"},
    # --- Ciências Humanas ---
    {"nome": "História", "area": "Ciências Humanas",
     "anos": ANOS_FUNDAMENTAL, "materia": "História|Ensino Fundamental"},
    {"nome": "Geografia", "area": "Ciências Humanas",
     "anos": ANOS_FUNDAMENTAL, "materia": "Geografia|Ensino Fundamental"},
    # --- Ensino Religioso ---
    {"nome": "Ensino Religioso", "area": "Ensino Religioso",
     "anos": ANOS_FUNDAMENTAL, "materia": "Ensino Religioso|Ensino Fundamental"},
]

AREAS_NOMES = {area["nome"] for area in AREAS}


# ==============================================================================
# UNIDADES TEMÁTICAS E OBJETOS DE CONHECIMENTO
# ==============================================================================

def unidade_tematica(componente, nome, anos_turmas, objetos=None, codigo=None):
    """Unidade temática de um componente (com objetos de conhecimento opcionais)."""
    return {
        "assunto": componente,
        "nome": nome,
        "codigo": codigo or (componente.lower() + "-" + nome.lower()),
        "anos": anos_turmas,
        "ordem": 0,
        "objetos": objetos or [],
    }


UNIDADES = [
    # ===== MATEMÁTICA - unidades temáticas oficiais (1º ao 9º ano) =====
    unidade_tematica("Matemática", "Números", ANOS_FUNDAMENTAL, objetos=[
        ("Contagem de rotina", (1, 3)),
        ("Quantificação de elementos de uma coleção", (1, 3)),
        ("Leitura e escrita de números", (1, 3)),
        ("Comparação e ordenação de coleções", (1, 3)),
        ("Sistema de numeração decimal", (4, 5)),
        ("Números inteiros: negativos, simétricos e opostos", (6, 7)),
        ("Operações com números naturais e racionais", (6, 9)),
    ]),
    unidade_tematica("Matemática", "Álgebra", ANOS_FUNDAMENTAL, objetos=[
        ("Padrões figurais e numéricos", (1, 5)),
        ("Sequências recursivas e não recursivas", (5, 6)),
        ("Ideia de variável", (6, 7)),
        ("Equações polinomiais do 1º grau", (7, 9)),
    ]),
    unidade_tematica("Matemática", "Geometria", ANOS_FUNDAMENTAL, objetos=[
        ("Localização e movimentação no espaço", (1, 3)),
        ("Figuras geométricas planas", (1, 5)),
        ("Figuras espaciais", (1, 5)),
        ("Ângulos e retas", (4, 7)),
        ("Triângulos e polinômio das somas internas", (8, 9)),
    ]),
    unidade_tematica("Matemática", "Grandezas e Medidas", ANOS_FUNDAMENTAL, objetos=[
        ("Medidas de comprimento, massa e capacidade", (1, 5)),
        ("Sistema monetário e trocas", (1, 5)),
        ("Medidas de área e perímetro", (6, 9)),
    ]),
    unidade_tematica("Matemática", "Probabilidade e Estatística", ANOS_FUNDAMENTAL, objetos=[
        ("Noções de acaso e probabilidade", (1, 5)),
        ("Tabelas e gráficos", (1, 9)),
        ("Análise de dados e amostras", (6, 9)),
    ]),
    # ===== CIÊNCIAS - unidades temáticas oficiais (1º ao 9º ano) =====
    unidade_tematica("Ciências", "Matéria e Energia", ANOS_FUNDAMENTAL, objetos=[
        ("Propriedades e características dos materiais", (1, 3)),
        ("Misturas e transformações", (4, 6)),
        ("Modelos atômicos e periodicidade", (9, 9)),
    ]),
    unidade_tematica("Ciências", "Vida e Evolução", ANOS_FUNDAMENTAL, objetos=[
        ("Corpo humano: hábitos de higiene e saúde", (1, 5)),
        ("Seres vivos e ecossistemas", (4, 7)),
        ("Sexualidade e reprodução humana", (8, 9)),
    ]),
    unidade_tematica("Ciências", "Terra e Universo", ANOS_FUNDAMENTAL, objetos=[
        ("Sistema Solar e movimentos da Terra", (4, 5)),
        ("Astronomia e exploração espacial", (8, 9)),
    ]),
    # ===== LÍNGUA PORTUGUESA - eixos organizadores =====
    unidade_tematica("Língua Portuguesa", "Oralidade", ANOS_FUNDAMENTAL),
    unidade_tematica("Língua Portuguesa", "Leitura", ANOS_FUNDAMENTAL),
    unidade_tematica("Língua Portuguesa", "Escrita", ANOS_FUNDAMENTAL),
    unidade_tematica("Língua Portuguesa", "Conhecimentos linguísticos e gramaticais", ANOS_FUNDAMENTAL),
    unidade_tematica("Língua Portuguesa", "Educação literária", ANOS_FUNDAMENTAL),
    # ===== HISTÓRIA - unidades temáticas representativas por ano =====
    unidade_tematica("História", "Mundo pessoal: meu lugar no mundo", [1, 2]),
    unidade_tematica("História", "A comunidade e seus registros", [2]),
    unidade_tematica("História", "As pessoas e os grupos que compõem a cidade e o município", [3]),
    unidade_tematica("História", "Transformações e permanências nas trajetórias dos grupos humanos", [4]),
    unidade_tematica("História", "Povos e culturas: meu lugar no mundo e meu grupo social", [5]),
    unidade_tematica("História", "História: tempo, espaço e formas de registros", [6]),
    unidade_tematica("História", "A invenção do mundo clássico e o contraponto com outras sociedades", [6]),
    unidade_tematica("História", "O mundo moderno e a conexão entre sociedades africanas, americanas e europeias", [7]),
    unidade_tematica("História", "O Brasil no século XIX", [8]),
    unidade_tematica("História", "O Brasil e o mundo na virada do século XX ao XXI", [9]),
    # ===== GEOGRAFIA - unidades temáticas representativas =====
    unidade_tematica("Geografia", "O sujeito e seu lugar no mundo", anos(1 - 3)),
    unidade_tematica("Geografia", "Conexões e escalas", anos(4 - 9)),
    unidade_tematica("Geografia", "Mundo do trabalho", anos(5 - 9)),
    unidade_tematica("Geografia", "Formas de representação e pensamento espacial", ANOS_FUNDAMENTAL),
    unidade_tematica("Geografia", "Natureza, ambientes e qualidade de vida", ANOS_FUNDAMENTAL),
    # ===== ARTE - unidades temáticas (linguagens artísticas) =====
    unidade_tematica("Arte", "Artes visuais", ANOS_FUNDAMENTAL),
    unidade_tematica("Arte", "Dança", ANOS_FUNDAMENTAL),
    unidade_tematica("Arte", "Música", ANOS_FUNDAMENTAL),
    unidade_tematica("Arte", "Teatro", ANOS_FUNDAMENTAL),
    # ===== EDUCAÇÃO FÍSICA - unidades temáticas oficiais =====
    unidade_tematica("Educação Física", "Brincadeiras e jogos", ANOS_FUNDAMENTAL),
    unidade_tematica("Educação Física", "Esportes", ANOS_FUNDAMENTAL),
    unidade_tematica("Educação Física", "Ginásticas", ANOS_FUNDAMENTAL),
    unidade_tematica("Educação Física", "Danças", ANOS_FUNDAMENTAL),
    unidade_tematica("Educação Física", "Lutas", ANOS_FUNDAMENTAL),
    unidade_tematica("Educação Física", "Práticas corporais de aventura", ANOS_FUNDAMENTAL),
    # ===== LÍNGUA INGLESA - eixos organizadores (anos finais) =====
    unidade_tematica("Língua Inglesa", "Oralidade", ANOS_FINAIS),
    unidade_tematica("Língua Inglesa", "Leitura", ANOS_FINAIS),
    unidade_tematica("Língua Inglesa", "Escrita", ANOS_FINAIS),
    unidade_tematica("Língua Inglesa", "Conhecimentos Linguísticos", ANOS_FINAIS),
    unidade_tematica("Língua Inglesa", "Dimensão Intercultural", ANOS_FINAIS),
    # ===== ENSINO RELIGIOSO - unidades temáticas =====
    unidade_tematica("Ensino Religioso", "Identidades e alteridades", ANOS_FUNDAMENTAL),
    unidade_tematica("Ensino Religioso", "Manifestações religiosas e culturais", ANOS_FUNDAMENTAL),
    unidade_tematica("Ensino Religioso", "Crenças religiosas e filosofias de vida", ANOS_FUNDAMENTAL),
]


# ==============================================================================
# HABILIDADES - AMOSTRA (códigos oficiais, resumos fiéis do texto publicado)
# ==============================================================================

def habilidade(componente, unidade, codigo, resumo, natureza="habilidade", ano=None):
    """Habilidade/objetivo vinculado a uma unidade temática do componente."""
    return {
        "componente": componente,
        "unidade": unidade,
        "codigo": codigo,
        "descricao": resumo,
        "natureza": natureza,
        "ano": ano,
    }


HABILIDADES = [
    # ----- Matemática (códigos EF<ano>MA<nn>, anos 1, 2, 6, 7) -----
    habilidade("Matemática", "Matemática|Números", "EF01MA01", "Utilizar números naturais como indicador de quantidade ou de ordem em diferentes situações cotidianas.", ano=1),
    habilidade("Matemática", "Matemática|Números", "EF01MA02", "Contar de maneira exata ou aproximada, utilizando diferentes estratégias como o pareamento e outros agrupamentos.", ano=1),
    habilidade("Matemática", "Matemática|Números", "EF01MA03", "Estimar e comparar quantidades de objetos de dois conjuntos, por estimativa e/ou por correspondência.", ano=1),
    habilidade("Matemática", "Matemática|Números", "EF01MA04", "Contar a quantidade de objetos de coleções até 100 unidades e apresentar o resultado por registros verbais e simbólicos.", ano=1),
    habilidade("Matemática", "Matemática|Números", "EF02MA01", "Comparar e ordenar números naturais pela compreensão de características do sistema de numeração decimal (valor posicional e função do zero).", ano=2),
    habilidade("Matemática", "Matemática|Números", "EF02MA03", "Comparar quantidades de objetos de dois conjuntos, por estimativa e/ou por correspondência.", ano=2),
    habilidade("Matemática", "Matemática|Números", "EF02MA05", "Compor e decompor números naturais de até três ordens, com suporte de material manipulável, para expressar quantidades e utilizações de agrupamentos.", ano=2),
    habilidade("Matemática", "Matemática|Números", "EF06MA01", "Comparar, ordenar, ler e representar os números naturais e racionais em sua forma decimal, por meio da reta numérica.", ano=6),
    habilidade("Matemática", "Matemática|Números", "EF06MA07", "Compreender, comparar e ordenar frações associadas às ideias de partes de inteiros, resultado da divisão, razão e operador.", ano=6),
    habilidade("Matemática", "Matemática|Números", "EF07MA01", "Resolver e elaborar problemas com números naturais, envolvendo as noções de divisor e de múltiplo.", ano=7),
    # ----- Língua Portuguesa (anos iniciais: EF15LP/EF0nLP; finais: EF69LP) -----
    habilidade("Língua Portuguesa", "Língua Portuguesa|Conhecimentos linguísticos e gramaticais", "EF01LP01", "Identificar cada letra do alfabeto e nomeá-las na ordem em que aparecem.", ano=1),
    habilidade("Língua Portuguesa", "Língua Portuguesa|Escrita", "EF01LP02", "Escrever, espontaneamente ou por ditado, palavras e frases de forma alfabética, usando letras/grafemas que representem fonemas.", ano=1),
    habilidade("Língua Portuguesa", "Língua Portuguesa|Leitura", "EF15LP03", "Localizar informação explícita em textos.", ano=None),
    habilidade("Língua Portuguesa", "Língua Portuguesa|Leitura", "EF15LP04", "Identificar o efeito de sentido produzido pelo uso de recursos expressivos gráfico-visuais em textos multissemióticos.", ano=None),
    habilidade("Língua Portuguesa", "Língua Portuguesa|Leitura", "EF69LP01", "Diferenciar liberdade de expressão de discursos de ódio, mobilizando recursos argumentativos diante de fake news.", ano=None),
    habilidade("Língua Portuguesa", "Língua Portuguesa|Oralidade", "EF69LP02", "Analisar os gêneros textuais presentes em práticas contemporâneas de linguagem, como posts, podcasts e vídeos.", ano=None),
    # ----- Ciências (códigos EF0nCI, EF6nCI...) -----
    habilidade("Ciências", "Ciências|Matéria e Energia", "EF01CI01", "Comparar características de diferentes materiais presentes em objetos de uso cotidiano (dureza, textura, transparência, densidade etc.).", ano=1),
    habilidade("Ciências", "Ciências|Vida e Evolução", "EF01CI02", "Localizar, nomear e representar graficamente (por meio de desenhos) partes do corpo humano.", ano=1),
    habilidade("Ciências", "Ciências|Matéria e Energia", "EF06CI01", "Classificar como homogênea ou heterogênea a mistura de dois ou mais materiais (água e sal, água e óleo, água e areia etc.).", ano=6),
    habilidade("Ciências", "Ciências|Matéria e Energia", "EF06CI04", "Associar a produção de medicamentos e outros materiais sintéticos ao desenvolvimento científico e tecnológico.", ano=6),
    # ----- História -----
    habilidade("História", "História|História: tempo, espaço e formas de registros", "EF06HI01", "Identificar as diferentes formas de compreensão da noção de tempo e de periodização dos processos históricos.", ano=6),
    habilidade("História", "História|A comunidade e seus registros", "EF02HI01", "Reconhecer espaços de sociabilidade e identificar os motivos que aproximam e separam as pessoas em diferentes espaços sociais.", ano=2),
    habilidade("História", "História|Mundo pessoal: meu lugar no mundo", "EF01HI01", "Identificar aspectos do seu histórico de vida e as influências do convívio familiar e escolar em sua formação.", ano=1),
    # ----- Geografia -----
    habilidade("Geografia", "Geografia|Conexões e escalas", "EF06GE01", "Comparar modificações das paisagens no lugar em que se vive, articulando a escala local e a mundial.", ano=6),
    habilidade("Geografia", "Geografia|O sujeito e seu lugar no mundo", "EF01GE01", "Descrever características observadas de seus lugares de vivência (moradia, escola etc.) e identificar semelhanças e diferenças.", ano=1),
    habilidade("Geografia", "Geografia|Formas de representação e pensamento espacial", "EF04GE01", "Selecionar, em seus lugares de vivência, exemplos de transformações e produções humanas como resultado das relações sociedade-natureza.", ano=4),
    # ----- Língua Inglesa (anos finais) -----
    habilidade("Língua Inglesa", "Língua Inglesa|Oralidade", "EF06LI01", "Interagir em situações de intercâmbio oral, utilizando expressões e vocabulário básicos, com apoio de recursos imagéticos e auditivos.", ano=6),
    habilidade("Língua Inglesa", "Língua Inglesa|Leitura", "EF06LI09", "Localizar informações específicas em texto de interesse para a compreensão.", ano=6),
    habilidade("Língua Inglesa", "Língua Inglesa|Oralidade", "EF07LI01", "Participar de troca de ideias e de informações, respeitando a vez de fala e a organização das pessoas em diferentes situações de interação.", ano=7),
    # ----- Arte -----
    habilidade("Arte", "Arte|Artes visuais", "EF15AR01", "Identificar e apreciar formas distintas das artes visuais, cultivando a percepção, o imaginário e a capacidade de simbolizar.", ano=None),
    habilidade("Arte", "Arte|Artes visuais", "EF15AR04", "Experimentar diferentes formas de expressão artística (desenho, pintura, colagem, dobradura etc.), fazendo uso sustentável de materiais.", ano=None),
    # ----- Educação Física -----
    habilidade("Educação Física", "Educação Física|Brincadeiras e jogos", "EF12EF01", "Experimentar, fruir e recriar diferentes brincadeiras e jogos da cultura popular presentes no contexto comunitário e regional.", ano=None),
    habilidade("Educação Física", "Educação Física|Brincadeiras e jogos", "EF35EF01", "Experimentar e fruir brincadeiras e jogos populares do Brasil e do mundo, valorizando a importância dessas práticas.", ano=None),
    # ----- Ensino Religioso -----
    habilidade("Ensino Religioso", "Ensino Religioso|Identidades e alteridades", "EF01ER01", "Identificar e acolher sentimentos, lembranças, memórias e saberes de cada um nas práticas respeitosas de convivência.", ano=1),
    habilidade("Ensino Religioso", "Ensino Religioso|Identidades e alteridades", "EF01ER02", "Reconhecer que o seu nome e o das demais pessoas os identificam e os diferenciam.", ano=1),
]

# Expõe os "anos" das unidades (para uso em serialização/consultas)
UNIDADES_ANOS = {u["nome"]: u["anos"] for u in UNIDADES}


def estruturar():
    """Monta o dict relacional comum consumido pelo importador base."""
    objetos_flat = []
    for unidade in UNIDADES:
        for nome_objeto, faixa in unidade.get("objetos", []):
            objetos_flat.append({
                "assunto": unidade["assunto"],
                "pai": f"{unidade['assunto']}|{unidade['nome']}",
                "nome": nome_objeto,
                "codigo": "",
                "anos": list(range(faixa[0], faixa[1] + 1)) if isinstance(faixa, tuple) else faixa,
                "ordem": 0,
            })

    unidades_flat = [
        {
            "assunto": u["assunto"],
            "pai": None,
            "nome": u["nome"],
            "codigo": u["codigo"],
            "anos": u["anos"],
            "ordem": u["ordem"],
        }
        for u in UNIDADES
    ]

    assuntos = [
        {
            "curriculo": "bncc-fundamental",
            "etapa": None,
            "area": c["area"],
            "nome": c["nome"],
            "codigo": "comp-" + c["nome"].split()[0].lower(),
            "descricao": c["nome"],
            "ordem": ordem,
            "materia": c.get("materia"),
        }
        for ordem, c in enumerate(COMPONENTES, start=1)
    ]

    objetivos = [
        {
            "unidade": h["unidade"],
            "codigo": h["codigo"],
            "descricao": h["descricao"],
            "natureza": h["natureza"],
            "ano": h["ano"],
        }
        for h in HABILIDADES
    ]

    return {
        "fonte": {
            "codigo": "bncc",
            "nome": "BNCC - Base Nacional Comum Curricular",
            "tipo": "oficial",
            "url": "https://www.gov.br/mec/pt-br/assuntos/educacao-infantil-e-ensino-fundamental/base-nacional-comum-curricular",
            "versao": "2018-04-17 (homologação)",
            "nota_uso": "Curadoria de referência: estrutura completa e amostra de habilidades publicadas.",
        },
        "niveis": [
            {"codigo": "fundamental", "nome": "Ensino Fundamental", "ordem": 2},
        ],
        "curriculos": [
            {
                "codigo": "bncc-fundamental",
                "nome": "BNCC - Ensino Fundamental",
                "nivel": "fundamental",
                "curso": None,
                "versao": "2018",
                "vigente_de": "2018-01-01",
                "status": "ativo",
                "eh_padrao": True,
                "descricao": "Currículo de referência do Ensino Fundamental (BNCC).",
            },
        ],
        "etapas": [
            {"curriculo": "bncc-fundamental", "nome": f"{n}º ano", "tipo": "ano", "sequencia": n}
            for n in ANOS_FUNDAMENTAL
        ],
        "areas": AREAS,
        "assuntos": assuntos,
        "unidades": unidades_flat + objetos_flat,
        "objetivos": objetivos,
    }


if __name__ == "__main__":  # pragma: no cover
    dados = estruturar()
    print("componentes:", len(dados["assuntos"]))
    print("unidades:", len(dados["unidades"]))
    print("objetivos:", len(dados["objetivos"]))
    print("etapas:", len(dados["etapas"]))