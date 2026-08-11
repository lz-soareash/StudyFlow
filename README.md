# StudyFlow

Aplicativo de estudos com gamificação (XP, níveis, streak, conquistas) e revisão espaçada.

## Stack

- **Backend:** Django 6 + Django REST Framework + JWT (SimpleJWT)
- **Frontend:** HTML/CSS/JS puro (servido pelo próprio Django), Bootstrap Icons via CDN

## Estrutura

```
studyflow/
├── backend/
│   ├── config/          # settings, urls, wsgi, serve_frontend
│   ├── apps/
│   │   ├── accounts/    # usuário custom (login por e-mail), auth
│   │   └── core/        # matérias, aulas, exercícios, conquistas, revisões
│   ├── requirements.txt
│   └── manage.py
└── frontend/
    ├── login.html, cadastro.html, dashboard.html, materias.html,
    │   materia.html, aula.html, exercicios.html, revisao.html,
    │   conquistas.html, favoritos.html, perfil.html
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

- 10 matérias, 14 aulas, 16 exercícios e 17 conquistas
- XP, níveis (com bônus), streak diário e meta de XP
- Revisão espaçada das questões erradas
- Favoritos, anotações por aula e histórico de atividade
