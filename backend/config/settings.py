"""
Arquivo de configurações do Django para o projeto StudyFlow.

Este arquivo contém todas as configurações do projeto, incluindo:
- Configurações de segurança e depuração
- Aplicações instaladas e middlewares
- Configuração do banco de dados (SQLite local ou PostgreSQL)
- Autenticação JWT (SimpleJWT)
- Configurações de idioma, fuso horário e arquivos estáticos
- Constantes de gamificação (bônus de nível)
"""

import os
from datetime import timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

# ==============================================================================
# CAMINHOS BASE
# ==============================================================================

# Diretório raiz do projeto backend
BASE_DIR = Path(__file__).resolve().parent.parent

# Carrega variáveis de ambiente do arquivo .env
load_dotenv(BASE_DIR / ".env")

# ==============================================================================
# SEGURANÇA E DEPURAÇÃO
# ==============================================================================

# Modo de depuração: True em desenvolvimento, False em produção
DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# Chave secreta usada para criptografia (chaves de sessão, tokens, etc.)
# Em desenvolvimento há um valor padrão; em produção NÃO há fallback.
SECRET_KEY = os.getenv("SECRET_KEY", "studyflow-dev-secret-key-por-favor-troque")

# Hosts permitidos: em desenvolvimento, "*" (qualquer host).
# Em produção, a lista deve vir de ALLOWED_HOSTS no ambiente; sem ela o
# projeto se recusa a iniciar (evita deixar "*" permanentemente aberto).
_hosts_padrao = "*" if DEBUG else ""
ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", _hosts_padrao).split(",") if h.strip()]

# Garantias de produção: sem SECRET_KEY e ALLOWED_HOSTS explícitos o servidor
# não sobe com DEBUG=False (evita configuração insegura por padrão).
if not DEBUG:
    if not os.getenv("SECRET_KEY"):
        raise ImproperlyConfigured("Defina SECRET_KEY no ambiente (.env) para executar com DEBUG=False.")
    if not os.getenv("ALLOWED_HOSTS"):
        raise ImproperlyConfigured("Defina ALLOWED_HOSTS no ambiente (.env) para executar com DEBUG=False.")

# ==============================================================================
# APLICAÇÕES INSTALADAS
# ==============================================================================

INSTALLED_APPS = [
    # Aplicativos padrão do Django
    "django.contrib.admin",        # Painel administrativo
    "django.contrib.auth",         # Sistema de autenticação
    "django.contrib.contenttypes", # Framework de tipos de conteúdo
    "django.contrib.sessions",     # Framework de sessões HTTP
    "django.contrib.messages",     # Framework de mensagens
    "django.contrib.staticfiles",  # Gerenciamento de arquivos estáticos
    # Aplicativos de terceiros
    "corsheaders",                 # Habilita CORS (Cross-Origin Resource Sharing)
    "rest_framework",              # Django REST Framework para APIs REST
    "rest_framework_simplejwt.token_blacklist",  # Blacklist de tokens JWT
    # Aplicações do projeto
    "apps.accounts",               # Gerenciamento de usuários e autenticação
    "apps.core",                   # Funcionalidades principais: matérias, aulas, exercícios, conquistas
    "apps.curriculum",             # Curriculum Engine: estrutura curricular (BNCC, matrizes, currículos)
    "apps.enem",                   # Integração com a API pública de questões do ENEM
]

# ==============================================================================
# MIDDLEWARES
# ==============================================================================

# Middlewares processam cada requisição HTTP antes de chegar às views
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",           # Headers de segurança HTTPS
    "corsheaders.middleware.CorsMiddleware",                   # Habilita CORS (deve vir antes do CommonMiddleware)
    "django.contrib.sessions.middleware.SessionMiddleware",   # Suporte a sessões HTTP
    "django.middleware.common.CommonMiddleware",               # Middleware comum (normalização de URLs)
    "django.middleware.csrf.CsrfViewMiddleware",              # Proteção contra CSRF (Cross-Site Request Forgery)
    "django.contrib.auth.middleware.AuthenticationMiddleware", # Anexa o usuário autenticado à requisição
    "django.contrib.messages.middleware.MessageMiddleware",    # Suporte a mensagens entre páginas
    "django.middleware.clickjacking.XFrameOptionsMiddleware",  # Proteção contra clickjacking
]

