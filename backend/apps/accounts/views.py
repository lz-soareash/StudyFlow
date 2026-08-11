from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.serializers import serializer_usuario
from apps.core.demo import criar_usuario_demo

User = get_user_model()


def _tokens_para_usuario(user):
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": serializer_usuario(user),
    }


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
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
    nome = (request.data.get("nome") or "").strip()
    email = (request.data.get("email") or "").strip().lower()
    senha = request.data.get("password") or ""
    nivel = request.data.get("nivel") or "Ensino Médio"

    if not nome or not email or len(senha) < 6:
        return Response(
            {"detail": "Preencha nome, e-mail e uma senha de pelo menos 6 caracteres."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if User.objects.filter(email=email).exists():
        return Response(
            {"detail": "Já existe uma conta com esse e-mail."},
            status=status.HTTP_400_BAD_REQUEST,
        )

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
    user = criar_usuario_demo()
    return Response(_tokens_para_usuario(user))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    try:
        refresh = request.data.get("refresh")
        if refresh:
            token = RefreshToken(refresh)
            token.blacklist()
    except Exception:
        pass
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me_view(request):
    return Response(serializer_usuario(request.user))
