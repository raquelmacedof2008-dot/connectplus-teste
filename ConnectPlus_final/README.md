# ConnectPlus — Central de Comunicados Corporativos

API REST em Python e FastAPI para publicar e consultar comunicados internos de uma empresa, com autenticação JWT, senhas em bcrypt e controle de acesso por perfil e por autor.

| | |
|---|---|
| **API publicada** | `https://SEU-SERVICO.onrender.com` ← preencher após o deploy |
| **Swagger** | `https://SEU-SERVICO.onrender.com/docs` |
| **Versão** | 2.0.0 (tag `v2.0.0` no GitHub) |

## 1. Problema e objetivo

Comunicados internos circulavam por e-mail e grupos de mensagem: sem um lugar central, sem saber quem publicou e sem controle de quem podia alterar um aviso. A ConnectPlus centraliza os comunicados em uma API. Só administradores publicam, cada administrador só altera ou exclui o que ele mesmo publicou, e qualquer colaborador autenticado consulta.

## 2. Tecnologias

| Tecnologia | Uso |
|---|---|
| Python 3.12, FastAPI, Uvicorn | API REST e documentação Swagger automática |
| SQLAlchemy 2 | Mapeamento objeto-relacional |
| PostgreSQL (produção) / SQLite (local e testes) | Banco de dados |
| Pydantic 2 | Validação de entrada e saída |
| PyJWT | Tokens JWT (HS256) com expiração |
| bcrypt | Hash das senhas |
| python-dotenv | Leitura do arquivo `.env` |
| Pytest, HTTPX | Testes automatizados |
| Docker, Render, Neon | Execução em contêiner e publicação |

## 3. Estrutura

```text
ConnectPlus_final/
├── app/
│   ├── main.py             # criação da API, contas iniciais, /health
│   ├── config.py           # variáveis de ambiente e validação de produção
│   ├── database.py         # conexão (SQLite ou PostgreSQL) e sessões
│   ├── models.py           # tabelas: usuarios e comunicados
│   ├── schemas.py          # contratos de entrada e saída, validações
│   ├── security.py         # bcrypt e JWT
│   ├── deps.py             # usuário autenticado e exigência de perfil
│   ├── error_handlers.py   # formato único das respostas de erro
│   ├── responses.py        # erros documentados no Swagger
│   └── routers/            # auth.py e comunicados.py
├── tests/                  # 48 testes automatizados
├── docs/                   # matriz de permissões, relatório de evolução, evidência dos testes
├── .env.example            # modelo de configuração, sem segredos
├── render.yaml             # deploy no Render
├── Dockerfile, docker-compose.yml
└── requirements.txt
```

## 4. Entidades

```text
USUARIO 1 ──< COMUNICADO      (um administrador publica vários comunicados)
```

| Tabela | Campos |
|---|---|
| `usuarios` | id, nome, email (único), senha_hash, perfil (`administrador` ou `colaborador`) |
| `comunicados` | id, titulo (até 200), conteudo (até 10.000), data_publicacao, autor_id → usuarios.id |

## 5. Instalação e execução local

```bash
python -m venv .venv
# Windows:      .venv\Scripts\Activate.ps1
# Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # Windows: copy .env.example .env
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- Status da API e do banco: http://127.0.0.1:8000/health

## 6. Variáveis de ambiente

| Variável | Obrigatória | Descrição |
|---|---|---|
| `ENVIRONMENT` | não | `development` (padrão), `production` ou `test` |
| `DATABASE_URL` | em produção | URL do banco. Sem ela, usa SQLite em `connectplus.db` |
| `SECRET_KEY` | em produção | Chave de assinatura do JWT, com 32+ caracteres em produção |
| `JWT_ALGORITHM` | não | Padrão `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | não | Validade do token. Padrão `60` |
| `ADMIN_EMAIL`, `ADMIN_SENHA` | em produção | Primeiro administrador |
| `ADMIN2_EMAIL`, `ADMIN2_SENHA` | não | Segundo administrador (demonstra a regra do autor) |
| `COLABORADOR_EMAIL`, `COLABORADOR_SENHA` | não | Conta de colaborador |
| `EXTRA_NOME`, `EXTRA_EMAIL`, `EXTRA_SENHA`, `EXTRA_PERFIL` | não | Conta extra opcional, com nome e perfil (`administrador` ou `colaborador`) |
| `FRONTEND_ORIGINS` | não | Endereços do front-end liberados no CORS, separados por vírgula (em desenvolvimento, `http://localhost:5173` já vem liberado) |

