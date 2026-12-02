// Página quando a rota não existe.
import { Link } from 'react-router-dom';

export default function Erro404() {
  return (
    <main className="pagina pagina-404">
      <p className="sobretitulo">Erro 404</p>
      <h1 className="titulo-pagina">Página não encontrada</h1>
      <p className="texto-suave">O endereço que você procurou não existe.</p>
      <Link to="/" className="botao botao-principal">Voltar ao início</Link>
    </main>
  );
}
