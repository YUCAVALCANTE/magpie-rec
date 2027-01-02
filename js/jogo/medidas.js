// Magpie.rec: os resultados guardados (conteudo/medidas.json) e os quadros que os mostram.
// As contas foram feitas antes, por ferramentas/gerar_medidas.py (NumPy) e medir_modelos.py (PyTorch), sobre a clientela simulada da loja. Esta página só mostra.
import { tx, L } from './i18n.js';
import { h } from './ui.js';
let M = null, indo = null;
export async function comMedidas() {
  if (M) return M;
  indo ||= fetch('conteudo/medidas.json?v=1').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
  try { M = await indo; } catch (e) { indo = null; throw e; }
  return M;
}
export const medida = (lab, v) => { const k = Object.keys(M.labs[lab])[0].split('|').map(p => { const c = p.split('=')[0]; return `${c}=${v[c]}`; }).join('|'), r = M.labs[lab][k]; if (!r) throw new Error(`${lab}: ${k}`); return r; };
export const discos = () => M?.discos || [];
export const GENERO = [['samba', 'samba'], ['forró', 'forró'], ['rock', 'rock'], ['jazz', 'jazz'], ['eletrônica', 'electronic'], ['MPB', 'MPB'], ['brega', 'brega'], ['rap', 'rap']];
export const genero = g => L(...GENERO[g]);
const br = x => String(x).replace('.', L(',', '.'));
export const pct = x => { const v = x * 100; return `${br((v > 0 && v < 1 || v > 99 && v < 100 ? v.toFixed(1) : v.toFixed(0)))}%`; };
const pct1 = x => `${br((x * 100).toFixed(1))}%`, int = x => Math.round(x).toLocaleString(L('pt-BR', 'en-GB')), d3 = x => br(x.toFixed(3)), d2 = x => br(x.toFixed(2)), d1 = x => br(x.toFixed(1));
const sinal = x => `${x < 0 ? '−' : '+'}${br(Math.abs(x * 100).toFixed(1))}`;
export const MEDIDAS = {
  ndcg: [() => 'NDCG@10', d3], p10: [() => 'P@10', d3], r10: [() => 'Recall@10', d3], map: [() => 'MAP@10', d3],
  gosta: [() => L('A pessoa gostaria', 'They\'d like it'), pct1], gosta1: [() => L('A pessoa gostaria', 'They\'d like it'), pct1], menos: [() => L('Menor nº de notas', 'Fewest ratings'), int], gen10: [() => L('Gêneros', 'Genres'), int],
  regras: [() => L('Regras', 'Rules'), int], contados: [() => L('Conjuntos contados', 'Sets counted'), int], sacola: [() => L('Terminam em sacola', 'End in bag'), int], liftmin: [() => L('Menor lift', 'Lowest lift'), x => (x ? d2(x) : '—')],
  gen: [() => L('Gêneros por lista', 'Genres per list'), d1], repete: [() => L('Bandas repetidas', 'Repeated bands'), d1], cob: [() => L('Cobertura', 'Coverage'), pct], nunca: [() => L('Nunca mostrados', 'Never shown'), int], gini: [() => 'Gini', d2], pouco: [() => L('Discos pouco ouvidos', 'Little-heard records'), pct], semresp: [() => L('Sem resposta', 'No answer'), pct],
  rmse: [() => 'RMSE', d3], cobre: [() => L('Achou vizinho', 'Found a neighbour'), pct], rtr: [() => L('Erro no treino', 'Training error'), d3], rte: [() => L('Erro no teste', 'Test error'), d3], numeros: [() => L('Números guardados', 'Numbers stored'), int],
  respondem: [() => L('Sabem responder', 'Can answer'), pct], toques: [() => L('Toques', 'Taps'), int],
  fas: [() => L('Fãs que receberam', 'Fans who got it'), pct], outros: [() => L('Outros que receberam', 'Others who got it'), pct], mostrado: [() => L('Listas com o disco', 'Lists with the record'), int],
  achou: [() => L('Achou dos 10 melhores', 'Found of the top 10'), pct1], contas: [() => L('Comparações', 'Comparisons'), int], caras: [() => L('Contas caras', 'Expensive calls'), int],
  fora: [() => L('Nunca mostrados', 'Never shown'), int], fatia: [() => L('Fatia dos 10 mais', 'Share of the top 10'), pct], bons: [() => L('Descobertas boas', 'Good finds'), int],
  ta: [() => L('Vendeu em A', 'Sold in A'), pct1], tb: [() => L('Vendeu em B', 'Sold in B'), pct1], lo: [() => L('Diferença, de', 'Difference, from'), sinal], hi: [() => L('até (pontos)', 'to (points)'), sinal], acusa: [() => L('Acusaria diferença', 'Would flag a gap'), pct],
  perdidas: [() => L('Vendas perdidas', 'Sales lost'), d1], naC: [() => L('Visitas na melhor', 'Visits to the best'), pct], acertou: [() => L('Apontou a melhor', 'Named the best'), pct], pior: [() => L('Visitas na pior', 'Visits to the worst'), pct],
  linhas: [() => L('Registros por pessoa', 'Records per person'), d1],
};
// barras deitadas: nome, faixa de cor e valor escrito
export function barras(bs, { legenda = null, fmt = bs.every(b => Number.isInteger(b[1])) ? int : d2 } = {}) {
  const m = Math.max(...bs.map(b => b[1])) || 1;
  return h('figure', { class: 'barras' }, h('ol', {}, bs.map(([w, v]) => { const i = h('i'); i.style.width = `${Math.max(1, v / m * 100)}%`; return h('li', {}, h('span', { class: 'bar-w' }, w), h('span', { class: 'bar-t', 'aria-hidden': 'true' }, i), h('span', { class: 'bar-v' }, fmt(v))); })), legenda ? h('figcaption', { class: 'small' }, tx(legenda)) : null);
}
// os dez discos que o Juca recebe, com a marca de quais ele de fato gostaria de ouvir
export const listaDoJuca = l => { const n = l.filter(x => x[1]).length; return h('section', { class: 'lj' }, h('p', { class: 'q-tit' }, L('A lista do Juca nesta rodada', 'Juca\'s list in this run')), h('ol', { class: 'lj-l' }, l.map(([i, ok]) => { const d = discos()[i]; return h('li', { class: ok ? 'passou' : '' }, h('b', {}, d.t), h('small', {}, `${d.b} · ${genero(d.g)}`), ok ? h('span', { class: 'lj-ok' }, L('✓ ele gostaria', '✓ he\'d like it')) : null); })),
  h('p', { class: 'small' }, L(`${n} de 10 ele gostaria de ouvir. Só dá para saber porque o gosto dele foi inventado junto com a loja.`, `He'd enjoy ${n} of 10. We only know because his taste was made up along with the store.`))); };