Em produção a API **não inicia** sem `DATABASE_URL` e `SECRET_KEY`, e recusa senhas iniciais com menos de 8 caracteres. Gere uma chave com `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

## 7. Banco de dados e contas iniciais

As tabelas são criadas na inicialização com `Base.metadata.create_all()`, que só cria o que ainda não existe. A aplicação nunca apaga tabelas, então os dados continuam no PostgreSQL quando o servidor reinicia.

Não há cadastro público: as contas são provisionadas na inicialização, e uma conta que já existe nunca é alterada.

- **Fora de produção:** contas de demonstração fixas, só para uso local e testes.

  | Perfil | E-mail | Senha |
  |---|---|---|
  | Administrador | admin@connectplus.com | admin123 |
  | Administrador 2 | admin2@connectplus.com | admin2123 |
  | Colaborador | colaborador@connectplus.com | colab123 |

- **Em produção:** somente as contas definidas nas variáveis `ADMIN_*`, `ADMIN2_*` e `COLABORADOR_*`. As contas de demonstração não são criadas.

## 8. Endpoints

| Método | Endpoint | Acesso | Resposta |
|---|---|---|---|
| POST | `/auth/login` | Público | 200 com `access_token` (e-mail no campo `username`) |
| GET | `/auth/me` | Autenticado | 200 com os dados do usuário do token |
| POST | `/comunicados` | Administrador | 201 |
| GET | `/comunicados` | Autenticado | 200, do mais recente para o mais antigo |
| GET | `/comunicados/{id}` | Autenticado | 200 ou 404 |
| PUT | `/comunicados/{id}` | Administrador autor | 200 |
| DELETE | `/comunicados/{id}` | Administrador autor | 204 |
| GET | `/health` | Público | 200, ou 503 se o banco estiver fora do ar |

No Swagger: execute `/auth/login`, ou clique em **Authorize** e informe e-mail e senha.

## 9. Perfis e permissões

| Endpoint | Anônimo | Colaborador | Administrador | Proteção no código |
|---|---|---|---|---|
| POST /auth/login | Permitido | Permitido | Permitido | pública |
| GET /auth/me | 401 | Só os próprios dados | Só os próprios dados | `usuario_atual` |
| GET /comunicados | 401 | Permitido | Permitido | `usuario_atual` |
| GET /comunicados/{id} | 401 | Permitido | Permitido | `usuario_atual` |
| POST /comunicados | 401 | 403 | Permitido | `somente_admin` |
| PUT /comunicados/{id} | 401 | 403 | Só o autor (outro admin: 403) | `somente_admin` + `_exigir_autor` |
| DELETE /comunicados/{id} | 401 | 403 | Só o autor (outro admin: 403) | `somente_admin` + `_exigir_autor` |

**401** = não identificado (sem token, token inválido ou expirado, senha errada). **403** = identificado, mas sem permissão.

## 10. Regras de negócio

| ID | Regra | Onde |
|---|---|---|
| RN01 | Só usuários autenticados acessam os comunicados | `usuario_atual` em `deps.py` |
| RN02 e RN03 | Só administradores publicam, editam e excluem comunicados | `somente_admin` em `deps.py` |
| RN04 | Título e conteúdo obrigatórios, sem ser só espaços; título até 200 e conteúdo até 10.000 caracteres | validações em `schemas.py` |
| RN05 | Comunicado inexistente retorna 404 | `_buscar` em `routers/comunicados.py` |
| RN06 | O autor do comunicado é o usuário do token, nunca o corpo da requisição | `publicar` em `routers/comunicados.py` |
| RN07 | Nenhuma resposta expõe senha ou hash | `UsuarioOut` em `schemas.py` |
| RN08 | Campos extras, como `autor_id` e `perfil`, são rejeitados | `extra="forbid"` em `schemas.py` |
| — | Um administrador só altera ou exclui os comunicados que ele publicou | `_exigir_autor` em `routers/comunicados.py` |
| — | Uma atualização precisa informar pelo menos um campo | `ComunicadoUpdate` em `schemas.py` |

## 11. Padrão de erros

Todas as falhas seguem o mesmo formato; erros de validação (422) também trazem `details`.

```json
{ "error": { "code": "NOT_FOUND", "message": "Comunicado não encontrado" } }
```

| Código | Significado |
|---|---|
| 200 / 201 / 204 | Consulta ou atualização / criação / exclusão |
| 401 | Não autenticado ou credenciais inválidas |
| 403 | Autenticado, mas sem permissão |
| 404 | Recurso não encontrado |
| 422 | Dados inválidos |
| 500 / 503 | Erro interno / banco indisponível |

## 12. Testes

```bash
python -m pytest -v
```

48 testes, todos aprovados. Os testes usam um banco SQLite temporário, separado do banco de desenvolvimento.

| Arquivo | Testes | O que cobre |
|---|---|---|
| `test_autenticacao.py` | 8 | Login, senha errada, token ausente, inválido ou expirado, hash bcrypt, `/auth/me` |
| `test_autorizacao.py` | 9 | Perfis, 401 x 403, regra do autor, campos proibidos |
| `test_comunicados.py` | 7 | CRUD, 404, validação, persistência após reiniciar |
| `test_qualidade.py` | 10 | Validações e formato padronizado dos erros |
| `test_configuracao.py` | 14 | Produção sem segredos, contas de produção, URL do PostgreSQL, `/health`, endereço principal, CORS |

**Testes automáticos no GitHub:** a cada envio, o GitHub Actions (`.github/workflows/testes.yml`) roda esta suíte e gera a versão de produção do front-end. As versões das bibliotecas ficam fixas no `requirements.txt`, para o deploy instalar sempre as mesmas.

Para rodar contra um PostgreSQL de testes: `TEST_DATABASE_URL=postgresql://usuario:senha@host/banco_teste python -m pytest`.

