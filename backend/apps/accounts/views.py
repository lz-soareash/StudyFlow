"""
Views do app Accounts - EstudoFlow.

Endpoints de autenticação e gerenciamento de usuários:
- Login: autenticação com e-mail e senha
- Registro: criação de nova conta
- Demo: login rápido com dados de exemplo (usuário Ana Demo)
- Logout: invalidação do refresh token (blacklist)
- Me: retorna dados do usuário logado
"""

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.serializers import serializer_usuario
from apps.core.demo import criar_usuario_demo

# Obtém o modelo de usuário customizado (que usa e-mail como login)
User = get_user_model()


# ==============================================================================
# FUNÇÕES AUXILIARES
# ==============================================================================

def _tokens_para_usuario(user):
    """
    Gera tokens JWT (access + refresh) para um usuário e serializa seus dados.

    Args:
        user: Instância do modelo User

    Returns:
        dict com 'access', 'refresh' e dados serializados do usuário
    """
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": serializer_usuario(user),
    }


# ==============================================================================
# ENDPOINTS DE AUTENTICAÇÃO
# ==============================================================================

@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    """
    Autentica um usuário existente com e-mail e senha.

    Body (JSON):
        email: str - E-mail do usuário
        password: str - Senha em texto plano

    Returns:
        200: Tokens JWT e dados do usuário
        401: E-mail ou senha inválidos
    """
    email = (request.data.get("email") or "").strip().lower()
    senha = request.data.get("password") or ""

    user = User.objects.filter(email=email).first()
    if not user or not user.check_password(senha):
        return Response(
            {"detail": "E-mail ou senha inválidos."},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    return Response(_tokens_para_usuario(user))


@api_view(["POST"])
@permission_classes([AllowAny])
def register_view(request):
    """
    Registra um novo usuário no sistema.

    Body (JSON):
        nome: str - Nome completo do usuário (obrigatório)
        email: str - E-mail único (obrigatório)
        password: str - Senha com mínimo de 6 caracteres (obrigatório)
        nivel: str - Nível de estudo (opcional, padrão: "Ensino Médio")

    Returns:
        201: Conta criada com sucesso + tokens JWT
        400: Dados inválidos ou e-mail já cadastrado
    """
    nome = (request.data.get("nome") or "").strip()
    email = (request.data.get("email") or "").strip().lower()
    senha = request.data.get("password") or ""
    nivel = request.data.get("nivel") or "Ensino Médio"

    # Validação dos campos obrigatórios
    if not nome or not email or len(senha) < 6:
        return Response(
            {"detail": "Preencha nome, e-mail e uma senha de pelo menos 6 caracteres."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    # Validação básica de formato do e-mail
    if "@" not in email or "." not in email.split("@")[-1]:
        return Response(
            {"detail": "Informe um e-mail válido."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if User.objects.filter(email=email).exists():
        return Response(
            {"detail": "Já existe uma conta com esse e-mail."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Divide o nome completo em primeiro nome e sobrenome
    nome_parts = nome.split(" ", 1)
    user = User.objects.create_user(
        email=email,
        password=senha,
        first_name=nome_parts[0],
        last_name=nome_parts[1] if len(nome_parts) > 1 else "",
        nivel=nivel,
    )
    return Response(_tokens_para_usuario(user), status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([AllowAny])
def demo_view(request):
    """
    Cria ou retorna o usuário de demonstração (Ana Demo).

    Permite que novos usuários explorem o app com dados de exemplo
    sem precisar criar uma conta.

    Returns:
        200: Tokens JWT e dados do usuário demo
    """
    user = criar_usuario_demo()
    return Response(_tokens_para_usuario(user))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """
    Invalida o refresh token do usuário (logout).

    Adiciona o refresh token à blacklist do SimpleJWT,
    impedindo que ele seja usado para gerar novos access tokens.

    Body (JSON):
        refresh: str - O refresh token a ser invalidado

    Returns:
        204: Logout realizado com sucesso
    """
    try:
        refresh = request.data.get("refresh")
        if refresh:
            token = RefreshToken(refresh)
            token.blacklist()  # Adiciona à blacklist para invalidar
    except Exception:
        pass  # Ignora erros (token já expirado, inválido, etc.)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me_view(request):
    """
    Retorna os dados do usuário autenticado.

    Útil para verificar se o token ainda é válido e obter
    informações atualizadas do perfil.

    Returns:
        200: Dados serializados do usuário logado
    """
    return Response(serializer_usuario(request.user))
