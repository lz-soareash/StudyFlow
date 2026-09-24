"""
Importador base do Curriculum Engine.

Define a abstração comum para todos os importadores de currículo:

- Rastreabilidade: toda importação cria/obtém um CurriculumSource.
- Idempotência: usa identificadores naturais (código oficial, combinações
  estáveis) — executar a mesma importação duas vezes nunca cria duplicatas.
- Dry-run: com --dry-run nada é gravado; o importador calcula os contadores
  "planejados" (criar/atualizar/pular) mostrando o que seria importado.
- Relatório/logs: contadores úteis (registros, criados, atualizados,
  pulados, erros) sem registrar senhas, tokens ou dados pessoais.

Chaves de referência (mapas em memória), no formato relacional comum:

    assuntos : "curriculo|nome"           (referenciado como nome simples)
    unidades: "assunto|nome"              (referenciado por essa chave)
    cursos  : "instituicao|nome"

Premissa documentada: dentro de uma execução, os nomes de "assunto"
(componente/eixo) são únicos por currículo.
"""

from dataclasses import dataclass, field

from django.db import transaction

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


# ==============================================================================
# RELATÓRIO DE IMPORTAÇÃO
# ==============================================================================


@dataclass
class RelatorioImportacao:
    """Contadores do resultado de uma importação."""

    fonte_codigo: str = ""
    registros: int = 0
    criados: int = 0
    atualizados: int = 0
    pulados: int = 0
    erros: int = 0
    dry_run: bool = False
    mensagens: list = field(default_factory=list)

    def to_dict(self):
        return {
            "fonte": self.fonte_codigo,
            "dry_run": self.dry_run,
            "registros": self.registros,
            "criados": self.criados,
            "atualizados": self.atualizados,
            "pulados": self.pulados,
            "erros": self.erros,
        }

    def resumo(self):
        prefixo = "Simulação (dry-run) - " if self.dry_run else ""
        return (
            f"{prefixo}Fonte: {self.fonte_codigo} · Registros: {self.registros} · "
            f"Criados: {self.criados} · Atualizados: {self.atualizados} · "
            f"Pulados: {self.pulados} · Erros: {self.erros}"
        )


# ==============================================================================
# IMPORTADOR BASE
# ==============================================================================


class ImportadorCurriculoBase:
    """Abstração comum para importadores de currículo (BNCC, SP, Superior)."""

    fonte_codigo = ""
    fonte_nome = ""
    fonte_tipo = "oficial"
    fonte_url = ""
    fonte_versao = ""
    fonte_nota_uso = ""

    def __init__(self, dry_run=False, stdout=None):
        self.dry_run = bool(dry_run)
        self.stdout = stdout or (lambda linha: print(linha))
        self.relatorio = RelatorioImportacao(fonte_codigo=self.fonte_codigo, dry_run=self.dry_run)

    # -- interface ------------------------------------------------------------
    def dados(self):
        raise NotImplementedError("Subclasse deve implementar dados().")

    def executar(self):
        self.registrar("Curriculum import started")
        self.registrar(f"Source: {self.fonte_nome or self.fonte_codigo}")
        dados = self.dados()
        importar_estrutura_relacional(self, dados)
        self.registrar(self.relatorio.resumo())
        return self.relatorio

    # -- auxiliares -----------------------------------------------------------
    def registrar(self, linha):
        self.relatorio.mensagens.append(str(linha))
        self.stdout(str(linha))

    def _get_or_create(self, modelo, chaves, valores):
        """
        Idempotente: obtém ou cria usando o identificador natural.

        Em dry-run apenas consulta o banco (nada é gravado). Quando a
        entidade não existe e está em dry-run, retorna um "stub" não
        persistido — preserva a identidade em memória para os contadores e
        para os mapas de referência, sem gravar nada.

        Returns:
            (instancia, criado: bool, alterado: bool)
        """
        self.relatorio.registros += 1

        if not _tem_fk_nao_salva(chaves):
            instancia = modelo.objects.filter(**chaves).first()
            if instancia is not None:
                alterado = any(
                    getattr(instancia, campo) != valor for campo, valor in valores.items()
                )
                if alterado:
                    self.relatorio.atualizados += 1
                    if not self.dry_run:
                        for campo, valor in valores.items():
                            setattr(instancia, campo, valor)
                        instancia.save(update_fields=list(valores.keys()))
                else:
                    self.relatorio.pulados += 1
                return instancia, False, alterado

        if self.dry_run:
            self.relatorio.criados += 1
            return modelo(**chaves, **valores), True, False

        self.relatorio.criados += 1
        return modelo.objects.create(**chaves, **valores), True, False


def _tem_fk_nao_salva(chaves):
    """True se alguma chave FK aponta para instância não persistida (stub)."""
    for valor in chaves.values():
        if valor is not None and hasattr(valor, "_state") and valor.pk is None:
            return True
    return False


# ==============================================================================
# IMPORTADOR RELACIONAL (FORMATO COMUM)
# ==============================================================================


