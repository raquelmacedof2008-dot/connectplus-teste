// Um comunicado do mural. Recebe os dados por props.
// Os botões Editar/Excluir só aparecem para o autor (a API também confere: 403).
import { Link } from 'react-router-dom';
import { formatarData } from '../api';

export default function CartaoComunicado({ comunicado, usuario, destaque, aoExcluir }) {
  const ehAutor = comunicado.autor.id === usuario.id;
  const ehAdmin = usuario.perfil === 'administrador';
  const iniciais = comunicado.autor.nome.split(' ').map((p) => p[0]).slice(0, 2).join('').toUpperCase();

  return (
    <article className={destaque ? 'cartao cartao-destaque' : 'cartao'}>
      {destaque && (
        <div className="etiquetas">
          <span className="etiqueta etiqueta-coral">Mais recente</span>
          {ehAutor && <span className="etiqueta etiqueta-contorno">Você publicou</span>}
        </div>
      )}

      {destaque ? <h2>{comunicado.titulo}</h2> : <h3>{comunicado.titulo}</h3>}
      <p className="cartao-texto">{comunicado.conteudo}</p>

      <footer className="cartao-rodape">
        <span className="avatar avatar-pequeno" aria-hidden="true">{iniciais}</span>
        <span className="cartao-autor">
          {ehAutor ? 'Você' : comunicado.autor.nome} · {formatarData(comunicado.data_publicacao)}
        </span>

        {ehAdmin && ehAutor && (
          <span className="cartao-acoes">
            <Link to={`/editar/${comunicado.id}`} className="botao botao-claro botao-pequeno">Editar</Link>
            <button type="button" className="botao botao-perigo botao-pequeno" onClick={() => aoExcluir(comunicado)}>
              Excluir
            </button>
          </span>
        )}
        {ehAdmin && !ehAutor && <span className="cadeado">Só o autor edita</span>}
      </footer>
    </article>
  );
}