# ==============================================================================
# CONFIGURAÇÕES DE URLS E TEMPLATES
# ==============================================================================

# Arquivo principal de URLs do projeto
ROOT_URLCONF = "config.urls"

# Configuração dos templates HTML do Django
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],  # Diretório de templates globais
        "APP_DIRS": True,                   # Procura templates dentro de cada app
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# ==============================================================================
# WSGI (Web Server Gateway Interface)
# ==============================================================================

# Ponto de entrada para servidores WSGI (Gunicorn, uWSGI, etc.)
WSGI_APPLICATION = "config.wsgi.application"

# ==============================================================================
# BANCO DE DADOS
# ==============================================================================

# Se DATABASE_URL estiver definido, usa PostgreSQL (produção)
# Caso contrário, usa SQLite (desenvolvimento local)
DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    # Conexão com PostgreSQL via URL (ex: postgresql://user:pass@host/db)
    _url = urlparse(DATABASE_URL)
    _qs = parse_qs(_url.query)
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": _url.path[1:],
            "USER": _url.username,
            "PASSWORD": _url.password,
            "HOST": _url.hostname,
            "PORT": _url.port,
            "OPTIONS": {
                "sslmode": _qs.get("sslmode", ["require"])[0],
                "channel_binding": _qs.get("channel_binding", ["prefer"])[0],
                "prepare_threshold": None,
            },
        }
    }
else:
    # Banco SQLite local para desenvolvimento
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# ==============================================================================
# MODELO DE USUÁRIO CUSTOMIZADO
# ==============================================================================

# Usa o modelo User customizado do app accounts (login por e-mail)
AUTH_USER_MODEL = "accounts.User"

# Validadores de senha: mínimo de 6 caracteres
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 6}},
]

# ==============================================================================
# IDIOMA, FUSO HORÁRIO E INTERNACIONALIZAÇÃO
# ==============================================================================

LANGUAGE_CODE = "pt-br"                    # Idioma padrão: Português do Brasil
TIME_ZONE = "America/Sao_Paulo"            # Fuso horário de Brasília
USE_I18N = True                            # Habilita tradução de strings
USE_TZ = True                              # Habilita suporte a fusos horários

# ==============================================================================
# ARQUIVOS ESTÁTICOS (CSS, JS, Imagens)
# ==============================================================================

# URL base para arquivos estáticos
STATIC_URL = "static/"

# Diretório onde os arquivos estáticos são coletados (collectstatic)
STATIC_ROOT = os.getenv("STATIC_ROOT", str(BASE_DIR / "staticfiles"))

# Diretórios adicionais onde o Django procura arquivos estáticos
# Aponta para a pasta assets/ do frontend
STATICFILES_DIRS = [
    BASE_DIR.parent / "frontend" / "assets",
]

# Modelo padrão de campo automático para chaves primárias
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ==============================================================================
# CORS (Cross-Origin Resource Sharing)
# ==============================================================================

# Permite todas as origens em modo de depuração (desenvolvimento).
# Em produção defina CORS_ALLOWED_ORIGINS explicitamente (app é servido no
# mesmo domínio pelo Django, então CORS normalmente não é necessário).
CORS_ALLOW_ALL_ORIGINS = DEBUG

CORS_ALLOWED_ORIGINS = [
    o.strip() for o in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",") if o.strip()
]

# ==============================================================================
# DJANGO REST FRAMEWORK
# ==============================================================================

REST_FRAMEWORK = {
    # Autenticação: JWT (JSON Web Token) via SimpleJWT
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    # Permissões: apenas usuários autenticados acessam as APIs
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
}

# ==============================================================================
# JWT (JSON Web Token) - SimpleJWT
# ==============================================================================

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=12),   # Token de acesso: 12 horas
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),     # Token de atualização: 7 dias
    "ROTATE_REFRESH_TOKENS": True,                   # Gera novo refresh token a cada uso
    "BLACKLIST_AFTER_ROTATION": True,                 # Adiciona refresh token antigo à blacklist
    "UPDATE_LAST_LOGIN": True,                        # Atualiza o campo last_login do usuário
}

# ==============================================================================
# CONSTANTES DE GAMIFICAÇÃO
# ==============================================================================

# Bônus de XP ganho ao subir de nível (50 XP por nível)
XP_BONUS_NIVEL = 50
