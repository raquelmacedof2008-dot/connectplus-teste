"""Respostas de erro reutilizáveis para documentar os endpoints no Swagger/OpenAPI."""
from .schemas import ErrorResponse

R401 = {
    401: {
        "model": ErrorResponse,
        "description": "Não autenticado: token ausente, inválido ou expirado (ou credenciais incorretas no login).",
    }
}

R403 = {
    403: {
        "model": ErrorResponse,
        "description": "Sem permissão: perfil não autorizado ou comunicado de outro autor.",
    }
}

R404 = {
    404: {
        "model": ErrorResponse,
        "description": "Comunicado não encontrado.",
    }
}

R422 = {
    422: {
        "model": ErrorResponse,
        "description": "Dados inválidos (campo vazio, acima do limite, campo extra ou atualização sem campos).",
    }
}
