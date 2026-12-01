from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator


class Token(BaseModel):
    """Token JWT devolvido após o login."""
    access_token: str = Field(description="Token JWT a ser enviado no cabeçalho Authorization: Bearer <token>.")
    token_type: str = Field(default="bearer", description="Tipo do token (sempre `bearer`).")


class UsuarioOut(BaseModel):
    """Nunca expõe senha nem hash (RN07)."""
    model_config = ConfigDict(from_attributes=True)
    id: int = Field(description="Identificador do usuário.")
    nome: str = Field(description="Nome do usuário.")
    email: EmailStr = Field(description="E-mail usado no login.")
    perfil: str = Field(description="Perfil de acesso: `administrador` ou `colaborador`.")


def _nao_vazio(v: str | None) -> str | None:
    if v is not None:
        v = v.strip()
        if not v:
            raise ValueError("não pode ser vazio")
    return v


class ComunicadoCreate(BaseModel):
    """Sem campo de autor/perfil: o responsável vem do token (RN06, RN08)."""
    model_config = ConfigDict(extra="forbid")
    titulo: str = Field(
        max_length=200,
        description="Título do comunicado (obrigatório, até 200 caracteres, sem ser apenas espaços).",
        examples=["Manutenção programada"],
    )
    conteudo: str = Field(
        max_length=10000,
        description="Texto do comunicado (obrigatório, até 10.000 caracteres, sem ser apenas espaços).",
        examples=["O sistema ficará fora do ar sábado, das 22h às 23h."],
    )

    _v = field_validator("titulo", "conteudo")(_nao_vazio)


class ComunicadoUpdate(BaseModel):
    """Atualização parcial: informe ao menos um campo."""
    model_config = ConfigDict(extra="forbid")

    titulo: str | None = Field(
        default=None,
        max_length=200,
        description="Novo título (opcional, até 200 caracteres).",
        examples=["Manutenção reagendada"],
    )

    conteudo: str | None = Field(
        default=None,
        max_length=10000,
        description="Novo conteúdo (opcional, até 10.000 caracteres).",
        examples=["A manutenção foi remarcada para domingo, das 22h às 23h."],
    )

    _v = field_validator(
        "titulo",
        "conteudo"
    )(_nao_vazio)

    @model_validator(mode="after")
    def validar_atualizacao(self):
        valores = self.model_dump(exclude_unset=True)

        if not valores or all(
            valor is None for valor in valores.values()
        ):
            raise ValueError(
                "Informe pelo menos um campo para atualização"
            )

        return self


class ComunicadoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int = Field(description="Identificador do comunicado.")
    titulo: str = Field(description="Título do comunicado.")
    conteudo: str = Field(description="Conteúdo do comunicado.")
    data_publicacao: datetime = Field(description="Data e hora de publicação (UTC).")
    autor: UsuarioOut = Field(description="Administrador que publicou o comunicado.")


class ErrorDetail(BaseModel):
    """Detalhe de um erro de validação."""
    field: str = Field(description="Campo com problema.", examples=["titulo"])
    message: str = Field(description="Descrição do problema.", examples=["Value error, não pode ser vazio"])


class ErrorBody(BaseModel):
    code: str = Field(description="Código do erro.", examples=["NOT_FOUND"])
    message: str = Field(description="Mensagem legível.", examples=["Comunicado não encontrado"])
    details: list[ErrorDetail] | None = Field(
        default=None, description="Lista de problemas (apenas em erros 422)."
    )


class ErrorResponse(BaseModel):
    """Formato padronizado de todas as respostas de erro da API."""
    error: ErrorBody