def _obter_ou_ignorar(referencia, mapa, campo):
    """Resolve uma referência textual por chave natural; None se ausente."""
    if not referencia:
        return None
    instancia = mapa.get(referencia)
    if instancia is None:
        raise ValueError(f"Referência '{referencia}' não encontrada ({campo}).")
    return instancia


def _processar(importer, itens, funcao):
    """Executa `funcao(item)` para cada item, contando erros de validação."""
    for item in itens:
        try:
            funcao(item)
        except (KeyError, TypeError, ValueError) as erro:
            importer.relatorio.erros += 1
            importer.registrar(f"Registro inválido ignorado: {erro}")


def importar_estrutura_relacional(importer, dados):
    """
    Importa a estrutura relacional usando identificadores naturais.

    Toda gravação ocorre em uma única transação atômica (exceto em dry-run).
    Usa consultas em lote e mapas em memória para resolver referências sem
    N+1 queries.
    """
    if not dados:
        importer.registrar("Sem dados para importar.")

    with transaction.atomic():
        # --- 1. FONTE (CurriculumSource) ---
        fonte_dados = dados.get("fonte") or {}
        fonte, _, _ = importer._get_or_create(
            CurriculumSource,
            {"codigo": fonte_dados.get("codigo") or importer.fonte_codigo},
            {
                "nome": fonte_dados.get("nome") or importer.fonte_nome,
                "tipo": fonte_dados.get("tipo") or importer.fonte_tipo,
                "url": fonte_dados.get("url") or importer.fonte_url,
                "versao": fonte_dados.get("versao") or importer.fonte_versao,
                "nota_uso": fonte_dados.get("nota_uso") or importer.fonte_nota_uso,
                "ativo": True,
            },
        )

        # --- 2. NÍVEIS DE ENSINO ---
        niveis = {}

        def _criar_nivel(item):
            nivel, _, _ = importer._get_or_create(
                EducationLevel,
                {"codigo": item["codigo"]},
                {"nome": item["nome"], "ordem": item.get("ordem", 0)},
            )
            niveis[item["codigo"]] = nivel

        _processar(importer, dados.get("niveis", []), _criar_nivel)

        # --- 3. INSTITUIÇÕES E CURSOS (Ensino Superior) ---
        instituicoes = {}

        def _criar_instituicao(item):
            inst, _, _ = importer._get_or_create(
                Institution,
                {"nome": item["nome"]},
                {
                    "sigla": item.get("sigla", ""),
                    "tipo": item.get("tipo", ""),
                    "codigo_emec": item.get("codigo_emec", ""),
                    "uf": item.get("uf", ""),
                    "cidade": item.get("cidade", ""),
                    "url": item.get("url", ""),
                },
            )
            instituicoes[item["nome"]] = inst

        _processar(importer, dados.get("instituicoes", []), _criar_instituicao)

        cursos = {}

        def _criar_curso(item):
            instancia = _obter_ou_ignorar(item["instituicao"], instituicoes, "curso.instituicao")
            curso, _, _ = importer._get_or_create(
                Course,
                {"instituicao": instancia, "nome": item["nome"]},
                {
                    "codigo_emec": item.get("codigo_emec", ""),
                    "grau": item.get("grau", ""),
                    "duracao_semestres": item.get("duracao_semestres", 8),
                    "url": item.get("url", ""),
                },
            )
            cursos[f"{instancia.nome}|{item['nome']}"] = curso

        _processar(importer, dados.get("cursos", []), _criar_curso)

        # --- 4. ÁREAS DO CONHECIMENTO ---
        areas = {}

        def _criar_area(item):
            area, _, _ = importer._get_or_create(
                SubjectArea,
                {"nome": item["nome"]},
                {"codigo": item.get("codigo", ""), "descricao": item.get("descricao", "")},
            )
            areas[item["nome"]] = area

        _processar(importer, dados.get("areas", []), _criar_area)

        # --- 5. CURRÍCULOS ---
        curriculos = {}

        def _criar_curriculo(item):
            nivel = _obter_ou_ignorar(item["nivel"], niveis, "curriculo.nivel")
            curso = cursos.get(item["curso"]) if item.get("curso") else None
            curriculo, _, _ = importer._get_or_create(
                Curriculum,
                {"codigo": item["codigo"]},
                {
                    "nome": item["nome"],
                    "descricao": item.get("descricao", ""),
                    "nivel": nivel,
                    "fonte": fonte,
                    "curso": curso,
                    "versao": item.get("versao", ""),
                    "vigente_de": _data(item.get("vigente_de")),
                    "vigente_ate": _data(item.get("vigente_ate")),
                    "status": item.get("status", "ativo"),
                    "eh_padrao": bool(item.get("eh_padrao", False)),
                },
            )
            curriculos[item["codigo"]] = curriculo

        _processar(importer, dados.get("curriculos", []), _criar_curriculo)

        # --- 6. ETAPAS ACADÊMICAS (ano/série/semestre) ---
        etapas = {}

        def _criar_etapa(item):
            curriculo = _obter_ou_ignorar(item["curriculo"], curriculos, "etapa.curriculo")
            sequencia = int(item.get("sequencia", 0))
            etapa, _, _ = importer._get_or_create(
                AcademicStage,
                {"curriculo": curriculo, "ordem": sequencia},
                {"nome": item["nome"], "tipo": item.get("tipo", "ano"), "sequencia": sequencia},
            )
            etapas[f"{item['curriculo']}|{sequencia}"] = etapa

        _processar(importer, dados.get("etapas", []), _criar_etapa)

        # --- 7. MATÉRIAS CURRICULARES (CurriculumSubject) ---
        assuntos = {}
        assuntos_por_nome = {}

        def _criar_assunto(item):
            curriculo = _obter_ou_ignorar(item["curriculo"], curriculos, "assunto.curriculo")
            etapa = None
            if item.get("etapa"):  # sequência da etapa
                etapa = etapas.get(f"{item['curriculo']}|{item['etapa']}")
            area = areas.get(item.get("area")) if item.get("area") else None
            materia = _vincular_materia(item.get("materia"), curriculo)
            assunto, _, _ = importer._get_or_create(
                CurriculumSubject,
                {"curriculo": curriculo, "etapa": etapa, "nome": item["nome"]},
                {
                    "area": area,
                    "codigo": item.get("codigo", ""),
                    "descricao": item.get("descricao", ""),
                    "ordem": int(item.get("ordem", 0)),
                    "materia": materia,
                },
            )
            assuntos[f"{item['curriculo']}|{item['nome']}"] = assunto
            assuntos_por_nome.setdefault(item["nome"], assunto)

        _processar(importer, dados.get("assuntos", []), _criar_assunto)

        # --- 8. UNIDADES CURRICULARES / TÓPICOS ---
        unidades = {}

        def _criar_unidade(item):
            ref_assunto = item["assunto"]
            assunto = assuntos_por_nome.get(ref_assunto)
            if assunto is None:
                raise ValueError(f"Assunto '{ref_assunto}' não encontrado (unidade.assunto).")

            pai = unidades.get(item["pai"]) if item.get("pai") else None
            unidade, _, _ = importer._get_or_create(
                CurriculumUnit,
                {"assunto": assunto, "nome": item["nome"]},
                {
                    "pai": pai,
                    "codigo": item.get("codigo", ""),
                    "descricao": item.get("descricao", ""),
                    "anos": item.get("anos", []) or [],
                    "ordem": int(item.get("ordem", 0)),
                },
            )
            chave_unidade = f"{assunto.nome}|{item['nome']}"
            unidades[chave_unidade] = unidade
            unidades.setdefault(item["nome"], unidade)

        _processar(importer, dados.get("unidades", []), _criar_unidade)

        # --- 9. OBJETIVOS / HABILIDADES ---
        def _criar_objetivo(item):
            ref = item["unidade"]
            unidade = unidades.get(ref)
            if unidade is None:
                unidade = unidades.get(_sep_primeiro(item["unidade"])[0])
            if unidade is None:
                raise ValueError(f"Unidade '{ref}' não encontrada (objetivo.unidade).")
            importer._get_or_create(
                LearningObjective,
                {"unidade": unidade, "codigo": item["codigo"]},
                {
                    "descricao": item["descricao"],
                    "natureza": item.get("natureza", "habilidade"),
                    "ano": item.get("ano"),
                },
            )

        _processar(importer, dados.get("objetivos", []), _criar_objetivo)


