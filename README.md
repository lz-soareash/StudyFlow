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
│   │   └── enem/        # proxy da api.enem.dev + treino gamificado
│   ├── requirements.txt
│   └── manage.py
└── frontend/
    ├── login.html, cadastro.html, dashboard.html, materias.html,
    │   materia.html, aula.html, exercicios.html, revisao.html,
    │   conquistas.html, favoritos.html, perfil.html, enem.html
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
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/login.html`.

- **Entrar:** crie uma conta em `cadastro.html`
- **Demo:** botão "Explorar com dados de exemplo" na tela de login (usuário Ana Demo)
- **Admin:** `http://127.0.0.1:8000/admin/`

## Funcionalidades

- 24 matérias (do Fundamental ao Superior), 82 aulas, 328 exercícios e 17 conquistas
- XP, níveis (com bônus), streak diário e meta de XP editável
- Revisão espaçada das questões erradas
- Favoritos, anotações por aula e histórico de atividade
- **Vestibular / ENEM:** simulados com questões reais do ENEM (seção "Vestibular" na sidebar)
  - Escolha o ano e a disciplina da prova
  - Cada acerto vale **+10 XP** (questão já acertada não dá XP de novo)
  - Estatísticas de desempenho por usuário (total, acertos, precisão e por disciplina)

## API principal

| Método | Rota | Descrição |
| ------ | ---- | --------- |
| POST | `/api/auth/login/` | Login (tokens JWT) |
| POST | `/api/auth/register/` | Criar conta |
| POST | `/api/auth/demo/` | Conta demo (Ana Demo) |
| GET | `/api/dashboard/` | KPIs, nível, matérias e recomendações |
| GET/POST | `/api/exercicios/{id}/responder/` | Quiz com XP/vidas |
| GET | `/api/enem/provas/` | Provas disponíveis (proxy) |
| GET | `/api/enem/provas/{ano}/questoes/` | Questões de uma prova (proxy + filtros) |
| GET | `/api/enem/status/` | Estatísticas do usuário no ENEM |
| POST | `/api/enem/responder/` | Responde questão do ENEM e distribui XP |