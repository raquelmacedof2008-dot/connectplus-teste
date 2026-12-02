// Componente principal: guarda quem está logado e define as rotas (React Router).
import { useState } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Menu from './Componente/Menu';
import Entrar from './paginas/Entrar';
import Mural from './paginas/Mural';
import Publicar from './paginas/Publicar';
import Perfil from './paginas/Perfil';
import Erro404 from './paginas/Erro404';

// A sessão fica guardada enquanto a aba estiver aberta (sessionStorage).
function lerSessao() {
  try {
    return JSON.parse(sessionStorage.getItem('connectplus-sessao'));
  } catch {
    return null;
  }
}

export default function App() {
  // sessao = { token, usuario: { id, nome, email, perfil } } ou null
  const [sessao, setSessao] = useState(lerSessao);

  function aoEntrar(novaSessao) {
    sessionStorage.setItem('connectplus-sessao', JSON.stringify(novaSessao));
    setSessao(novaSessao);
  }

  function aoSair() {
    sessionStorage.removeItem('connectplus-sessao');
    setSessao(null);
  }

  // Páginas protegidas: sem login, volta para a tela de entrar.
  function protegida(pagina) {
    return sessao ? pagina : <Navigate to="/" replace />;
  }

  const ehAdmin = sessao?.usuario.perfil === 'administrador';

  return (
    <BrowserRouter>
      {/* Menu aparece em todas as páginas, depois do login */}
      {sessao && <Menu usuario={sessao.usuario} aoSair={aoSair} />}

      <Routes>
        <Route path="/" element={sessao ? <Navigate to="/mural" replace /> : <Entrar aoEntrar={aoEntrar} />} />
        <Route path="/mural" element={protegida(<Mural sessao={sessao} aoSair={aoSair} />)} />
        <Route
          path="/publicar"
          element={protegida(ehAdmin ? <Publicar sessao={sessao} aoSair={aoSair} /> : <Navigate to="/mural" replace />)}
        />
        <Route
          path="/editar/:id"
          element={protegida(ehAdmin ? <Publicar sessao={sessao} aoSair={aoSair} /> : <Navigate to="/mural" replace />)}
        />
        <Route path="/perfil" element={protegida(<Perfil sessao={sessao} />)} />

        {/* Página que aparece quando nenhuma rota combina */}
        <Route path="*" element={<Erro404 />} />
      </Routes>
    </BrowserRouter>
  );
}
