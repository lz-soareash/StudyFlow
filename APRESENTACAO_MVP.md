# StudyFlow - Apresentação do MVP

## O que é o StudyFlow?

Plataforma web de estudos com gamificação, revisão espaçada e treino com questões reais do ENEM. Projetada para estudantes do Fundamental ao Superior.

---

## Problema

Estudantes brasileiros enfrentam:
- **Falta de organização**: materiais espalhados, sem trilha de estudo
- **Baixa constância**: sem incentivo para estudar diariamente
- **Revisão ineficiente**: conteúdo esquecido por falta de repetição espaçada
- **Preparação insuficiente para vestibulares**: falta de acesso a questões reais do ENEM

---

## Solução (MVP)

### 1. Trilhas de Aprendizado
- 24 matérias com aulas sequenciadas (82 aulas, 328 exercícios)
- Progressão desbloqueada: a aula seguinte só libera ao concluir a anterior
- Barra de progresso por matéria

### 2. Gamificação
- **XP**: pontos ganhos ao concluir aulas e acertar questões
- **Níveis**: progressão com bônus (+50 XP por nível)
- **Sequência (Streak)**: quantos dias seguidos o estudante pratica
- **Meta diária**: o estudante define quantos XP quer ganhar por dia
- **Conquistas**: 17 badges desbloqueáveis

### 3. Revisão Espaçada (Algoritmo Próprio)
- Errou → revisa **amanhã**
- Acertou 1ª vez → revisa em **+1 dia**
- Acertou 2ª vez → revisa em **+3 dias**
- **3 acertos seguidos** → domínio, sai da revisão

### 4. Vestibular / ENEM
- Questões reais do ENEM via API externa (api.enem.dev)
- Simulados por ano e disciplina
- Cada acerto = +10 XP
- Estatísticas de desempenho por usuário

### 5. Perfil do Estudante
- Login por e-mail (JWT)
- Conta demo ("Ana Demo") para exploração instantânea
- Perfil com histórico de atividade, conquistas e configuração de meta

---

## Stack Técnica

| Camada | Tecnologia |
|--------|------------|
| Backend | Django 6 + Django REST Framework |
| Autenticação | JWT (SimpleJWT) com blacklist |
| Frontend | HTML/CSS/JS puro (servido pelo Django) |
| UI | Bootstrap Icons + fontes Sora/Inter |
| Banco | SQLite (dev) / PostgreSQL (prod) |
| Integração | api.enem.dev (proxy + cache no backend) |

---

## Arquitetura

```
┌─────────────────────────────────────────────────┐
│                   FRONTEND                       │
│  HTML/CSS/JS puro + Bootstrap Icons             │
│  SPA leve: cada página chama função load*()      │
│  Comunicação via api.js (fetch + JWT auto)       │
└──────────────────────┬──────────────────────────┘
                       │ HTTP/JSON
┌──────────────────────▼──────────────────────────┐
│                   BACKEND                        │
│  Django 6 + DRF + SimpleJWT                     │
│  ┌───────────┬──────────┬──────────┬──────────┐ │
│  │ accounts  │   core   │  enem    │curriculum│ │
│  │ User/Auth │Matérias  │Proxy API │BNCC/EM   │ │
│  │ JWT Login │Aulas     │ENEM      │Importação│ │
│  │ Register  │Exercícios│Questões  │Estrutura │ │
│  │ Demo      │Revisões  │Stats     │API       │ │
│  │           │Conquistas│          │          │ │
│  └───────────┴──────────┴──────────┴──────────┘ │
│  SQLite (dev) / PostgreSQL (prod)               │
└─────────────────────────────────────────────────┘
```

---

## Apps do Backend

### `accounts`
- Modelo User customizado (login por e-mail)
- Registro, login, demo, logout
- Perfil com meta diária de XP

### `core`
- Matérias, aulas, exercícios
- Sistema de gamificação (XP, níveis, streak)
- Revisão espaçada
- Conquistas, favoritos, anotações

### `enem`
- Proxy da api.enem.dev
- Treino gamificado com questões reais
- Estatísticas por usuário

### `curriculum`
- Estrutura curricular (BNCC, EM, Superior)
- Importação idempotente com dry-run
- API e wizard de seleção no frontend

---

## Funcionalidades do Frontend

| Página | Função |
|--------|--------|
| `login.html` | Login + botão demo |
| `cadastro.html` | Criação de conta |
| `dashboard.html` | KPIs, matérias, recomendação |
| `materias.html` | Listagem de todas as matérias |
| `materia.html` | Detalhe + trilha de aulas |
| `aula.html` | Conteúdo, favoritar, anotações |
| `exercicios.html` | Quiz com vidas e XP |
| `revisao.html` | Revisão espaçada |
| `enem.html` | Simulados ENEM |
| `conquistas.html` | Badges desbloqueáveis |
| `favoritos.html` | Aulas favoritadas |
| `curriculo.html` | Wizard de currículo |
| `perfil.html` | Perfil e configurações |

---

## API Principal (12+ endpoints)

| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/api/auth/login/` | Login JWT |
| POST | `/api/auth/register/` | Criar conta |
| POST | `/api/auth/demo/` | Conta demo |
| GET | `/api/dashboard/` | KPIs + recomendações |
| GET | `/api/materias/` | Lista matérias |
| GET | `/api/materias/{id}/` | Detalhe matéria |
| POST | `/api/aulas/{id}/concluir/` | Concluir aula (+XP) |
| POST | `/api/exercicios/{id}/responder/` | Responder questão |
| GET | `/api/revisoes/` | Revisões pendentes |
| GET | `/api/conquistas/` | Conquistas |
| GET | `/api/enem/provas/` | Provas ENEM |
| POST | `/api/enem/responder/` | Responder ENEM |

---

## Testes

**102 testes** cobrindo:
- **accounts**: autenticação (registro/login/demo/logout)
- **core**: gamificação (níveis, streak, precisão), revisão espaçada, idempotência, N+1
- **enem**: treino com API externa mockada
- **curriculum**: modelos, importação, API, integração

---

## Dados do MVP

| Métrica | Quantidade |
|---------|-----------|
| Matérias | 24 (Fundamental → Superior) |
| Aulas | 82 |
| Exercícios | 328 |
| Conquistas | 17 |
| Páginas frontend | 13 |
| Endpoints API | 12+ |
| Testes | 102 |

---

## Como Rodar

```bash
cd StudyFlow/backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_studyflow
python manage.py runserver
```

Acesse: `http://127.0.0.1:8000/login.html`
Demo: botão "Explorar com dados de exemplo"

---

## Segurança em Produção

```env
DEBUG=False
SECRET_KEY=chave-secreta
ALLOWED_HOSTS=dominio.com
DATABASE_URL=postgresql://...
```

O projeto se recusa a iniciar sem `SECRET_KEY` e `ALLOWED_HOSTS` quando `DEBUG=False`.

---

## Próximos Passos

1. **Notificações push** para revisões pendentes
2. **Modo offline** com sync posterior
3. **Gamificação social** (ranking entre amigos)
4. **App mobile** (React Native ou Flutter)
5. **Mais fontes de questões** (QR, Obmep, fuvest)
