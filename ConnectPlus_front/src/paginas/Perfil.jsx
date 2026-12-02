// Perfil: mostra quem está logado e o que esse perfil pode fazer (matriz de permissões).
export default function Perfil({ sessao }) {
  const { usuario } = sessao;
  const ehAdmin = usuario.perfil === 'administrador';

  const permissoes = [
    { acao: 'Consultar comunicados', pode: true },
    { acao: 'Publicar comunicado', pode: ehAdmin },
    { acao: 'Editar e excluir os próprios', pode: ehAdmin },
    { acao: 'Editar ou excluir os de outra pessoa', pode: false },
  ];

  return (
    <main className="pagina">
      <div className="pagina-topo">
        <div>
          <p className="sobretitulo">Meu perfil</p>
          <h1 className="titulo-pagina titulo-medio">{usuario.nome}</h1>
        </div>
      </div>

      <div className="perfil">
        <section className="cartao cartao-escuro">
          <p className="texto-suave-escuro">Acesso de</p>
          <h2>{usuario.nome}</h2>
          <p>{usuario.email}</p>
          <span className="etiqueta etiqueta-coral">{ehAdmin ? 'Administrador' : 'Colaborador'}</span>
        </section>

        <section className="cartao">
          <h2 className="titulo-secao">O que você pode fazer</h2>
          <ul className="permissoes">
            {permissoes.map((p) => (
              <li key={p.acao}>
                <span>{p.acao}</span>
                <span className={p.pode ? 'selo-pode' : 'selo-bloqueado'}>{p.pode ? 'Pode' : 'Bloqueado'}</span>
              </li>
            ))}
          </ul>
          <p className="aviso">Quem decide é sempre a API: mesmo que alguém tente pelo Swagger, o bloqueio responde 403.</p>
        </section>
      </div>
    </main>
  );
}
