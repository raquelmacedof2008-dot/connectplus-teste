"""Autenticação: quem é você? (falha -> 401)"""
from tests.conftest import ADMIN


def test_login_admin_retorna_token(client):
    r = client.post("/auth/login", data={"username": ADMIN[0], "password": ADMIN[1]})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer" and r.json()["access_token"]


def test_login_senha_errada_retorna_401(client):
    r = client.post("/auth/login", data={"username": ADMIN[0], "password": "errada"})
    assert r.status_code == 401


def test_login_email_inexistente_retorna_401(client):
    r = client.post("/auth/login", data={"username": "ninguem@x.com", "password": "123"})
    assert r.status_code == 401


def test_me_sem_token_retorna_401(client):
    assert client.get("/auth/me").status_code == 401


def test_me_com_token_invalido_retorna_401(client):
    r = client.get("/auth/me", headers={"Authorization": "Bearer token.falso.qualquer"})
    assert r.status_code == 401


def test_me_retorna_perfil_e_nao_expoe_senha(client, h_colab):
    r = client.get("/auth/me", headers=h_colab)
    assert r.status_code == 200
    assert r.json()["perfil"] == "colaborador"
    assert "senha" not in str(r.json()).lower() and "hash" not in str(r.json()).lower()


def test_token_expirado_retorna_401(client):
    from datetime import datetime, timedelta, timezone

    import jwt

    from app.security import ALGORITHM, SECRET_KEY

    vencido = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    r = client.get("/auth/me", headers={"Authorization": f"Bearer {vencido}"})
    assert r.status_code == 401


def test_senha_e_guardada_com_hash_bcrypt(client):
    from sqlalchemy import select

    from app.database import SessionLocal
    from app.models import Usuario

    with SessionLocal() as db:
        usuario = db.scalar(select(Usuario).where(Usuario.email == ADMIN[0]))
    assert usuario.senha_hash != ADMIN[1]
    assert usuario.senha_hash.startswith("$2b$")
