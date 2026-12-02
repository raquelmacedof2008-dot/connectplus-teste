// Página de login: formulário controlado com useState (como na aula de formulários).
import { useState } from 'react';
import Logo from '../Componente/Logo';
import { entrar, quemSouEu, textoDoErro } from '../api';

export default function Entrar({ aoEntrar }) {
  const [email, setEmail] = useState('');
  const [senha, setSenha] = useState('');
  const [erro, setErro] = useState('');
  const [enviando, setEnviando] = useState(false);

  async function aoEnviarFormulario(e) {
    e.preventDefault(); // impede o recarregamento da página

    if (!email || !senha) {
      setErro('Preencha o e-mail e a senha.');
      return;
    }

    setErro('');
    setEnviando(true);
    try {
      const { access_token } = await entrar(email, senha); // POST /auth/login
      const usuario = await quemSouEu(access_token); // GET /auth/me
      aoEntrar({ token: access_token, usuario });
    } catch (falha) {
      setErro(falha.status === 401 ? 'E-mail ou senha incorretos.' : textoDoErro(falha));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="pagina-entrar">
      <header className="entrar-topo">
        <Logo tamanho={36} />
        <span>ConnectPlus</span>
      </header>

      <main className="entrar-conteudo">
        <section className="entrar-chamada">
          <p className="sobretitulo">Central de Comunicados Corporativos</p>
          <h1>
            O aviso certo,<br />para a pessoa certa,<br />
            <span className="destaque">na hora certa.</span>
          </h1>
          <p className="entrar-texto">
            Administradores publicam e cuidam dos próprios comunicados. Colaboradores acompanham
            tudo num só lugar, sem e-mail perdido nem grupo lotado.
          </p>
          <ul className="selos">
            <li>Todos os avisos num só lugar</li>
            <li>Só quem publicou altera</li>
            <li>Acesso exclusivo da equipe</li>
          </ul>
        </section>

        <form className="cartao-login" onSubmit={aoEnviarFormulario} noValidate>
          <div>
            <h2>Entrar</h2>
            <p className="texto-suave">Use o e-mail e a senha que a empresa criou para você.</p>
          </div>

          <div className="grupo-campo">
            <label htmlFor="email">E-mail</label>
            <input
              id="email"
              type="email"
              autoComplete="username"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="voce@empresa.com"
            />
          </div>

          <div className="grupo-campo">
            <label htmlFor="senha">Senha</label>
            <input
              id="senha"
              type="password"
              autoComplete="current-password"
              value={senha}
              onChange={(e) => setSenha(e.target.value)}
              placeholder="••••••••"
            />
          </div>

          {/* Renderização condicional: só aparece se houver erro */}
          {erro && <p className="alerta alerta-erro" role="alert">{erro}</p>}

          <button type="submit" className="botao botao-principal botao-grande" disabled={enviando}>
            {enviando ? 'Entrando…' : 'Entrar no mural'}
          </button>

          <p className="aviso">
            Não há cadastro público: as contas são criadas pela empresa.
          </p>
        </form>
      </main>
    </div>
  );
}
