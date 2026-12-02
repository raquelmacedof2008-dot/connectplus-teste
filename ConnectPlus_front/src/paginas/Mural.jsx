// Mural: lista os comunicados que vêm da API (GET /comunicados).
import { useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import CartaoComunicado from '../Componente/CartaoComunicado';
import { listarComunicados, excluirComunicado, textoDoErro } from '../api';

export default function Mural({ sessao, aoSair }) {
  const { usuario, token } = sessao;
  const ehAdmin = usuario.perfil === 'administrador';
  const location = useLocation();

  const [comunicados, setComunicados] = useState([]);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState('');
  const [aviso, setAviso] = useState(location.state?.aviso || '');
  const [filtro, setFiltro] = useState('todos');
  const [aExcluir, setAExcluir] = useState(null);

  // useEffect: busca a lista uma vez, quando a página abre.
  useEffect(() => {
    listarComunicados(token)
      .then(setComunicados)
      .catch((falha) => (falha.status === 401 ? aoSair() : setErro(textoDoErro(falha))))
      .finally(() => setCarregando(false));
  }, [token, aoSair]);

  async function confirmarExclusao() {
    try {
      await excluirComunicado(token, aExcluir.id); // DELETE /comunicados/{id}
      setComunicados(comunicados.filter((c) => c.id !== aExcluir.id));
      setAviso('Comunicado excluído.');
      setErro('');
    } catch (falha) {
      setErro(textoDoErro(falha));
    }
    setAExcluir(null);
  }

  const meus = comunicados.filter((c) => c.autor.id === usuario.id);
  const visiveis = filtro === 'meus' ? meus : comunicados;
  const [primeiro, ...demais] = visiveis;
  const [hoje] = useState(() => new Date().toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }));

  return (
    <main className="pagina">
      <div className="pagina-topo">
        <div>
          <p className="sobretitulo">{hoje}</p>
          <h1 className="titulo-pagina">Mural</h1>
        </div>

        <div className="pagina-acoes">
          {ehAdmin && (
            <div className="filtro" role="group" aria-label="Filtrar comunicados">
              <button type="button" className={filtro === 'todos' ? 'ativo' : ''} aria-pressed={filtro === 'todos'} onClick={() => setFiltro('todos')}>
                Todos · {comunicados.length}
              </button>
              <button type="button" className={filtro === 'meus' ? 'ativo' : ''} aria-pressed={filtro === 'meus'} onClick={() => setFiltro('meus')}>
                Publicados por mim · {meus.length}
              </button>
            </div>
          )}
          {ehAdmin && <Link to="/publicar" className="botao botao-principal">+ Novo comunicado</Link>}
        </div>
      </div>

      {aviso && <p className="alerta alerta-ok" role="status">{aviso}</p>}
      {erro && <p className="alerta alerta-erro" role="alert">{erro}</p>}

      {aExcluir && (
        <div className="confirmacao" role="alertdialog" aria-label="Confirmar exclusão">
          <span>Excluir <strong>{aExcluir.titulo}</strong>? Isso não pode ser desfeito.</span>
          <button type="button" className="botao botao-perigo" onClick={confirmarExclusao}>Excluir</button>
          <button type="button" className="botao botao-claro" onClick={() => setAExcluir(null)}>Cancelar</button>
        </div>
      )}

      {carregando && <p className="texto-suave">Carregando comunicados… (a API gratuita pode levar até 1 minuto para acordar)</p>}

      {!carregando && visiveis.length === 0 && (
        <div className="vazio">
          <h2>Nenhum comunicado por aqui</h2>
          <p>{ehAdmin ? 'Publique o primeiro aviso para a equipe.' : 'Quando um administrador publicar, ele aparece aqui.'}</p>
        </div>
      )}

      {primeiro && (
        <div className="mural">
          <CartaoComunicado comunicado={primeiro} usuario={usuario} destaque aoExcluir={setAExcluir} />
          <div className="grade">
            {demais.map((c) => (
              <CartaoComunicado key={c.id} comunicado={c} usuario={usuario} aoExcluir={setAExcluir} />
            ))}
          </div>
        </div>
      )}

      {!ehAdmin && !carregando && (
        <p className="aviso aviso-leitura">Você está no modo leitura: só administradores publicam comunicados.</p>
      )}
    </main>
  );
}
