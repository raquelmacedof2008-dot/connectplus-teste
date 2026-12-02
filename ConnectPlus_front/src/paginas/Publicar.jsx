// Publicar ou editar um comunicado (a mesma tela serve para os dois).
// /publicar  → POST /comunicados
// /editar/12 → carrega o comunicado 12 e faz PUT /comunicados/12
import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { buscarComunicado, editarComunicado, publicarComunicado, textoDoErro } from '../api';

const LIMITE_TITULO = 200;
const LIMITE_CONTEUDO = 10000;

export default function Publicar({ sessao, aoSair }) {
  const { token, usuario } = sessao;
  const { id } = useParams(); // existe só na rota /editar/:id
  const editando = Boolean(id);
  const navigate = useNavigate();

  const [titulo, setTitulo] = useState('');
  const [conteudo, setConteudo] = useState('');
  const [erro, setErro] = useState('');
  const [enviando, setEnviando] = useState(false);

  // Ao editar, preenche o formulário com o comunicado atual.
  useEffect(() => {
    if (!editando) return;
    buscarComunicado(token, id)
      .then((c) => {
        setTitulo(c.titulo);
        setConteudo(c.conteudo);
      })
      .catch((falha) => (falha.status === 401 ? aoSair() : setErro(textoDoErro(falha))));
  }, [editando, id, token, aoSair]);

  async function aoEnviarFormulario(e) {
    e.preventDefault();

    if (!titulo.trim() || !conteudo.trim()) {
      setErro('Preencha o título e o conteúdo.');
      return;
    }

    setErro('');
    setEnviando(true);
    try {
      const dados = { titulo, conteudo };
      if (editando) await editarComunicado(token, id, dados);
      else await publicarComunicado(token, dados);
      navigate('/mural', { state: { aviso: editando ? 'Comunicado atualizado.' : 'Comunicado publicado.' } });
    } catch (falha) {
      if (falha.status === 401) aoSair();
      else setErro(textoDoErro(falha)); // 403 (não é o autor) ou 422 (dados inválidos)
    } finally {
      setEnviando(false);
    }
  }

  return (
    <main className="pagina">
      <Link to="/mural" className="voltar">← Voltar ao mural</Link>
      <div className="pagina-topo">
        <div>
          <p className="sobretitulo">{editando ? 'Editar comunicado' : 'Novo comunicado'}</p>
          <h1 className="titulo-pagina titulo-medio">O que a empresa precisa saber?</h1>
        </div>
      </div>

      <div className="publicar">
        <form className="cartao formulario" onSubmit={aoEnviarFormulario} noValidate>
          <div className="grupo-campo">
            <div className="rotulo-linha">
              <label htmlFor="titulo">Título</label>
              <span className="contador">{titulo.length} / {LIMITE_TITULO}</span>
            </div>
            <input
              id="titulo"
              type="text"
              className="campo-titulo"
              maxLength={LIMITE_TITULO}
              value={titulo}
              onChange={(e) => setTitulo(e.target.value)}
              placeholder="Ex.: Manutenção programada no sábado"
            />
          </div>

          <div className="grupo-campo">
            <div className="rotulo-linha">
              <label htmlFor="conteudo">Conteúdo</label>
              <span className="contador">{conteudo.length} / {LIMITE_CONTEUDO.toLocaleString('pt-BR')}</span>
            </div>
            <textarea
              id="conteudo"
              rows={7}
              maxLength={LIMITE_CONTEUDO}
              value={conteudo}
              onChange={(e) => setConteudo(e.target.value)}
              placeholder="O que os colaboradores precisam saber"
            />
          </div>

          <p className="aviso">O autor vem do seu login, não deste formulário: ninguém publica em nome de outra pessoa.</p>

          {erro && <p className="alerta alerta-erro" role="alert">{erro}</p>}

          <div className="botoes">
            <button type="submit" className="botao botao-principal botao-grande" disabled={enviando}>
              {enviando ? 'Enviando…' : editando ? 'Salvar alterações' : 'Publicar no mural'}
            </button>
            <Link to="/mural" className="botao botao-claro botao-grande">Cancelar</Link>
          </div>
        </form>

        <aside className="previa">
          <p className="texto-suave"><strong>Assim os colaboradores vão ver</strong></p>
          <article className="cartao cartao-previa">
            <span className="etiqueta etiqueta-coral">Prévia</span>
            <h3>{titulo || 'Título do comunicado'}</h3>
            <p className="cartao-texto">{conteudo || 'O texto do comunicado aparece aqui enquanto você digita.'}</p>
            <footer className="cartao-rodape">
              <span className="cartao-autor">{usuario.nome} · agora</span>
            </footer>
          </article>
        </aside>
      </div>
    </main>
  );
}
