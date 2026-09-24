"""
Modelos de dados do app Accounts - EstudoFlow.

Este módulo define o modelo de usuário customizado do projeto:
- User: modelo estendido do Django AbstractUser com autenticação por e-mail
  (substitui o campo username por e-mail) e campos de gamificação (XP, nível, meta diária)
"""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


# ==============================================================================
# GERENCIADOR DE USUÁRIOS CUSTOMIZADO
# ==============================================================================

class UserManager(BaseUserManager):
    """
    Gerenciador de usuários customizado que usa e-mail como identificador.

    Substitui o gerenciador padrão do Django para permitir:
    - Criação de usuários com e-mail (sem username)
    - Normalização automática do e-mail
    - Criação de superusuários com is_staff e is_superuser
    """

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        """Método interno para criar um usuário com validação de e-mail."""
        if not email:
            raise ValueError("E-mail é obrigatório.")
        email = self.normalize_email(email)  # Normaliza o e-mail (lowercase)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)  # Criptografa a senha antes de salvar
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        """Cria um usuário comum (is_staff=False, is_superuser=False por padrão)."""
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        """Cria um superusuário com permissões de admin (is_staff=True, is_superuser=True)."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser precisa de is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser precisa de is_superuser=True.")
        return self._create_user(email, password, **extra_fields)


# ==============================================================================
# MODELO DE USUÁRIO CUSTOMIZADO
# ==============================================================================

class User(AbstractUser):
    """
    Modelo de usuário customizado do StudyFlow.

    Estende o AbstractUser do Django para:
    - Usar e-mail como campo de login (USERNAME_FIELD = 'email')
    - Remover o campo username (username = None)
    - Adicionar campos de gamificação: XP acumulado, nível de estudo e meta diária de XP
    - Registrar data de criação da conta

    Campos herdados do AbstractUser:
        first_name, last_name, email, is_staff, is_active, date_joined, last_login, etc.
    """

    # Remove o campo username (obrigatório por padrão no Django)
    username = None

    # Campo de login: e-mail (único)
    email = models.EmailField("E-mail", unique=True)

    # Campo personalizado: nível de ensino do estudante
    nivel = models.CharField("Nível de estudo", max_length=50, default="Ensino Médio")

    # Campo de gamificação: pontos de experiência acumulados
    xp = models.IntegerField("XP", default=0)

    # Campo de gamificação: meta diária de XP que o usuário deseja atingir
    meta_diaria_xp = models.IntegerField("Meta diária de XP", default=50)

    # Campo de auditoria: data/hora em que a conta foi criada
    criado_em = models.DateTimeField("Criado em", auto_now_add=True)

    # Preferência acadêmica (Curriculum Engine): currículo e etapa escolhidos
    # pelo usuário. Instituição/curso/semestre (Superior) são alcançáveis via
    # curriculo.curso / curriculo.etapas — evita duplicar o campo `nivel`.
    curriculum = models.ForeignKey(
        "curriculum.Curriculum",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="usuarios",
    )
    etapa_academica = models.ForeignKey(
        "curriculum.AcademicStage",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="usuarios",
    )

    # Usa o gerenciador customizado
    objects = UserManager()

    # Campo usado para autenticação (login): e-mail
    USERNAME_FIELD = "email"

    # Campos obrigatórios ao criar superusuário via createsuperuser (nenhum, pois email já é USERNAME_FIELD)
    REQUIRED_FIELDS = []

    def __str__(self):
        """Representação em texto do usuário: 'Nome Completo (email@exemplo.com)'."""
        return f"{self.get_full_name()} ({self.email})"
