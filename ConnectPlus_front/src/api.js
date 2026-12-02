// Tudo o que conversa com a API fica neste arquivo.
// O endereço vem do arquivo .env (VITE_API_URL); sem ele, usa a API publicada.
const API_URL = (import.meta.env.VITE_API_URL || 'https://connectplus-teste.onrender.com').replace(/\/$/, '');

// Erro com o código HTTP (401, 403, 404, 422...) e a mensagem que a API mandou.
export class ErroApi extends Error {
  constructor(status, mensagem, detalhes) {
    super(mensagem);
    this.status = status;
    this.detalhes = detalhes || [];
  }
}

// Função central: monta a requisição, envia o token e trata a resposta.
async function chamar(caminho, { metodo = 'GET', token, corpo, formulario } = {}) {
  const cabecalhos = {};
  if (token) cabecalhos.Authorization = `Bearer ${token}`;

  let body;
  if (formulario) {
    body = new URLSearchParams(formulario); // o login usa o formato de formulário (OAuth2)
  } else if (corpo) {
    cabecalhos['Content-Type'] = 'application/json';
    body = JSON.stringify(corpo);
  }

  let resposta;
  try {
    resposta = await fetch(API_URL + caminho, { method: metodo, headers: cabecalhos, body });
  } catch {
    throw new ErroApi(0, 'Não foi possível falar com a API. Ela pode estar acordando (até 1 minuto). Tente de novo.');
  }

  if (resposta.status === 204) return null; // exclusão: sem conteúdo

  const dados = await resposta.json().catch(() => null);
  if (!resposta.ok) {
    // A API sempre responde erros no formato {"error": {"code", "message", "details"}}
    const erro = dados?.error;
    throw new ErroApi(resposta.status, erro?.message || 'Algo deu errado.', erro?.details);
  }
  return dados;
}

export function entrar(email, senha) {
  return chamar('/auth/login', { metodo: 'POST', formulario: { username: email, password: senha } });
}

export function quemSouEu(token) {
  return chamar('/auth/me', { token });
}

export function listarComunicados(token) {
  return chamar('/comunicados', { token });
}

export function buscarComunicado(token, id) {
  return chamar(`/comunicados/${id}`, { token });
}

export function publicarComunicado(token, dados) {
  return chamar('/comunicados', { metodo: 'POST', token, corpo: dados });
}

export function editarComunicado(token, id, dados) {
  return chamar(`/comunicados/${id}`, { metodo: 'PUT', token, corpo: dados });
}

export function excluirComunicado(token, id) {
  return chamar(`/comunicados/${id}`, { metodo: 'DELETE', token });
}

// Transforma os detalhes de um erro 422 num texto curto para mostrar na tela.
export function textoDoErro(erro) {
  const detalhes = (erro.detalhes || [])
    .map((d) => `${d.field ? d.field + ': ' : ''}${String(d.message).replace(/^Value error, /, '')}`)
    .join(' · ');
  return detalhes ? `${erro.message} ${detalhes}` : erro.message;
}

// A API guarda as datas em UTC; aqui viram o horário local, no formato brasileiro.
export function formatarData(texto) {
  const comFuso = /[zZ]|[+-]\d\d:\d\d$/.test(texto) ? texto : texto + 'Z';
  return new Date(comFuso).toLocaleString('pt-BR', {
    day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit',
  });
}
