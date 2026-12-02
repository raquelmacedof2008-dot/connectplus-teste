# ConnectPlus — Front-end (React + Vite)

Interface web da Central de Comunicados da ConnectPlus. É uma **SPA** (aplicação de página única): as páginas trocam sem recarregar o navegador, com **React Router**. Todos os dados vêm da API do back-end (`ConnectPlus_final`); quem decide o que cada perfil pode fazer é sempre a API.

## Como rodar

Pré-requisito: [Node.js](https://nodejs.org) (versão LTS).

```bash
cd ConnectPlus_front
npm install      # instala as dependências (só na primeira vez)
npm run dev      # abre em http://localhost:5173
```

Por padrão o front usa a API publicada (`https://connectplus-teste.onrender.com`). Para usar a API rodando no seu computador, copie `.env.example` para `.env` e troque para `VITE_API_URL=http://localhost:8000`.

Contas: na API publicada, as contas criadas pela empresa (não há cadastro público). Com a API local, as contas de demonstração do README do back-end (`admin@connectplus.com` / `admin123`, `colaborador@connectplus.com` / `colab123`).

## Páginas (rotas)

| Endereço | Página | Quem vê |
|---|---|---|
| `/` | Entrar (login) | Quem não está logado |
| `/mural` | Mural de comunicados | Todos os logados |
| `/publicar` | Publicar comunicado | Só administrador |
| `/editar/:id` | Editar o próprio comunicado | Só o autor (a API também confere: 403) |
| `/perfil` | Quem está logado e o que pode fazer | Todos os logados |
| qualquer outro | Erro 404 | Todos |

## Estrutura

```text
ConnectPlus_front/
├── index.html
├── src/
│   ├── main.jsx                 # ponto de entrada
│   ├── App.jsx                  # sessão (useState) + rotas (React Router)
│   ├── api.js                   # todas as chamadas à API (fetch + token JWT)
│   ├── index.css                # estilos (className)
│   ├── Componente/
│   │   ├── Menu.jsx             # menu de navegação com NavLink
│   │   ├── CartaoComunicado.jsx # um comunicado do mural (recebe props)
│   │   └── Logo.jsx
│   └── paginas/
│       ├── Entrar.jsx           # formulário de login
│       ├── Mural.jsx            # lista, filtro e exclusão
│       ├── Publicar.jsx         # publicar e editar (mesmo formulário)
│       ├── Perfil.jsx           # matriz de permissões do usuário
│       └── Erro404.jsx
└── package.json
```

## Conceitos de React usados

| Conceito | Onde |
|---|---|
| Componentes e props | `CartaoComunicado` recebe o comunicado e o usuário |
| JSX | Todas as páginas |
| `useState` | Sessão em `App.jsx`; campos dos formulários; filtro do mural |
| Eventos | `onSubmit` nos formulários, `onChange` nos campos, `onClick` nos botões |
| Renderização condicional | Botão "Novo comunicado" só para administrador; mensagens de erro |
| React Router | `BrowserRouter`, `Routes`, `Route`, `Link`, `NavLink`, rota `*` (404) |
| `useEffect` | Buscar a lista de comunicados quando o mural abre |

## Como a tela conversa com a API

1. Login: `POST /auth/login` → a API devolve o token JWT.
2. `GET /auth/me` → nome e perfil do usuário.
3. Cada chamada seguinte envia `Authorization: Bearer <token>`.
4. Erros da API (401, 403, 404, 422) aparecem na tela com a mensagem que ela mandou. Token vencido (401) volta para o login.

A API só aceita chamadas de navegador vindas dos endereços liberados na variável `FRONTEND_ORIGINS` (CORS). Em desenvolvimento, `http://localhost:5173` já vem liberado.

## Publicar no Render (Static Site)

1. **New + → Static Site**, mesmo repositório.
2. Root Directory: `ConnectPlus_front` · Build Command: `npm install && npm run build` · Publish Directory: `dist`.
3. Environment: `VITE_API_URL` = endereço da API.
4. **Redirects/Rewrites**: Source `/*`, Destination `/index.html`, Action **Rewrite** (sem isso, recarregar em `/mural` dá 404).
5. Na API, variável `FRONTEND_ORIGINS` = endereço do site publicado (ex.: `https://connectplus-front.onrender.com`).