# Mapa: código do nível curricular → string de `nivel` usada pelas Materias
_NIVEL_PARA_MATERIA = {
    "fundamental": "Ensino Fundamental",
    "medio": "Ensino Médio",
    "superior": "Ensino Superior",
}

# Mapa de aliases: nomes da BNCC/currículos → nomes reais das Materias no seed
_ALIASES_MATERIA = {
    "Língua Portuguesa": "Português",
    "Arte": "Artes",
    "Língua Inglesa": "Inglês",
}


def _vincular_materia(referencia, curriculo):
    """Vínculo opcional de CurriculumSubject -> Materia (nome|nível)."""
    from apps.core.models import Materia

    if not referencia:
        return None
    nome_materia, nivel_informado = _sep_primeiro(referencia)
    # Aplica alias (ex: "Língua Portuguesa" → "Português")
    nome_materia = _ALIASES_MATERIA.get(nome_materia, nome_materia)
    if not nivel_informado and curriculo:
        nivel_informado = _NIVEL_PARA_MATERIA.get(curriculo.nivel.codigo, "")
    filtro = {"nome": nome_materia}
    if nivel_informado:
        filtro["nivel"] = nivel_informado
    return Materia.objects.filter(**filtro).first()


def _sep_primeiro(valor, separador="|"):
    """Extrai 'a' de 'a|b' (ou o próprio valor)."""
    if not isinstance(valor, str):
        return "", ""
    partes = valor.split(separador)
    return partes[0].strip(), (partes[1].strip() if len(partes) > 1 else "")


def _data(valor):
    """Normaliza 'YYYY-MM-DD' para date (evita falso-update em comparacões)."""
    if isinstance(valor, str):
        try:
            from datetime import date
            return date.fromisoformat(valor)
        except ValueError:
            return None
    return valor