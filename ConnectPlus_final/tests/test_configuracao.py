"""Configuração de ambientes: produção protegida e banco persistente."""
import pytest

from app.config import CONTAS_DEMONSTRACAO, ler_configuracao, normalizar_database_url

CHAVE_FORTE = "k" * 40


def test_producao_sem_secret_key_nao_inicia():
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        ler_configuracao({"ENVIRONMENT": "production", "DATABASE_URL": "postgresql://u:s@h/db"})


def test_producao_sem_database_url_nao_inicia():
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        ler_configuracao({"ENVIRONMENT": "production", "SECRET_KEY": CHAVE_FORTE})


def test_producao_com_secret_key_curta_nao_inicia():
    with pytest.raises(RuntimeError, match="32 caracteres"):
        ler_configuracao({"ENVIRONMENT": "production", "DATABASE_URL": "postgresql://u:s@h/db", "SECRET_KEY": "curta"})


def test_producao_nao_cria_contas_de_demonstracao():
    cfg = ler_configuracao({
        "ENVIRONMENT": "production",
        "DATABASE_URL": "postgresql://u:s@h/db",
        "SECRET_KEY": CHAVE_FORTE,
        "ADMIN_EMAIL": "Chefe@Empresa.com",
        "ADMIN_SENHA": "SenhaForte#2026",
    })

    assert [(c.email, c.perfil) for c in cfg.contas_iniciais] == [("chefe@empresa.com", "administrador")]
    senhas_demo = {c.senha for c in CONTAS_DEMONSTRACAO}
    assert not senhas_demo & {c.senha for c in cfg.contas_iniciais}


def test_producao_recusa_senha_inicial_fraca():
    with pytest.raises(RuntimeError, match="ADMIN_SENHA"):
        ler_configuracao({
            "ENVIRONMENT": "production",
            "DATABASE_URL": "postgresql://u:s@h/db",
            "SECRET_KEY": CHAVE_FORTE,
            "ADMIN_EMAIL": "chefe@empresa.com",
            "ADMIN_SENHA": "123",
        })


@pytest.mark.parametrize(
    "entrada",
    ["postgres://u:s@host/db", "postgresql://u:s@host/db"],
)
def test_url_do_postgres_usa_driver_psycopg(entrada):
    assert normalizar_database_url(entrada) == "postgresql+psycopg://u:s@host/db"


def test_health_confirma_api_e_banco(client):
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json()["banco"] == "ok"


def test_interface_web_e_servida_pela_api(client):
    resposta = client.get("/app")

    assert resposta.status_code == 200
    assert resposta.headers["content-type"].startswith("text/html")
    assert "Central de Comunicados Corporativos" in resposta.text


def test_endereco_principal_abre_a_interface(client):
    resposta = client.get("/", follow_redirects=False)

    assert resposta.status_code in (302, 307)
    assert resposta.headers["location"] == "/app"
