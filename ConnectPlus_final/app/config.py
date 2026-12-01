"""Configuração central da aplicação, lida de variáveis de ambiente.

Em desenvolvimento há valores padrão para facilitar a execução local.
Em produção (ENVIRONMENT=production), a aplicação não inicia sem os valores
obrigatórios, para nunca publicar com uma chave ou um banco de exemplo.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()

AMBIENTES = {"development", "production", "test"}
CHAVE_DESENVOLVIMENTO = "chave-local-apenas-para-desenvolvimento-nao-usar-em-producao"


def normalizar_database_url(url: str) -> str:
    """Render, Neon e Supabase entregam `postgres://` ou `postgresql://`.

    O SQLAlchemy precisa do driver explícito (`postgresql+psycopg://`).
    """
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


@dataclass(frozen=True)
class ContaInicial:
    nome: str
    email: str
    senha: str
    perfil: str


@dataclass(frozen=True)
class Configuracao:
    ambiente: str
    database_url: str
    secret_key: str
    algoritmo: str
    expira_minutos: int
    contas_iniciais: list[ContaInicial] = field(default_factory=list)

    @property
    def producao(self) -> bool:
        return self.ambiente == "production"


# Contas fictícias criadas só fora de produção, para testes e demonstração local.
CONTAS_DEMONSTRACAO = [
    ContaInicial("Administrador ConnectPlus", "admin@connectplus.com", "admin123", "administrador"),
    ContaInicial("Administrador 2 ConnectPlus", "admin2@connectplus.com", "admin2123", "administrador"),
    ContaInicial("Colaborador ConnectPlus", "colaborador@connectplus.com", "colab123", "colaborador"),
]

# Em produção, cada conta vem de um par de variáveis: <PREFIXO>_EMAIL e <PREFIXO>_SENHA.
CONTAS_PRODUCAO = [
    ("ADMIN", "Administrador ConnectPlus", "administrador"),
    ("ADMIN2", "Administrador 2 ConnectPlus", "administrador"),
    ("COLABORADOR", "Colaborador ConnectPlus", "colaborador"),
]
SENHA_MINIMA_PRODUCAO = 8


def _contas_de_producao(env: Mapping[str, str]) -> list[ContaInicial]:
    contas = []
    for prefixo, nome, perfil in CONTAS_PRODUCAO:
        email, senha = env.get(f"{prefixo}_EMAIL"), env.get(f"{prefixo}_SENHA")
        if not email or not senha:
            continue
        if len(senha) < SENHA_MINIMA_PRODUCAO:
            raise RuntimeError(f"{prefixo}_SENHA deve ter pelo menos {SENHA_MINIMA_PRODUCAO} caracteres.")
        contas.append(ContaInicial(nome, email.strip().lower(), senha, perfil))
    return contas


def ler_configuracao(env: Mapping[str, str]) -> Configuracao:
    ambiente = env.get("ENVIRONMENT", "development").lower()
    if ambiente not in AMBIENTES:
        raise RuntimeError(f"ENVIRONMENT inválido: {ambiente}. Use development, production ou test.")
    producao = ambiente == "production"

    database_url = env.get("DATABASE_URL")
    if not database_url:
        if producao:
            raise RuntimeError("A variável DATABASE_URL deve ser definida em produção.")
        database_url = "sqlite:///./connectplus.db"

    secret_key = env.get("SECRET_KEY")
    if not secret_key:
        if producao:
            raise RuntimeError("A variável SECRET_KEY deve ser definida em produção.")
        secret_key = CHAVE_DESENVOLVIMENTO
    elif producao and len(secret_key) < 32:
        raise RuntimeError("SECRET_KEY deve ter pelo menos 32 caracteres em produção.")

    return Configuracao(
        ambiente=ambiente,
        database_url=normalizar_database_url(database_url),
        secret_key=secret_key,
        algoritmo=env.get("JWT_ALGORITHM", "HS256"),
        expira_minutos=int(env.get("ACCESS_TOKEN_EXPIRE_MINUTES", "60")),
        contas_iniciais=_contas_de_producao(env) if producao else list(CONTAS_DEMONSTRACAO),
    )


settings = ler_configuracao(os.environ)
