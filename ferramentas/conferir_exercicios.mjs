// Confere as bancadas e os exercícios da loja fora do navegador: a solução escrita cumpre o que se pede, começar já resolvido não pode,
// e cada configuração oferecida existe em conteudo/medidas.json.
// Uso: node --experimental-default-type=module ferramentas/conferir_exercicios.mjs [--ver]
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
globalThis.localStorage ||= { getItem: () => null, setItem() {}, removeItem() {} };
globalThis.document ||= { documentElement: {}, addEventListener() {}, querySelector: () => null, getElementById: () => null };
const { contasVitrine, parecenca, mediaDe, preverNota, erroFator, sobram, simular, thompson } = await import('../js/jogo/tipos.js');
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), ler = f => JSON.parse(fs.readFileSync(path.join(R, 'conteudo', f), 'utf8')), C = ler('jogo.json'), M = ler('medidas.json').labs;
const falhas = [], n = {}, ver = process.argv.includes('--ver'), tx = (o, l) => (typeof o === 'string' ? o : o[l]);
const GEN = ['samba', 'forró', 'rock', 'jazz', 'eletrônica', 'MPB', 'brega', 'rap'];
const igual = (a, b) => JSON.stringify([...a].sort()) === JSON.stringify([...b].sort());
const op = (r, m) => (m.op === '>=' ? r >= m.x - 1e-9 : m.op === '>' ? r > m.x : r <= m.x + 1e-9);
const pedir = (lab, v) => { const k = Object.keys(M[lab])[0].split('|').map(p => { const c = p.split('=')[0]; return `${c}=${v[c]}`; }).join('|'); return M[lab][k] || null; };
const CONF = {
  bancada(o, ex) {
    const ids = ex.campos.map(c => c.id), visto = {}; let u, erros = 0;
    const todas = ex.campos.reduce((a, c) => a.flatMap(v => c.ops.map(x => ({ ...v, [c.id]: x.v }))), [{ ...ex.fixos }]);
    for (const v of todas) if (!pedir(ex.lab, v)) falhas.push(`${o}: falta medida para ${JSON.stringify(v)}`);
    for (const v0 of ex.solucao) {
      if (Object.keys(v0).some(k => !ids.includes(k))) falhas.push(`${o}: campo desconhecido na solução`);
      const v = { ...Object.fromEntries(ex.campos.map(c => [c.id, c.ini])), ...v0 }; ids.forEach(k => (visto[k] ||= new Set()).add(v[k])); u = pedir(ex.lab, { ...ex.fixos, ...v }); if (!u) { falhas.push(`${o}: solução sem medida ${JSON.stringify(v)}`); return; }
      if (ver) console.log(o, JSON.stringify(v), JSON.stringify(u.m), u.barras ? JSON.stringify(u.barras.slice(0, 5)) : ''); for (const k of ex.colunas) if (!Number.isFinite(u.m[k])) falhas.push(`${o}: coluna ${k} sem número`); erros = Math.max(erros, u.erros?.length || 0);
    }
    for (const m of ex.metas) { if (!op(u.m[m.m], m) || Object.entries(m.com || {}).some(([k, vs]) => !vs.includes(ex.solucao.at(-1)[k]))) falhas.push(`${o}: a solução não cumpre ${m.m} ${m.op} ${m.x} (deu ${u.m[m.m]})`); }
    if (ex.metas.length && ex.campos.every(c => c.ini != null) && !ex.cobrir && !ex.ler) { const i = pedir(ex.lab, { ...ex.fixos, ...Object.fromEntries(ex.campos.map(c => [c.id, c.ini])) }); if (ex.metas.every(m => op(i.m[m.m], m))) falhas.push(`${o}: já começa resolvida`); }
    for (const [k, vs] of Object.entries(ex.cobrir || {})) for (const x of vs) if (!visto[k]?.has(x)) falhas.push(`${o}: a solução não passa por ${k}=${x}`);
    if (ex.ler && erros < ex.ler) falhas.push(`${o}: a gaveta não tem ${ex.ler} erros`); if (ex.solucao.length > 9) falhas.push(`${o}: mais rodadas do que o caderno guarda`); if (ex.prever && !ex.prever.ops[ex.prever.certa]) falhas.push(`${o}: previsão sem certa`);
  },
  vitrine(o, ex) {
    const passa = l => l.length === ex.lugares && ex.metas.every(m => { const r = contasVitrine(ex, l); return m.m === 'lugar' ? l.indexOf(m.d) >= 0 && l.indexOf(m.d) < m.x : op(r[m.m], m); });
    if (ver) console.log(o, JSON.stringify(contasVitrine(ex, ex.solucao))); if (!passa(ex.solucao)) falhas.push(`${o}: a solução não cumpre as metas: ${JSON.stringify(contasVitrine(ex, ex.solucao))}`); if (passa(ex.ini || [])) falhas.push(`${o}: já começa resolvida`);
    const simples = ex.cands.map((c, i) => [c.p, i]).sort((a, b) => b[0] - a[0]).slice(0, ex.lugares).map(x => x[1]); if (passa(simples)) falhas.push(`${o}: basta pôr os maiores números`);
    if (new Set(ex.cands.map(c => c.t)).size !== ex.cands.length) falhas.push(`${o}: disco repetido`); if (!ex.nomes) for (const c of ex.cands) { const d = C.discos.find(x => x[0] === c.t); if (!d) falhas.push(`${o}: o disco ${c.t} não existe na loja`); else if (GEN[d[1]] !== tx(c.g, 'pt')) falhas.push(`${o}: ${c.t} é ${GEN[d[1]]}`); }
  },
  podar(o, ex) { for (const c of ex.conj) { const partes = ex.conj.filter(x => x.i.length === c.i.length - 1 && [...x.k].every(k => c.k.includes(k))); if (c.i.length > 1 && partes.length !== c.i.length) falhas.push(`${o}: faltam partes de ${c.k}`); if (partes.some(x => x.n < c.n)) falhas.push(`${o}: ${c.k} aparece mais do que uma parte`); } if (!ex.conj.some(c => c.n < ex.min)) falhas.push(`${o}: nada raro`); },
  tabelar(o, ex) { const q = ex.linhas.flatMap(l => l.v).filter(v => v && typeof v === 'object' && 'r' in v); if (!q.length || q.some(v => !Number.isFinite(v.r))) falhas.push(`${o}: campo sem resposta`); ex.linhas.forEach(l => { if (l.v.length !== ex.colunas.length) falhas.push(`${o}: linha ${tx(l.rot, 'pt')} torta`); }); },
  vizinhos(o, ex) {
    const P = ex.pessoas, s = c => P.map((p, j) => [parecenca(P[0].v, p.v, c), j]).slice(1).filter(([, j]) => P[j].v[ex.alvo] != null).sort((a, b) => b[0] - a[0]), bem = s(true), cru = s(false); if (ver) console.log(o, 'com média', JSON.stringify(bem), 'sem', JSON.stringify(cru), 'prevê', preverNota(P, bem.slice(0, ex.k).map(x => x[1]), ex.alvo, true), preverNota(P, cru.slice(0, ex.k).map(x => x[1]), ex.alvo, false));
    if (P[0].v[ex.alvo] != null) falhas.push(`${o}: a nota a prever já existe`); if (bem[ex.k - 1][0] - (bem[ex.k]?.[0] ?? -1) < .05) falhas.push(`${o}: empate entre vizinhos`); if (bem[ex.k - 1][0] <= 0) falhas.push(`${o}: vizinho de gosto contrário`); if (igual(bem.slice(0, ex.k).map(x => x[1]), cru.slice(0, ex.k).map(x => x[1]))) falhas.push(`${o}: descontar a média não muda os vizinhos`);
  },
  fatores(o, ex) { const e = erroFator(ex, ex.solucao), z = erroFator(ex, ex.solucao.map(() => 0)); if (ver) console.log(o, e, z); if (e > ex.erro) falhas.push(`${o}: a solução erra ${e}`); if (z <= ex.erro) falhas.push(`${o}: já começa resolvido`); if (ex.solucao.some(x => Math.abs(x) > 2 || Math.abs(x * 10 - Math.round(x * 10)) > 1e-6)) falhas.push(`${o}: a régua não chega na solução`); },
  perguntar(o, ex) { const ok = f => f.length && f.length <= ex.max && sobram(ex, f).length <= ex.meta && sobram(ex, f).length > 0 && !f.some(i => ex.perguntas[i].sensivel); if (ver) console.log(o, sobram(ex, ex.solucao).length); if (!ok(ex.solucao)) falhas.push(`${o}: a solução não serve (${sobram(ex, ex.solucao).length})`); let c = 0, t = 0; for (let m = 1; m < 1 << ex.perguntas.length; m++) { const f = ex.perguntas.map((_, i) => i).filter(i => m >> i & 1); if (f.length !== ex.max) continue; t++; if (ok(f)) c++; } if (c > t / 3) falhas.push(`${o}: fácil demais, ${c} de ${t} servem`); },
  semanas(o, ex) { const val = r => { const u = simular(ex, r).at(-1); return [ex.metas.every(m => op(u[m.m], m)), u]; }; for (const s of ex.sinais ? ['soma', 'taxa'] : ['soma']) for (let v = 0; v < Math.min(4, ex.lugares); v++) { const [k, u] = val({ vagas: v, sinal: s }); if (ver) console.log(o, s, v, k, u.vendas, u.nunca); if (v === 0 && s === 'soma' && k) falhas.push(`${o}: a regra de partida já serve`); } if (!val(ex.solucao)[0]) falhas.push(`${o}: a solução não cumpre`); },
  bandit(o, ex) { if (ex.taxas.some(t => t <= 0 || t >= 1)) falhas.push(`${o}: taxa estranha`); if (ex.solucao.length * ex.bloco > ex.visitas) falhas.push(`${o}: a solução gasta visitas demais`); },
};
const passar = (o, ex) => { if (CONF[ex.tipo]) { n[ex.tipo] = (n[ex.tipo] || 0) + 1; CONF[ex.tipo](o, ex); } };
for (const m of Object.values(C.missoes)) [...m.etapas, m.transf, ...m.revisao].forEach((e, i) => passar(`${m.id}.${i + 1}`, e));
(C.projeto?.decisoes || []).forEach((d, i) => d.lab && passar(`projeto.${i + 1}`, d.lab));
{ // oficina livre: toda combinação oferecida precisa existir nas medidas
  const { BANCADAS } = await import('../js/jogo/oficina.js');
  for (const b of BANCADAS) for (const v of b.campos.reduce((a, c) => a.flatMap(x => c.ops.map(o => ({ ...x, [c.id]: o.v }))), [{}])) {
    const L = M[b.id], k = Object.keys(L)[0].split('|').map(p => p.split('=')[0]).map(c => `${c}=${v[c]}`).join('|'); if (!L[k]) falhas.push(`oficina ${b.id}: sem medida para ${k}`);
  }
}
console.log(Object.entries(n).map(([k, v]) => `${v} ${k}`).join(', '));
if (falhas.length) { console.log('FALHOU:\n  ' + falhas.join('\n  ')); process.exit(1); }
console.log('ok: todos têm solução e nenhum começa resolvido');
