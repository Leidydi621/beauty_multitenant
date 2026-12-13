"""Serializadores de autenticación (M0)."""

from django.contrib.auth import authenticate
from rest_framework import serializers

from apps.accounts.models import Usuario


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate(self, attrs):
        usuario = authenticate(
            email=attrs.get("email"), password=attrs.get("password")
        )
        if usuario is None:
            raise serializers.ValidationError("Credenciales inválidas.")
        if not usuario.is_active:
            raise serializers.ValidationError("La cuenta está desactivada.")
        attrs["usuario"] = usuario
        return attrs


class UsuarioSerializer(serializers.ModelSerializer):
    negocio_id = serializers.IntegerField(source="negocio.id", read_only=True)
    negocio_nombre = serializers.CharField(source="negocio.nombre", read_only=True)
    modalidad_confirmacion = serializers.CharField(
        source="negocio.modalidad_confirmacion", read_only=True
    )
    zona_horaria = serializers.CharField(source="negocio.zona_horaria", read_only=True)

    class Meta:
        model = Usuario
        fields = (
            "id",
            "email",
            "nombre",
            "negocio_id",
            "negocio_nombre",
            "modalidad_confirmacion",
            "zona_horaria",
        )
        read_only_fields = fields


class LoginResponseSerializer(serializers.Serializer):
    token = serializers.CharField()
    user = UsuarioSerializer()
