# StudyFlow

Aplicativo de estudos com gamificação (XP, níveis, streak, conquistas), revisão espaçada e treino com questões reais do ENEM.

## Stack

- **Backend:** Django 6 + Django REST Framework + JWT (SimpleJWT)
- **Frontend:** HTML/CSS/JS puro (servido pelo próprio Django), Bootstrap Icons via CDN, fontes Sora + Inter via Google Fonts
- **Integração:** questões oficiais do ENEM via [api.enem.dev](https://api.enem.dev) (proxy + cache no backend)

## Estrutura

```
studyflow/
├── backend/
│   ├── config/          # settings, urls, wsgi, serve_frontend
│   ├── apps/
│   │   ├── accounts/    # usuário custom (login por e-mail), auth
│   │   ├── core/        # matérias, aulas, exercícios, conquistas, revisões
│   │   ├── curriculum/  # currículos (BNCC, EM, Superior), importação, API
│   │   └── enem/        # proxy da api.enem.dev + treino gamificado
│   ├── requirements.txt
│   └── manage.py
└── frontend/
    ├── login.html, cadastro.html, dashboard.html, materias.html,
    │   materia.html, aula.html, exercicios.html, revisao.html,
    │   conquistas.html, favoritos.html, perfil.html, enem.html,
    │   curriculo.html
    └── assets/
        ├── css/styles.css
        └── js/api.js, app.js
```

## Como rodar

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_studyflow   # popula matérias, aulas, exercícios e conquistas
python manage.py importar_curriculo --fonte bncc   # importa dados curados da BNCC
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/login.html`.

- **Entrar:** crie uma conta em `cadastro.html`
- **Demo:** botão "Explorar com dados de exemplo" na tela de login (usuário Ana Demo)
- **Admin:** `http://127.0.0.1:8000/admin/`

## Funcionalidades

- 24 matérias (do Fundamental ao Superior), 82 aulas, 328 exercícios e 17 conquistas
- XP, níveis (com bônus), streak diário e meta de XP editável
- **Revisão espaçada** (algoritmo próprio):
  - Errou → questão volta para revisão **amanhã**
  - Acertou → intervalo aumenta progressivamente (1º acerto: **+1 dia**; 2º acerto: **+3 dias**)
  - **3 acertos seguidos** → questão é considerada dominada e sai da revisão
- Favoritos, anotações por aula e histórico de atividade
- **Vestibular / ENEM:** simulados com questões reais do ENEM (seção "Vestibular" na sidebar)
  - Escolha o ano e a disciplina da prova
  - Cada acerto vale **+10 XP** (questão já acertada não dá XP de novo)
  - Estatísticas de desempenho por usuário (total, acertos, precisão e por disciplina)
- **Curriculum Engine:** estrutura curricular (BNCC, EM, Superior) com importação idempotente, dry-run, API e wizard de seleção no frontend
  - Cada acerto vale **+10 XP** (questão já acertada não dá XP de novo)
  - Estatísticas de desempenho por usuário (total, acertos, precisão e por disciplina)

## API principal

| Método | Rota | Descrição |
| ------ | ---- | --------- |
| POST | `/api/auth/login/` | Login `{email, password}` (tokens JWT) |
| POST | `/api/auth/register/` | Criar conta `{nome, email, password, nivel}` |
| POST | `/api/auth/demo/` | Conta demo (Ana Demo) |
| POST | `/api/auth/logout/` | Logout (blacklist do refresh token) → 204 |
| GET | `/api/auth/me/` | Dados do usuário logado |
| POST | `/api/auth/refresh/` | Renova o access token |
| GET | `/api/dashboard/` | KPIs, nível, matérias e recomendações |
| GET | `/api/materias/` | Matérias ativas (filtradas pelo nível de estudo) |
| GET | `/api/materias/{id}/` | Detalhe da matéria com trilha de aulas |
| GET | `/api/aulas/{id}/` | Detalhe da aula (conteúdo e status) |
| POST | `/api/aulas/{id}/concluir/` | Conclui a aula (idempotente, +XP apenas 1ª vez) |
| POST | `/api/aulas/{id}/favoritar/` | Alterna favorito (toggle) |
| POST | `/api/aulas/{id}/anotacao/` | Salva/atualiza anotação |
| GET | `/api/exercicios/` | Lista exercícios (`?aula=` ou `?materia=`) |
| POST | `/api/exercicios/{id}/responder/` | Responde questão (`alternativa_index`) |
| GET | `/api/revisoes/` | Questões pendentes de revisão espaçada |
| GET | `/api/conquistas/` | Conquistas com status de desbloqueio |
| GET | `/api/favoritos/` | Aulas favoritadas |
| GET/PUT | `/api/perfil/` | Perfil completo / meta diária (`meta_diaria_xp`) + currículo vinculado |
| GET | `/api/curricula/` | Currículos ativos (`?nivel=`, `?curso=`) |
| GET | `/api/curricula/{id}/` | Detalhe do currículo (etapas + assuntos) |
| GET | `/api/curricula/subjects/` | Matérias curriculares (`?curriculum=`, `?etapa=`, `?area=`) |
| GET | `/api/curricula/topics/` | Tópicos/unidades (`?subject=`, `?curriculum=`) |
| GET | `/api/institutions/` | Instituições de ensino superior |
| GET | `/api/courses/` | Cursos (`?institution=`) |
| GET | `/api/enem/provas/` | Provas disponíveis (proxy) |
| GET | `/api/enem/provas/{ano}/questoes/` | Questões de uma prova (proxy + filtros) |
| GET | `/api/enem/status/` | Estatísticas do usuário no ENEM |
| POST | `/api/enem/responder/` | Responde questão do ENEM e distribui XP |

## Testes

```bash
cd backend
venv\Scripts\python.exe manage.py test
```

102 testes cobrindo:
- **accounts:** autenticação (registro/login/demo/logout)
- **core:** gamificação (níveis, streak, precisão), revisão espaçada, idempotência, N+1
- **enem:** treino com API externa mockada
- **curriculum:** modelos, constraints, importação (dry-run, idempotência), API (auth, filtros), integração Materia

## Segurança em produção

Defina as variáveis abaixo no `.env` do backend antes de rodar com `DEBUG=False`
(o projeto se recusa a iniciar sem elas):

```env
DEBUG=False
SECRET_KEY=uma-chave-longa-e-secreta
ALLOWED_HOSTS=studyflow.exemplo.com
DATABASE_URL=postgresql://usuario:senha@host:5432/studyflow
```

Em produção o frontend é servido pelo próprio Django (mesmo domínio), então CORS
normalmente não é necessário; se usar separado, defina `CORS_ALLOWED_ORIGINS`.