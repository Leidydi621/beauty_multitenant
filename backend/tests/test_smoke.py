"""Pruebas de humo del hito M0."""

import pytest


@pytest.mark.django_db
def test_health(client):
    respuesta = client.get("/api/v1/health/")
    assert respuesta.status_code == 200
    assert respuesta.json()["status"] == "ok"


@pytest.mark.django_db
def test_login_con_datos_de_prueba(client):
    from django.core.management import call_command

    call_command("bootstrap", verbosity=0)
    respuesta = client.post(
        "/api/v1/auth/login/",
        {"email": "admin@beautty.test", "password": "admin123"},
        content_type="application/json",
    )
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["token"]
    assert datos["user"]["negocio_nombre"] == "Beauty Studio (prueba)"
    assert datos["user"]["modalidad_confirmacion"] == "MANUAL"


@pytest.mark.django_db
def test_login_rechaza_credenciales_invalidas(client):
    respuesta = client.post(
        "/api/v1/auth/login/",
        {"email": "nadie@beautty.test", "password": "incorrecta"},
        content_type="application/json",
    )
    assert respuesta.status_code == 400
