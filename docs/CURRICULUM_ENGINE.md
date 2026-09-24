# Curriculum Engine — StudyFlow

Módulo de currículos educacionais. Fornece a estrutura curricular (níveis, etapas, matérias, unidades e habilidades) usada pelo StudyFlow para personalizar o conteúdo do estudante.

## Princípio fundamental

```
CURRÍCULO  ≠  CONTEÚDO GERADO PELA IA
```

O currículo vem de **fontes oficiais ou dados curados** (BNCC, currículos de redes, matrizes de instituições). A estrutura curricular **não é inventada** pelo sistema — ela é importada, versionada e rastreada.

## Arquitetura

```
backend/apps/curriculum/
├── models.py           # 10 modelos Django (EducationLevel, Curriculum, etc.)
├── admin.py            # Registro no painel admin
├── serializers.py      # Serializadores para a API
├── views.py            # Endpoints REST (curricula, institutions, courses)
├── urls.py             # Rotas da API
├── tests.py            # 34 testes
├── dados/
│   └── bncc_fundamental.py  # Dados curados BNCC (estrutura + amostra)
├── importers/
│   ├── base.py              # Importador base (idempotente, dry-run)
│   ├── bncc.py              # Importador BNCC Fundamental
│   ├── curriculo_sp.py      # Importador Currículo SP (EM)
│   └── higher_education.py  # Importador Ensino Superior (demo)
├── management/
│   └── commands/
│       └── importar_curriculo.py  # Management command
└── migrations/
    └── 0001_initial.py     # Migração dos 10 modelos
```

## Modelos

### Hierarquia (Fundamental / Médio)

```
EducationLevel (Ensino Fundamental / Médio / Superior)
  └── Curriculum (versão com fonte, vigência e status)
        ├── AcademicStage (ano/série ou semestre)
        └── CurriculumSubject (matéria/disciplina)
              ├── CurriculumUnit (unidade temática → objeto de conhecimento)
              └── LearningObjective (habilidade, ex: EF01MA01)
```

### Ensino Superior

```
Institution → Course → Curriculum → AcademicStage (semestre)
  → CurriculumSubject (disciplina) → CurriculumUnit (tópicos)
```

### Integração com o sistema atual

```
CurriculumSubject.materia  →  FK Materia (apps.core)
```

O currículo define a estrutura; a **Materia** é a entidade usada pela aplicação (aulas e exercícios continuam vinculados ao sistema existente).

## Importação de dados

### Management command

```bash
# BNCC Fundamental (dados curados)
python manage.py importar_curriculo --fonte bncc

# Currículo SP - Ensino Médio (estrutura de referência)
python manage.py importar_curriculo --fonte sp

# Ensino Superior (demo FIAP)
python manage.py importar_curriculo --fonte superior

# Dry-run (simula sem gravar)
python manage.py importar_curriculo --fonte bncc --dry-run

# Arquivo JSON personalizado
python manage.py importar_curriculo --arquivo meu_curriculo.json
```

### Idempotência

Executar a mesma importação duas vezes **não cria duplicatas**. O sistema usa identificadores naturais (código oficial, combinações estáveis) com `get_or_create`.

### Dry-run

Com `--dry-run`, nada é gravado. O relatório mostra o que seria importado:

```
Simulação (dry-run) - Fonte: bncc · Registros: 137 · Criados: 137 · Atualizados: 0 · Pulados: 0 · Erros: 0
```

### Formato relacional (JSON)

Para importar via `--arquivo`, o JSON deve seguir o formato:

```json
{
  "fonte": {"codigo": "minha-fonte", "nome": "...", "tipo": "oficial"},
  "niveis": [{"codigo": "fundamental", "nome": "Ensino Fundamental", "ordem": 2}],
  "curriculos": [{"codigo": "meu-curriculo", "nome": "...", "nivel": "fundamental"}],
  "etapas": [{"curriculo": "meu-curriculo", "nome": "1º ano", "tipo": "ano", "sequencia": 1}],
  "areas": [{"codigo": "mat", "nome": "Matemática"}],
  "assuntos": [{"curriculo": "meu-curriculo", "nome": "Matemática", "area": "Matemática"}],
  "unidades": [{"assunto": "Matemática", "nome": "Números", "anos": [1,2,3]}],
  "objetivos": [{"unidade": "Matemática|Números", "codigo": "EF01MA01", "descricao": "..."}]
}
```

## API

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/curricula/` | Lista currículos ativos (`?nivel=`, `?curso=`) |
| GET | `/api/curricula/{id}/` | Detalhe do currículo (com etapas e assuntos) |
| GET | `/api/curricula/subjects/` | Matérias curriculares (`?curriculum=`, `?etapa=`, `?area=`) |
| GET | `/api/curricula/topics/` | Tópicos/unidades (`?subject=`, `?curriculum=`) |
| GET | `/api/institutions/` | Instituições de ensino superior |
| GET | `/api/courses/` | Cursos (`?institution=`) |
| GET/PUT | `/api/perfil/` | Perfil com `curriculum_id` / `etapa_academica_id` |

## Frontend

A página `curriculo.html` oferece um wizard de seleção progressiva:

1. **Nível** → Fundamental / Médio / Superior
2. **Currículo** → (Fund/Médio: lista | Superior: instituição → curso)
3. **Etapa** → ano/série ou semestre → salva no perfil

## Adicionar uma nova fonte

1. Criar `apps/curriculum/importers/minha_fonte.py` com classe herdando `ImportadorCurriculoBase`
2. Implementar `dados()` retornando o dict relacional
3. Adicionar opção no management command (dicionário `FONTES`)
4. Rodar: `python manage.py importar_curriculo --fonte minha_fonte`

## Adicionar uma instituição (Superior)

1. Importar via JSON ou criar manualmente no admin
2. Criar `Institution` → `Course` → `Curriculum` → `AcademicStage` (semestres)
3. Criar `CurriculumSubject` (disciplinas) → `CurriculumUnit` (tópicos)

## Segurança

- **Nunca** armazenar credenciais do Sala do Futuro ou tokens pessoais
- **Nunca** expor endpoint público de importação
- Importação apenas via management command autorizado ou admin
- Logs não contêm dados sensíveis

## Dados curados (BNCC Fundamental)

O módulo inclui uma amostra curada da BNCC:

- **137 registros**: fonte, nível, currículo, 9 etapas (1º-9º ano), 5 áreas, 9 componentes, 32 unidades temáticas, 34 habilidades
- **Habilidades reais**: códigos oficiais (EF01MA01, EF15LP03, EF06CI01, etc.) com resumos fiéis
- **Fonte**: dados iniciais para demonstração; importação completa exige arquivos oficiais via `--arquivo`
