import { Link, NavLink } from 'react-router-dom';
import Logo from './Logo';

// Menu de navegação: aparece em todas as páginas depois do login.
// NavLink marca sozinho a página atual (classe "active").
export default function Menu({ usuario, aoSair }) {
  const ehAdmin = usuario.perfil === 'administrador';
  const iniciais = usuario.nome.split(' ').map((p) => p[0]).slice(0, 2).join('').toUpperCase();

  return (
    <header className="menu">
      <div className="menu-conteudo">
        <Link to="/mural" className="marca">
          <Logo tamanho={32} />
          <span>ConnectPlus</span>
        </Link>

        <nav className="menu-links" aria-label="Navegação principal">
          <NavLink to="/mural">Mural</NavLink>
          {ehAdmin && <NavLink to="/publicar">Publicar</NavLink>}
          <NavLink to="/perfil">Meu perfil</NavLink>
        </nav>

        <div className="menu-usuario">
          <span className="avatar" aria-hidden="true">{iniciais}</span>
          <span className="menu-nome">
            <strong>{usuario.nome}</strong>
            <small>{ehAdmin ? 'Administrador' : 'Colaborador'}</small>
          </span>
          <button type="button" className="botao botao-claro" onClick={aoSair}>Sair</button>
        </div>
      </div>
    </header>
  );
}