// as regras que o Apriori deixou passar, da mais forte para a mais fraca
const ITEM = { agulha: 'needle', sacola: 'bag', escova: 'brush', 'plástico': 'plastic sleeve', 'toca-discos': 'turntable', cabo: 'cable', 'pôster': 'poster', 'caixa de som': 'speaker', flanela: 'cloth' };
const itens = x => L(x, ITEM[x] || x);
export const regras = (rs, n) => (rs.length ? h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Regras encontradas', 'Rules found') }, h('table', { class: 'tab-papel ct-tab so-leitura' }, h('caption', {}, n > rs.length ? L(`As ${rs.length} primeiras de ${n} regras`, `The first ${rs.length} of ${n} rules`) : L('As regras que passaram', 'The rules that passed')),
  h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, L('Quem leva', 'Who buys')), h('th', { scope: 'col' }, L('leva também', 'also buys')), h('th', { scope: 'col', class: 'num' }, L('Confiança', 'Confidence')), h('th', { scope: 'col', class: 'num' }, 'Lift'))),
  h('tbody', {}, rs.map(r => h('tr', {}, h('th', { scope: 'row' }, itens(r[0])), h('td', { 'data-rot': L('leva também', 'also buys') }, itens(r[1])), h('td', { class: 'num', 'data-rot': L('Confiança', 'Confidence') }, pct(r[3])), h('td', { class: 'num', 'data-rot': 'Lift' }, d2(r[4]))))))) : h('p', { class: 'bar-vazia' }, L('Nenhuma regra passou por esses filtros.', 'No rule got through these filters.')));
export const serieSemanas = s => h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Semana a semana', 'Week by week') }, h('table', { class: 'tab-papel' }, h('caption', {}, L('A mesma regra, semana a semana', 'The same rule, week by week')), h('thead', {}, h('tr', {}, [L('Semana', 'Week'), L('Fora da vitrine naquela semana', 'Out of the window that week'), L('Fatia dos 10 mais', 'Share of the top 10'), L('Descobertas boas até ali', 'Good finds so far')].map((x, i) => h('th', { scope: 'col', class: i ? 'num' : null }, x)))),
  h('tbody', {}, [0, 2, 5, 8, 11].map(i => h('tr', {}, h('th', { scope: 'row' }, String(i + 1)), h('td', { class: 'num' }, String(s[i][0])), h('td', { class: 'num' }, pct(s[i][2])), h('td', { class: 'num' }, int(s[i][3])))))));
export const perguntados = ids => (ids.length ? h('p', { class: 'small' }, L('Discos perguntados: ', 'Records asked about: '), ids.map(i => `${discos()[i].t} (${genero(discos()[i].g)})`).join(', ')) : null);
