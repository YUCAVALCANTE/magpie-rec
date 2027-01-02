// Magpie.rec: as compras da pessoa, na oficina livre. Lê o texto e roda o Apriori aqui mesmo, no aparelho.
// Aceita uma compra por linha, com os itens separados por vírgula, ponto e vírgula ou tabulação; ou uma tabela de duas colunas (número da compra, item).
export const LIMITE = { compras: 20000, itens: 400 };
const tira = x => x.trim().replace(/^"(.*)"$/, '$1').replaceAll('""', '"').trim();
// separa fora das aspas: em "pão, integral",café são dois itens
function partir(l, sep) { const r = ['']; let dentro = false; for (const c of l) { if (c === '"' && (dentro || !r[r.length - 1].trim())) dentro = !dentro; if (c === sep && !dentro) r.push(''); else r[r.length - 1] += c; } return dentro ? l.split(sep) : r; }
const fora = l => l.replace(/(^|[;,\t])\s*"[^"]*"/g, '$1');
export function lerCestas(txt) {
  const linhas = txt.replace(/^\ufeff/, '').split(/\r?\n/).map(l => l.trim()).filter(Boolean); if (!linhas.length) return { cestas: [], tabela: false };
  const sep = [';', '\t', ','].find(s => linhas.some(l => fora(l).includes(s))) || ',', partes = linhas.map(l => partir(l, sep).map(tira).filter(Boolean));
  const ids = partes.map(p => p[0]), repete = ids.length - new Set(ids).size; // em “número, item”, a primeira coluna se repete e é quase toda de números
  const tabela = partes.length > 3 && partes.every(p => p.length === 2) && repete > 0 && ids.slice(1).filter(x => /^\D{0,3}\d+$/.test(x)).length >= (ids.length - 1) * .9;
  if (!tabela) return { cestas: partes.map(p => [...new Set(p)]).slice(0, LIMITE.compras), tabela };
  const m = new Map(); partes.slice(/\d/.test(ids[0]) ? 0 : 1).forEach(([k, x]) => { if (!m.has(k)) m.set(k, new Set()); m.get(k).add(x); });
  return { cestas: [...m.values()].map(s => [...s]).slice(0, LIMITE.compras), tabela };
}
// pares e itens frequentes; o par só é contado quando os dois itens, sozinhos, passam do mínimo (a poda do Apriori)
export function regrasDe(cestas, { suporte = .02, confianca = .3, lift = 1.2 } = {}) {
  const N = cestas.length, um = new Map(), dois = new Map(), min = Math.max(2, Math.ceil(suporte * N - 1e-9));
  cestas.forEach(c => c.forEach(x => um.set(x, (um.get(x) || 0) + 1)));
  const fre = [...um].filter(([, n]) => n >= min).sort((a, b) => b[1] - a[1]).slice(0, LIMITE.itens), ok = new Map(fre.map(([x], i) => [x, i]));
  cestas.forEach(c => { const v = c.filter(x => ok.has(x)).sort((a, b) => ok.get(a) - ok.get(b)); for (let i = 0; i < v.length; i++) for (let j = i + 1; j < v.length; j++) { const k = `${ok.get(v[i])}|${ok.get(v[j])}`; dois.set(k, (dois.get(k) || 0) + 1); } });
  const rs = [];
  for (const [k, n] of dois) { if (n < min) continue; const [a, b] = k.split('|').map(i => fre[+i]);
    for (const [[x, nx], [y, ny]] of [[a, b], [b, a]]) { const conf = n / nx, lf = conf / (ny / N); if (conf >= confianca && lf >= lift) rs.push({ se: x, entao: y, n, suporte: n / N, confianca: conf, lift: lf }); } }
  return { N, min, itens: um.size, top: [...um].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])), regras: rs.sort((a, b) => b.lift - a.lift || b.n - a.n) };
}