## 13. Deploy (Render + Neon)

1. **Banco:** crie um projeto gratuito em [neon.tech](https://neon.tech) e copie a connection string (`postgresql://...`).
2. **API:** no [Render](https://render.com), **New + → Blueprint**, selecione o repositório (usa o `render.yaml`, com `rootDir: ConnectPlus_final`).
3. **Variáveis no painel do Render:** `DATABASE_URL` (do Neon) e as contas `ADMIN_*`, `ADMIN2_*`, `COLABORADOR_*`. `ENVIRONMENT=production` já vem no blueprint, e `SECRET_KEY` é gerada automaticamente.
4. Confira `/health` (`"banco": "ok"`) e `/docs`. O Render fornece HTTPS.
5. Preencha as URLs no topo deste README.

Não use SQLite no Render: o disco do plano gratuito é apagado a cada reinício, e os dados se perderiam. O plano gratuito também hiberna após 15 minutos sem uso; a primeira requisição depois disso leva cerca de 1 minuto.

**Docker (alternativa):** crie um `.env` com `SECRET_KEY`, `ADMIN_EMAIL` e `ADMIN_SENHA` e rode `docker compose up --build -d`. O volume `connectplus_data` mantém o SQLite entre reinicializações do contêiner.

## Front-end (diferencial)

A interface web em React + Vite está na pasta [`ConnectPlus_front`](../ConnectPlus_front), com README próprio. Ela usa somente as rotas desta API; toda regra de permissão continua no back-end.

## 14. Evolução e melhorias

Relatório completo: [`docs/RELATORIO_EVOLUCAO.md`](docs/RELATORIO_EVOLUCAO.md).

| Entrega | O que foi feito |
|---|---|
| 1ª — Autenticação e segurança | Usuários, bcrypt, login JWT com expiração de 60 min, `/auth/me`, rotas protegidas |
| 2ª — Autorização e testes | Perfis administrador e colaborador, matriz de permissões, regra do autor, 22 testes |
| 3ª — Qualidade | Validações de tamanho e espaços, erros padronizados, documentação do Swagger, Docker; 32 testes |
| Final | Configuração central, PostgreSQL em produção, contas iniciais seguras, `/health`, deploy no Render, CORS para o front-end; 48 testes |

## 15. Integrantes

| Integrante | Matrícula |
|---|---|
| David William Dos Santos Guedes Alcoforado | 01926604 |
| Júlio Silvestre de Lima Simão | 01888262 |
| Maria Fernanda Barbosa Dos Santos | 01898944 |
| Raquel Macêdo De França | 01910871 |
| Sarah Leticia Souza Da Silva | 01910076 |
| Ygor Da Silva Alves | 01902390 |

Responsabilidades técnicas: [preencher quem fez cada parte].
