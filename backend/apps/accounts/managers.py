"""Manager del modelo Usuario: el login es el email (pendiente D, docs/12)."""

from django.contrib.auth.base_user import BaseUserManager


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email: str, nombre: str, password: str | None, **extra):
        if not email:
            raise ValueError("El email es obligatorio")
        usuario = self.model(
            email=self.normalize_email(email),
            nombre=nombre,
            **extra,
        )
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_user(self, email: str, nombre: str, password: str | None = None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create_user(email, nombre, password, **extra)

    def create_superuser(
        self, email: str, nombre: str, password: str | None = None, **extra
    ):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        if not extra.get("is_staff") or not extra.get("is_superuser"):
            raise ValueError("El superusuario debe ser staff y superuser")
        return self._create_user(email, nombre, password, **extra)
