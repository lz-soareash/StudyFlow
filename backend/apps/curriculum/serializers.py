"""
Serializers do app Curriculum - EstudoFlow.

Converte modelos de currículo em dicionários JSON para a API.
Padrão: funções serializer_* retornando dicts (conforme código existente).
"""


def serializer_educacao_nivel(nivel):
    """Serializa um EducationLevel."""
    return {
        "id": nivel.id,
        "codigo": nivel.codigo,
        "nome": nivel.nome,
        "ordem": nivel.ordem,
    }


def serializer_fonte_curricular(fonte):
    """Serializa um CurriculumSource."""
    return {
        "id": fonte.id,
        "codigo": fonte.codigo,
        "nome": fonte.nome,
        "tipo": fonte.tipo,
        "versao": fonte.versao,
        "url": fonte.url,
        "ativo": fonte.ativo,
    }


def serializer_instituicao(inst):
    """Serializa uma Institution (Ensino Superior)."""
    return {
        "id": inst.id,
        "nome": inst.nome,
        "sigla": inst.sigla,
        "tipo": inst.tipo,
        "uf": inst.uf,
        "cidade": inst.cidade,
        "url": inst.url,
    }


def serializer_curso(curso):
    """Serializa um Course (Ensino Superior)."""
    return {
        "id": curso.id,
        "instituicao": serializer_instituicao(curso.instituicao),
        "nome": curso.nome,
        "grau": curso.grau,
        "duracao_semestres": curso.duracao_semestres,
    }


def serializer_curriculo(curriculo):
    """Serializa um Curriculum com dados básicos."""
    return {
        "id": curriculo.id,
        "codigo": curriculo.codigo,
        "nome": curriculo.nome,
        "descricao": curriculo.descricao,
        "nivel": serializer_educacao_nivel(curriculo.nivel),
        "fonte": serializer_fonte_curricular(curriculo.fonte),
        "curso": serializer_curso(curriculo.curso) if curriculo.curso else None,
        "versao": curriculo.versao,
        "status": curriculo.status,
        "eh_padrao": curriculo.eh_padrao,
    }


def serializer_curriculo_completo(curriculo):
    """Serializa um Curriculum com etapas e assuntos (para detalhe)."""
    etapas = [
        {
            "id": e.id,
            "nome": e.nome,
            "tipo": e.tipo,
            "sequencia": e.sequencia,
            "ordem": e.ordem,
        }
        for e in curriculo.etapas.all()
    ]

    assuntos = [
        {
            "id": a.id,
            "nome": a.nome,
            "area": a.area.nome if a.area else None,
            "etapa": a.etapa.nome if a.etapa else None,
        }
        for a in curriculo.assuntos.all()
    ]

    return {
        **serializer_curriculo(curriculo),
        "etapas": etapas,
        "assuntos": assuntos,
    }


def serializer_etapa_academica(etapa):
    """Serializa uma AcademicStage."""
    return {
        "id": etapa.id,
        "curriculo_id": etapa.curriculo_id,
        "curriculo_nome": etapa.curriculo.nome,
        "nome": etapa.nome,
        "tipo": etapa.tipo,
        "sequencia": etapa.sequencia,
        "ordem": etapa.ordem,
    }


def serializer_unidade(unidade):
    """Serializa uma CurriculumUnit."""
    return {
        "id": unidade.id,
        "assunto": unidade.assunto.nome,
        "nome": unidade.nome,
        "codigo": unidade.codigo,
        "anos": unidade.anos,
        "ordem": unidade.ordem,
        "objetivos_count": unidade.objetivos.count(),
    }


def serializer_objetivo(objetivo):
    """Serializa um LearningObjective."""
    return {
        "id": objetivo.id,
        "unidade_nome": objetivo.unidade.nome,
        "codigo": objetivo.codigo,
        "descricao": objetivo.descricao,
        "natureza": objetivo.natureza,
        "ano": objetivo.ano,
    }


def serializer_assunto(assunto):
    """Serializa um CurriculumSubject com unidades."""
    unidades = [
        serializer_unidade(u) for u in assunto.unidades.all()
    ]
    return {
        "id": assunto.id,
        "nome": assunto.nome,
        "area": assunto.area.nome if assunto.area else None,
        "materia_id": assunto.materia_id,
        "unidades": unidades,
    }