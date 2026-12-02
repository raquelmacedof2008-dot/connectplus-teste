# Relatório de evolução — Primeira e Segunda Unidade

Projeto: Central de Comunicados Corporativos — ConnectPlus
Versão entregue: `v2.0.0`

## Ponto de partida (Primeira Unidade)

API em FastAPI com a estrutura do projeto, as entidades `Usuario` e `Comunicado` e o CRUD de comunicados com persistência em banco (SQLAlchemy). Ainda não havia controle de acesso por perfil, testes automatizados, padrão de erros nem publicação em produção.

## O que a Segunda Unidade acrescentou

| Entrega | Foco | Principais mudanças | Testes |
|---|---|---|---|
| 1ª | Autenticação e segurança | Senhas com bcrypt; login com JWT (`POST /auth/login`) e expiração de 60 min; `GET /auth/me`; rotas protegidas (401) | — |
| 2ª | Autorização e testes iniciais | Perfis `administrador` e `colaborador`; matriz de permissões; 403 para quem não tem permissão; regra do autor (só quem publicou edita ou exclui); autor sempre vem do token | 22 |
| 3ª | Qualidade e documentação | Validações de tamanho e de texto vazio; formato único de erro `{"error": {"code", "message", "details"}}`; Swagger com resumos, exemplos e erros de cada rota; Docker | 32 |
| Final | Produção | Configuração central por variáveis de ambiente; PostgreSQL (Neon) em produção; API não inicia sem `SECRET_KEY` forte e `DATABASE_URL`; contas de demonstração desligadas em produção; `/health`; deploy no Render com HTTPS; CORS para o front-end | 48 |

## Antes e depois

| Aspecto | Primeira Unidade | Versão final |
|---|---|---|
| Acesso | Rotas abertas | JWT obrigatório, 401 sem token ou com token inválido/expirado |
| Senhas | — | Hash bcrypt, nunca devolvidas pela API |
| Permissões | Todos podiam tudo | Matriz por perfil (403) e regra do autor |
| Erros | Formato padrão do framework | Formato único com código, mensagem e detalhes |
| Testes | Nenhum | 48 testes automatizados (pytest) |
| Documentação | Swagger automático | Swagger descrito rota a rota + README técnico |
| Banco | SQLite local | SQLite no desenvolvimento, PostgreSQL em produção |
| Publicação | Local | Render + Neon, URL pública com HTTPS e dados persistidos |
| Interface | Só Swagger | Swagger + front-end em React (diferencial) |

## Principais dificuldades

- Entender a ordem de validação do FastAPI: as dependências de autenticação rodam antes da validação do corpo, por isso uma requisição sem token recebe 401 mesmo com corpo inválido.
- Padronizar todos os erros (401, 403, 404, 422 e 500) num único formato e refletir isso no Swagger.
- Separar configuração de desenvolvimento e de produção sem deixar segredos no código.
- Garantir persistência no plano gratuito: o disco do Render é apagado a cada reinício, então o banco precisou ficar fora do servidor (Neon).
- Ligar o front-end a uma API em outro endereço: o navegador bloqueia a chamada até a API liberar o endereço do site (CORS).
