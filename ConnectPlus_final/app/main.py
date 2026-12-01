from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy import select

from . import models
from .config import settings
from .database import Base, SessionLocal, banco_disponivel, engine
from .routers import auth, comunicados
from .security import gerar_hash
from .error_handlers import (
    http_exception_handler,
    validation_exception_handler,
    unexpected_exception_handler,
)


def criar_usuarios_iniciais():
    """Provisiona as contas iniciais (não há cadastro público).

    Fora de produção: contas de demonstração fixas.
    Em produção: somente as contas definidas por variáveis de ambiente
    (ADMIN_EMAIL/ADMIN_SENHA, ADMIN2_..., COLABORADOR_...).
    Uma conta que já existe nunca é alterada.
    """
    with SessionLocal() as db:
        for conta in settings.contas_iniciais:
            if db.scalar(select(models.Usuario).where(models.Usuario.email == conta.email)) is None:
                db.add(models.Usuario(
                    nome=conta.nome, email=conta.email,
                    senha_hash=gerar_hash(conta.senha), perfil=conta.perfil,
                ))
        db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)  # cria só as tabelas que faltam; nunca apaga dados
    criar_usuarios_iniciais()
    yield


app = FastAPI(
    title="Central de Comunicados Corporativos - ConnectPlus",
    description=(
        "API para publicação e consulta de comunicados internos.\n\n"
        "**Autenticação:** a API usa JWT (Bearer). Faça login em `POST /auth/login` "
        "(o e-mail vai no campo `username`), clique em **Authorize** e informe e-mail e senha.\n\n"
        "**Perfis:** `administrador` publica comunicados e edita/exclui apenas os próprios; "
        "`colaborador` apenas consulta.\n\n"
        "**Erros:** todas as falhas seguem o formato `{\"error\": {\"code\", \"message\", \"details\"}}`."
    ),
    version="2.0.0",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Autenticação", "description": "Login e identificação do usuário."},
        {"name": "Comunicados", "description": "Publicação, consulta, atualização e exclusão de comunicados."},
        {"name": "Status", "description": "Verificação de funcionamento da API e do banco."},
    ],
)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, unexpected_exception_handler)

app.include_router(auth.router)
app.include_router(comunicados.router)


@app.get("/health", tags=["Status"], summary="Verificar API e banco de dados")
def health():
    """Responde 200 quando a API e o banco estão funcionando; 503 quando o banco está fora do ar."""
    if banco_disponivel():
        return {"status": "ok", "banco": "ok", "ambiente": settings.ambiente}
    return JSONResponse(
        status_code=503,
        content={"error": {"code": "SERVICE_UNAVAILABLE", "message": "Banco de dados indisponível."}},
    )


PAGINA_WEB = Path(__file__).parent / "static" / "index.html"


@app.get("/", include_in_schema=False)
def inicio():
    """O endereço principal abre a interface web."""
    return RedirectResponse(url="/app")


@app.get("/app", include_in_schema=False, response_class=HTMLResponse)
def interface_web():
    """Interface web opcional (diferencial): usa as mesmas rotas e permissões da API."""
    corpo = PAGINA_WEB.read_text(encoding="utf-8")
    return HTMLResponse('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">' + corpo + "</html>")
