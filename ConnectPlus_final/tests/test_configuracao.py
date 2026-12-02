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


def test_endereco_principal_abre_a_documentacao(client):
    resposta = client.get("/", follow_redirects=False)

    assert resposta.status_code in (302, 307)
    assert resposta.headers["location"] == "/docs"


def test_front_end_liberado_pelo_cors(client):
    resposta = client.options(
        "/comunicados",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"},
    )

    assert resposta.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_site_desconhecido_nao_e_liberado_pelo_cors(client):
    resposta = client.get("/health", headers={"Origin": "https://site-estranho.com"})

    assert "access-control-allow-origin" not in resposta.headers


def test_producao_libera_so_o_front_informado():
    cfg = ler_configuracao({
        "ENVIRONMENT": "production",
        "DATABASE_URL": "postgresql://u:s@h/db",
        "SECRET_KEY": CHAVE_FORTE,
        "FRONTEND_ORIGINS": "https://connectplus-front.onrender.com/",
    })

    assert cfg.origens_front == ["https://connectplus-front.onrender.com"]


def test_producao_cria_conta_extra_com_nome_e_perfil():
    cfg = ler_configuracao({
        "ENVIRONMENT": "production",
        "DATABASE_URL": "postgresql://u:s@h/db",
        "SECRET_KEY": CHAVE_FORTE,
        "EXTRA_NOME": "David William",
        "EXTRA_EMAIL": "David@Exemplo.com",
        "EXTRA_SENHA": "SenhaForte#2026",
        "EXTRA_PERFIL": "administrador",
    })

    assert [(c.nome, c.email, c.perfil) for c in cfg.contas_iniciais] == [
        ("David William", "david@exemplo.com", "administrador")
    ]


def test_conta_extra_recusa_perfil_invalido():
    with pytest.raises(RuntimeError, match="EXTRA_PERFIL"):
        ler_configuracao({
            "ENVIRONMENT": "production",
            "DATABASE_URL": "postgresql://u:s@h/db",
            "SECRET_KEY": CHAVE_FORTE,
            "EXTRA_EMAIL": "x@exemplo.com",
            "EXTRA_SENHA": "SenhaForte#2026",
            "EXTRA_PERFIL": "dono",
        })
