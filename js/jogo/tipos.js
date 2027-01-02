// Magpie.rec: os exercícios da loja de discos. Cada um faz as contas na hora e confere a própria resposta.
//   vitrine    montar a lista ordenada de um freguês, com as metas mudando a cada troca
//   podar      o Apriori à mão: contar um conjunto ou podar sem contar
//   tabelar    preencher as contas de uma tabela (suporte, confiança, lift, DCG…)
//   vizinhos   descontar a média de cada pessoa e escolher de quem copiar o gosto
//   fatores    mexer nos números escondidos de uma pessoa até a tabela de notas fechar
//   perguntar  o que perguntar a quem acabou de entrar
//   semanas    a vitrine de hoje vira o dado de amanhã: seis semanas de loja
//   bandit     repartir visitas entre três vitrines sem saber qual vende mais
// Nada depende só de cor: cada estado tem sinal ou palavra. Tudo funciona pelo teclado.
import { tx, L } from './i18n.js';
import { h, rico, limpar, anunciar } from './ui.js';
import { capinha } from './capinha.js';

let serie = 0;
const novo = p => `${p}-${++serie}`;
const oculto = s => h('span', { class: 'visualmente-oculto' }, s);
// fora da loja de discos, o exercício traz as próprias palavras em `nomes`
const nome = (ex, k, pt, en, v = {}) => (ex.nomes?.[k] ? tx(ex.nomes[k]) : L(pt, en)).replace(/\{(\w)\}/g, (_, x) => v[x]);
const br = (x, c = 2) => String(+x.toFixed(c)).replace('.', L(',', '.')).replace('-', '−');
const metasLista = (el, itens) => limpar(el).append(itens.map(([ok, x]) => h('li', { class: ok ? 'passou' : '' }, h('span', { 'aria-hidden': 'true' }, ok ? '✓ ' : '○ '), oculto(ok ? L('Cumprido: ', 'Met: ') : L('Falta: ', 'To do: ')), rico(x, 'span'))));
const caixaMetas = (...k) => h('div', { class: 'ms-pedido' }, h('p', { class: 'q-tit' }, L('O que se pede', 'The goal')), ...k);
const botao = (rot, cls, fn, extra = {}) => h('button', { type: 'button', class: `btn ${cls}`, onclick: fn, ...extra }, rot);
const faltaMeta = ms => { const f = ms.filter(m => !m[0]); return { ok: !f.length, quase: f.length === 1, msg: f.length ? L(`${f.length === 1 ? 'Falta uma meta' : `Faltam ${f.length} metas`}. Veja a lista com\u00a0○.`, `${f.length === 1 ? 'One goal' : `${f.length} goals`} still to meet. See the list with\u00a0○.`) : null, porque: f[0]?.[2], detalhe: `metas ${f.length}` }; };
const numeroDe = s => { const b = s.replace(/\s|%/g, '').replace('−', '-'); return /^[-+]?(\d+([.,]\d*)?|[.,]\d+)$/.test(b) ? parseFloat(b.replace(',', '.')) : NaN; };

// ---------- vitrine ----------
const ganho = pos => 1 / Math.log2(pos + 2);
// contas da vitrine; `ex.cands` traz t título, b banda, g gênero, p pontos, e os sinais ja (a pessoa já tem), novo (quase ninguém conhece), fam (campeão de vendas)
export function contasVitrine(ex, lug) {
  const c = lug.map(i => ex.cands[i]), ideal = ex.cands.filter(x => !x.ja).map(x => x.p).sort((a, b) => b - a).slice(0, ex.lugares);
  const dcg = v => v.reduce((s, p, i) => s + p * ganho(i), 0);
  return { n: c.length, acerto: dcg(c.map(x => (x.ja ? 0 : x.p))) / dcg(ideal), generos: new Set(c.map(x => tx(x.g))).size, maxgen: Math.max(0, ...Object.values(c.reduce((o, x) => { const k = tx(x.g); o[k] = (o[k] || 0) + 1; return o; }, {}))), novos: c.filter(x => x.novo).length, fam: c.filter(x => x.fam).length, ja: c.filter(x => x.ja).length, bandas: c.length - new Set(c.map(x => x.b)).size };
}
const cumpreV = (m, r, lug) => (m.m === 'lugar' ? lug.indexOf(m.d) >= 0 && lug.indexOf(m.d) < m.x : m.op === '>=' ? r[m.m] >= m.x - 1e-9 : r[m.m] <= m.x + 1e-9);
export function vitrine(ex) {
  let lug = [...(ex.ini || [])], travado = false;
  const metas = h('ul', { class: 'bc-metas' }), lista = h('ol', { class: 'vt-lista' }), caixa = h('ul', { class: 'vt-caixa' }), placar = h('p', { class: 'vt-placar', role: 'status' });
  const sinais = c => [c.ja ? h('span', { class: 'vt-s' }, L('já tem', 'owned')) : null, c.novo ? h('span', { class: 'vt-s' }, L('pouco ouvido', 'little heard')) : null, c.fam ? h('span', { class: 'vt-s' }, L('campeão de vendas', 'best seller')) : null];
  const disco = c => h('span', { class: 'vt-d' },  h('b', {}, tx(c.t)), h('small', {}, [c.b, tx(c.g)].filter(Boolean).join(' · ')), sinais(c));
  // abaixo do acerto pedido: o que falta é outro disco, ou os mesmos em outra ordem?
  const porOrdem = m => cumpreV(m, contasVitrine(ex, [...lug].sort((a, b) => ex.cands[b].p - ex.cands[a].p)), lug);
  const motivo = m => (m.m !== 'acerto' ? m.porque : porOrdem(m) ? L('Os escolhidos servem. Falta a ordem: o primeiro lugar é visto por quase todo mundo, e o último, por bem menos gente.', 'The ones you chose are fine. It\'s the order: almost everyone sees the first slot, and far fewer see the last.') : m.porque);
  const ms = () => { const r = contasVitrine(ex, lug); return ex.metas.map(m => [(lug.length === ex.lugares || (lug.length > 0 && m.op === '<=')) && cumpreV(m, r, lug), m.t, motivo(m)]); };
  const foca = (sel, i) => { const b = el.querySelectorAll(sel); (b[Math.min(i, b.length - 1)] || el.querySelector('.vt-caixa button'))?.focus(); };
  function pintar() {
    const r = contasVitrine(ex, lug);
    limpar(lista).append(Array.from({ length: ex.lugares }, (_, k) => { const i = lug[k], c = ex.cands[i]; return h('li', { class: c ? 'cheio' : 'vago' }, h('span', { class: 'vt-n', 'aria-hidden': 'true' }, String(k + 1)), c ? capinha(tx(c.t), c.cap ?? c.g) : h('span', { class: 'capinha vaga', 'aria-hidden': 'true' }), c ? disco(c) : h('span', { class: 'vt-d' }, L('lugar vago', 'empty slot')),
      c ? h('span', { class: 'vt-a' }, h('button', { type: 'button', class: 'ord-btn', disabled: !k || travado, 'aria-label': L(`Subir ${tx(c.t)}`, `Move ${tx(c.t)} up`), onclick: () => troca(k, -1) }, '◀'), h('button', { type: 'button', class: 'ord-btn', disabled: k === lug.length - 1 || travado, 'aria-label': L(`Descer ${tx(c.t)}`, `Move ${tx(c.t)} down`), onclick: () => troca(k, 1) }, '▶'), h('button', { type: 'button', class: 'ord-btn vt-x', disabled: travado, 'aria-label': L(`Tirar ${tx(c.t)}`, `Take ${tx(c.t)} out`), onclick: () => { lug.splice(k, 1); pintar(); foca('.vt-x', k); } }, '✕')) : null); }));
    limpar(caixa).append(ex.cands.map((c, i) => (lug.includes(i) ? null : h('li', {}, h('button', { type: 'button', disabled: travado || lug.length >= ex.lugares, onclick: () => { lug.push(i); pintar(); anunciar(L(`${tx(c.t)} no lugar ${lug.length}`, `${tx(c.t)} in slot ${lug.length}`)); foca('.vt-caixa button:not(:disabled)', i); } }, capinha(tx(c.t), c.cap ?? c.g), disco(c), h('span', { class: 'vt-p' }, oculto(L('pontos do método: ', 'method score: ')), c.p.toFixed(2).replace('.', L(',', '.'))))))));
    const cumpridas = (lug.length === ex.lugares) + ms().filter(m => m[0]).length;
    placar.textContent = L(`Metas: ${cumpridas} de ${ex.metas.length + 1} · Acerto previsto: ${Math.round(r.acerto * 100)}% do melhor possível · ${nome(ex, 'generos', 'Gêneros', 'Genres')}: ${r.generos}`, `Goals: ${cumpridas} of ${ex.metas.length + 1} · Expected accuracy: ${Math.round(r.acerto * 100)}% of the best possible · ${nome(ex, 'generos', 'Gêneros', 'Genres')}: ${r.generos}`);
    metasLista(metas, [[lug.length === ex.lugares, L(`Encher os ${ex.lugares} lugares`, `Fill all ${ex.lugares} slots`)], ...ms()]);
  }
  const troca = (k, d) => { [lug[k], lug[k + d]] = [lug[k + d], lug[k]]; pintar(); const b = lista.children[k + d]?.querySelectorAll('button')[d < 0 ? 0 : 1]; (b && !b.disabled ? b : lista.children[k + d]?.querySelector('button:not(:disabled)'))?.focus(); anunciar(L(`lugar ${k + d + 1} de ${ex.lugares}`, `slot ${k + d + 1} of ${ex.lugares}`)); };
  const el = h('div', { class: 'vitrine' }, caixaMetas(metas), h('div', { class: 'vt-col' }, h('section', { class: 'vt-janela' }, h('p', { class: 'q-tit' }, nome(ex, 'janela', 'A vitrine', 'The window')), lista, placar), h('section', {}, h('p', { class: 'q-tit' }, nome(ex, 'caixa', 'A caixa: toque para pôr na vitrine', 'The crate: tap to put in the window')), h('p', { class: 'small' }, L('O número é a aposta do método: 1 é gosto quase certo.', 'The number is the method\'s guess: 1 means a near-certain hit.')), caixa)));
  pintar();
  return { el, focar: () => caixa.querySelector('button'), recomecar: botao(L('Esvaziar', 'Empty it'), 'vazado', () => { if (!travado) { lug = [...(ex.ini || [])]; pintar(); } }),
    conferir() { if (lug.length < ex.lugares) return { vazio: L(`Ainda há ${ex.lugares - lug.length} lugar(es) vago(s) na vitrine.`, `There are still ${ex.lugares - lug.length} empty slot(s) in the window.`) }; return faltaMeta(ms()); }, travar() { travado = true; pintar(); } };
}

// ---------- podar (Apriori) ----------
// ex.conj = [{k:'a', i:[nomes], n: compras}], do menor para o maior; ex.min = compras mínimas
export function podar(ex) {
  const est = ex.conj.map(() => null); let travado = false;
  const rotulo = c => c.i.map(tx).join(' + '), sub = c => ex.conj.filter(o => o.i.length === c.i.length - 1 && o.k.split('').every(x => c.k.includes(x)));
  const raro = c => c.n < ex.min, podavel = c => c.i.length > 1 && sub(c).some(raro), corpo = h('div', {}), conta = h('p', { class: 'vt-placar', role: 'status' });
  const minimo = ex.conj.filter(c => !podavel(c)).length;
  function pintar(foco) {
    limpar(corpo).append([1, 2, 3, 4].filter(t => ex.conj.some(c => c.i.length === t)).map(t => h('section', { class: 'pd-nivel' }, h('p', { class: 'q-tit' }, t === 1 ? L('Um item', 'One item') : L(`${['', '', 'Dois', 'Três', 'Quatro'][t]} juntos`, `${['', '', 'Two', 'Three', 'Four'][t]} together`)), h('ul', { class: 'pd-lista' }, ex.conj.map((c, i) => [c, i]).filter(([c]) => c.i.length === t).map(([c, i]) => h('li', { class: est[i] === 'conta' ? (raro(c) ? 'raro' : 'fica') : est[i] || '' }, h('b', {}, rotulo(c)),
      est[i] === 'conta' ? h('span', {}, `${c.n} ${nome(ex, 'compras', 'compras', 'purchases')}: `, raro(c) ? L('✕ raro', '✕ rare') : L('✓ frequente', '✓ frequent')) : est[i] === 'poda' ? h('span', {}, L('✂ podado, sem contar', '✂ pruned, not counted')) : h('span', {}, L('ainda não sabemos', 'not known yet')),
      h('span', { class: 'pd-b' }, [['conta', L('Contar', 'Count')], ...(t > 1 ? [['poda', L('Podar', 'Prune')]] : [])].map(([v, r]) => h('button', { type: 'button', class: 'simb', disabled: travado, 'data-i': `${i}${v}`, 'aria-pressed': String(est[i] === v), 'aria-label': `${r}: ${rotulo(c)}`, onclick: () => { est[i] = v; pintar(`${i}${v}`); } }, r)))))))));
    conta.textContent = L(`Passadas pela lista: ${est.filter(x => x === 'conta').length}. O mínimo possível aqui é ${minimo}.`, `Trips through the list: ${est.filter(x => x === 'conta').length}. The fewest possible here is ${minimo}.`);
    if (foco) corpo.querySelector(`[data-i="${foco}"]`)?.focus();
  }
  pintar();
  return { el: h('div', { class: 'podar' }, h('p', { class: 'instrucao' }, L(`Frequente é aparecer em ${ex.min} ${nome(ex, 'compras', 'compras', '')} ou mais.`, `Frequent means showing up in ${ex.min} ${nome(ex, 'compras', '', 'purchases')} or more.`)), corpo, conta), focar: () => corpo.querySelector('button'), recomecar: botao(L('Recomeçar', 'Start over'), 'vazado', () => { if (!travado) { est.fill(null); pintar(); } }),
    conferir() {
      if (est.some(x => !x)) return { vazio: L('Falta decidir algum conjunto: contar ou podar.', 'Some set is still undecided: count or prune.') };
      const mal = ex.conj.filter((c, i) => est[i] === 'poda' && !podavel(c)), gasto = ex.conj.filter((c, i) => est[i] === 'conta' && podavel(c));
      if (!mal.length && !gasto.length) return { ok: true, detalhe: 'poda' };
      return { ok: false, quase: mal.length + gasto.length === 1, detalhe: `mal ${mal.length} gasto ${gasto.length}`, msg: mal.length ? L(`“${rotulo(mal[0])}” foi podado sem prova: todas as partes dele são frequentes, então só contando para saber.`, `“${rotulo(mal[0])}” was pruned without proof: all of its parts are frequent, so only counting can tell.`) : L(`“${rotulo(gasto[0])}” não precisava ser contado: uma parte dele já é rara.`, `“${rotulo(gasto[0])}” didn't need counting: one of its parts is already rare.`) };
    }, travar() { travado = true; pintar(); } };
}

// ---------- tabelar ----------
// linhas = [{rot, v:[…]}]; número solto é para ler, {r: resposta, tol, c: casas, un} é para preencher
export function tabelar(ex) {
  const campos = [];
  const cel = (v, rl, rc) => { const rot = { 'data-rot': tx(rc) }; if (v === null || v === '') return h('td', { class: 'oca' }, ''); if (typeof v !== 'object' || v.pt) return h('td', { ...rot, class: typeof v === 'number' ? 'num' : null }, typeof v === 'number' ? br(v, 3) : tx(v));
    const i = h('input', { type: 'text', inputmode: 'decimal', autocomplete: 'off', 'aria-label': `${tx(rl)}, ${tx(rc)}`, oninput: () => i.classList.remove('certa', 'errada') }); campos.push([i, v]); return h('td', rot, h('span', { class: 'ct-c' }, i, v.un ? h('span', { class: 'num-un' }, tx(v.un)) : null)); };
  return {
    el: h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': tx(ex.legenda) || L('Tabela', 'Table') }, h('table', { class: 'tab-papel ct-tab' }, ex.legenda ? h('caption', {}, tx(ex.legenda)) : null, h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, oculto(L('Linha', 'Row'))), ex.colunas.map(c => h('th', { scope: 'col' }, tx(c))))), h('tbody', {}, ex.linhas.map(l => h('tr', {}, h('th', { scope: 'row' }, tx(l.rot)), l.v.map((v, j) => cel(v, l.rot, ex.colunas[j]))))))),
    focar: () => campos[0][0],
    conferir() {
      const vs = campos.map(([i]) => numeroDe(i.value)); if (vs.some(v => !isFinite(v))) return { vazio: L('Falta preencher um campo com número.', 'One field still needs a number.') };
      const er = campos.filter(([i, c], k) => { const ok = Math.abs(vs[k] - c.r) <= (c.tol ?? .01) + 1e-9; i.classList.add(ok ? 'certa' : 'errada'); i.setAttribute('aria-invalid', String(!ok)); return !ok; });
      return er.length ? { ok: false, quase: er.length === 1, porque: er[0][1].porque || ex.porque, msg: L(`${er.length} ${er.length === 1 ? 'campo com ✕' : 'campos com ✕'}.`, `${er.length} ${er.length === 1 ? 'field' : 'fields'} with ✕.`), detalhe: `campos ${er.length}` } : { ok: true };
    }, travar() { campos.forEach(([i]) => { i.disabled = true; }); } };
}

// ---------- vizinhos ----------
// pessoas = [{n: nome, v:[notas ou null]}]; a primeira é o alvo; alvo = coluna a prever; k = quantos vizinhos
export function parecenca(a, b, centra) {
  const m = v => { const x = v.filter(y => y != null); return x.reduce((s, y) => s + y, 0) / x.length; }, ma = centra ? m(a) : 0, mb = centra ? m(b) : 0; let d = 0, x = 0, y = 0;
  a.forEach((p, i) => { if (p == null || b[i] == null) return; d += (p - ma) * (b[i] - mb); x += (p - ma) ** 2; y += (b[i] - mb) ** 2; });
  return x && y ? d / Math.sqrt(x * y) : 0;
}
export const mediaDe = v => { const x = v.filter(y => y != null); return x.reduce((s, y) => s + y, 0) / x.length; };
export function preverNota(ps, viz, alvo, centra) { const s = viz.map(j => Math.max(0, parecenca(ps[0].v, ps[j].v, centra))), t = s.reduce((a, b) => a + b, 0); return (centra ? mediaDe(ps[0].v) : 0) + (t ? viz.reduce((a, j, q) => a + s[q] * (ps[j].v[alvo] - (centra ? mediaDe(ps[j].v) : 0)), 0) / t : 0); }
export function vizinhos(ex) {
  let centra = false, esc = new Set(), travado = false; const id = novo('vz'), P = ex.pessoas, tab = h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Notas de cada pessoa', 'Each person\'s ratings') }), saida = h('p', { class: 'vt-placar', role: 'status' }), metas = h('ul', { class: 'bc-metas' });
  const ck = h('input', { type: 'checkbox', id, onchange: () => { centra = ck.checked; pintar(); } });
  const certos = () => P.map((p, j) => [parecenca(P[0].v, p.v, true), j]).slice(1).filter(([, j]) => P[j].v[ex.alvo] != null).sort((a, b) => b[0] - a[0]).slice(0, ex.k).map(x => x[1]);
  const ms = () => { const c = certos(); return [[centra, L('Comparar gostos, e não o rigor de cada um', 'Compare tastes, not how strict each person is')], [centra && esc.size === ex.k && c.every(j => esc.has(j)), L(`Escolher os ${ex.k} vizinhos mais parecidos com ${tx(P[0].n)}`, `Pick the ${ex.k} neighbours most like ${tx(P[0].n)}`)]]; };
  function pintar(foco) {
    limpar(tab).append(h('table', { class: 'tab-papel vz-tab' }, h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, L('Pessoa', 'Person')), h('th', { scope: 'col', class: 'num' }, L('Parecença', 'Similarity')), ex.discos.map(d => h('th', { scope: 'col', class: 'num' }, tx(d))), h('th', { scope: 'col', class: 'num' }, L('Média', 'Mean')))),
      h('tbody', {}, P.map((p, j) => { const md = mediaDe(p.v), s = j ? parecenca(P[0].v, p.v, centra) : null, serve = p.v[ex.alvo] != null, cid = `${id}-${j}`, c = j ? h('input', { type: 'checkbox', id: cid, disabled: travado || !serve, 'aria-label': L(`Usar ${tx(p.n)} como vizinho`, `Use ${tx(p.n)} as a neighbour`), onchange: () => { if (c.checked) esc.add(j); else esc.delete(j); pintar(cid); } }) : null; if (c) c.checked = esc.has(j);
        return h('tr', { class: j ? null : 'sua' }, h('th', { scope: 'row' }, c ? h('label', { class: 'vz-p', for: cid }, c, tx(p.n)) : tx(p.n)), h('td', { class: 'num' }, s == null ? '' : br(s)), p.v.map((x, i) => h('td', { class: 'num' }, x == null ? (j === 0 && i === ex.alvo ? '?' : '—') : centra ? `${x - md >= 0 ? '+' : '−'}${br(Math.abs(x - md), 1)}` : String(x))), h('td', { class: 'num' }, br(md, 1))); }))));
    const v = [...esc]; saida.textContent = v.length ? L(`Nota prevista para “${tx(ex.discos[ex.alvo])}”: ${br(preverNota(P, v, ex.alvo, centra), 1)}`, `Predicted rating for “${tx(ex.discos[ex.alvo])}”: ${br(preverNota(P, v, ex.alvo, centra), 1)}`) : L('Escolha os vizinhos para ver a nota prevista.', 'Pick neighbours to see the predicted rating.');
    metasLista(metas, ms()); if (foco) document.getElementById(foco)?.focus();
  }
  pintar();
  return { el: h('div', { class: 'vizinhos' }, caixaMetas(metas), h('div', { class: 'ms-op vz-liga' }, ck, h('label', { for: id }, L('Descontar a média de cada pessoa (mostrar quanto cada nota fica acima ou abaixo do normal dela)', 'Subtract each person\'s mean (show how far each rating sits above or below their usual)'))), tab, saida), focar: () => ck,
    recomecar: botao(L('Recomeçar', 'Start over'), 'vazado', () => { if (!travado) { centra = ck.checked = false; esc = new Set(); pintar(); } }),
    conferir() { if (!esc.size) return { vazio: L('Escolha os vizinhos antes de verificar.', 'Pick the neighbours before checking.') }; const r = faltaMeta(ms()); return !centra ? { ...r, porque: ex.porque } : r; }, travar() { travado = true; ck.disabled = true; pintar(); } };
}

// ---------- fatores ----------
// discos = [{t, f:[a,b], n: nota dada ou null}]; media = ponto de partida; eixos = nomes dos lados de cada fator; erro = meta
export const notaFator = (ex, p, d) => Math.max(1, Math.min(5, ex.media + d.f.reduce((s, x, i) => s + x * p[i], 0)));
export const erroFator = (ex, p) => { const v = ex.discos.filter(d => d.n != null); return Math.sqrt(v.reduce((s, d) => s + (d.n - notaFator(ex, p, d)) ** 2, 0) / v.length); };
export function fatores(ex) {
  const k = ex.discos[0].f.length, p = Array(k).fill(0); let travado = false, mexeu = false;
  const tab = h('div', {}), erro = h('p', { class: 'vt-placar', role: 'status' }), metas = h('ul', { class: 'bc-metas' });
  const ms = () => [[erroFator(ex, p) <= ex.erro + 1e-9, L(`Erro típico (RMSE) de ${br(ex.erro)} ou menos nas notas conhecidas`, `Typical error (RMSE) of ${br(ex.erro)} or less on the known ratings`)]];
  const regs = p.map((_, i) => { const id = novo('ft'), v = h('output', { for: id }, '0'), s = h('input', { type: 'range', id, min: '-2', max: '2', step: '0.1', value: '0', oninput: () => { mexeu = true; p[i] = +s.value; v.textContent = br(p[i], 1); pintar(); } }); s.setAttribute('aria-valuetext', '0'); return { s, v, el: h('div', { class: 'ft-reg' }, h('label', { for: id }, L(`Número escondido ${i + 1}`, `Hidden number ${i + 1}`)), h('div', { class: 'ft-eixo' }, s, v)) }; });
  function pintar() {
    limpar(tab).append(h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Notas e previsões', 'Ratings and predictions') }, h('table', { class: 'tab-papel' }, h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, L('Disco', 'Record')), ex.discos[0].f.map((_, i) => h('th', { scope: 'col', class: 'num' }, L(`Nº ${i + 1} do disco`, `Record no. ${i + 1}`))), h('th', { scope: 'col', class: 'num' }, L('Nota dada', 'Given')), h('th', { scope: 'col', class: 'num' }, L('Previsão', 'Predicted')))),
      h('tbody', {}, ex.discos.map(d => h('tr', { class: d.n == null ? 'sua' : null }, h('th', { scope: 'row' }, tx(d.t)), d.f.map(x => h('td', { class: 'num' }, br(x, 1))), h('td', { class: 'num' }, d.n == null ? '?' : String(d.n)), h('td', { class: 'num' }, br(notaFator(ex, p, d), 1))))))));
    erro.textContent = L(`Erro típico agora: ${br(erroFator(ex, p))}`, `Typical error now: ${br(erroFator(ex, p))}`); metasLista(metas, ms()); regs.forEach((r, i) => r.s.setAttribute('aria-valuetext', `${br(p[i], 1)}; ${erro.textContent}`));
  }
  const por = vs => { vs.forEach((v, i) => { p[i] = v; regs[i].s.value = String(v); regs[i].v.textContent = br(v, 1); }); pintar(); };
  pintar();
  return { el: h('div', { class: 'fatores' }, caixaMetas(metas), h('div', { class: 'ft-regs' }, regs.map(r => r.el)), erro, tab), focar: () => regs[0].s, recomecar: botao(L('Voltar ao zero', 'Back to zero'), 'vazado', () => { if (!travado) por(p.map(() => 0)); }),
    conferir() { if (!mexeu) return { vazio: L('Mexa nos números da pessoa antes de verificar.', 'Move the person\'s numbers before checking.') }; return { ...faltaMeta(ms()), quase: erroFator(ex, p) <= ex.erro * 1.6 }; }, travar() { travado = true; regs.forEach(r => { r.s.disabled = true; }); } };
}

// ---------- perguntar ----------
// perguntas = [{q, r: resposta da pessoa, s:[discos que continuam possíveis], sensivel?}]; total = discos da loja; max = perguntas permitidas; meta = sobrar no máximo isso
export const sobram = (ex, fez) => fez.reduce((s, i) => s.filter(d => ex.perguntas[i].s.includes(d)), Array.from({ length: ex.total }, (_, i) => i));
export function perguntar(ex) {
  let fez = [], travado = false; const corpo = h('ul', { class: 'pg-lista' }), saida = h('p', { class: 'vt-placar', role: 'status' }), metas = h('ul', { class: 'bc-metas' });
  const ms = () => [[fez.length > 0 && sobram(ex, fez).length <= ex.meta, nome(ex, 'sobrar', 'Sobrar no máximo {n} discos bons para sugerir', 'End with at most {n} records worth suggesting', { n: ex.meta })], [fez.length > 0 && fez.length <= ex.max, L(`Gastar no máximo ${ex.max} perguntas`, `Use at most ${ex.max} questions`)], [fez.length > 0 && !fez.some(i => ex.perguntas[i].sensivel), nome(ex, 'invade', 'Não perguntar o que a loja não precisa saber', 'Not ask what the store has no need to know'), ex.porqueSensivel]];
  function pintar(foco) {
    limpar(corpo).append(ex.perguntas.map((q, i) => h('li', { class: fez.includes(i) ? 'fez' : '' }, h('button', { type: 'button', 'aria-pressed': String(fez.includes(i)), disabled: travado, 'data-i': i, onclick: () => { fez = fez.includes(i) ? fez.filter(x => x !== i) : [...fez, i]; pintar(i); } }, h('b', {}, tx(q.q)), fez.includes(i) ? h('span', {}, `“${tx(q.r)}”`) : h('small', {}, L('tocar para perguntar', 'tap to ask'))))));
    const n = sobram(ex, fez).length; saida.textContent = nome(ex, 'conta', 'Perguntas feitas: {f}. Discos que ainda fazem sentido: {n} de {t}.', 'Questions asked: {f}. Records that still make sense: {n} of {t}.', { f: fez.length, n, t: ex.total }); metasLista(metas, ms()); if (foco != null) corpo.querySelector(`[data-i="${foco}"]`)?.focus();
  }
  pintar();
  return { el: h('div', { class: 'perguntar' }, caixaMetas(metas), corpo, saida), focar: () => corpo.querySelector('button'), recomecar: botao(L('Recomeçar', 'Start over'), 'vazado', () => { if (!travado) { fez = []; pintar(); } }),
    conferir() { if (!fez.length) return { vazio: L('Faça pelo menos uma pergunta.', 'Ask at least one question.') }; return faltaMeta(ms()); }, travar() { travado = true; pintar(); } };
}

// ---------- semanas ----------
// discos = [{t, a: gosto verdadeiro 0 a 1, c: cliques de partida}]; lugares = tamanho da vitrine. Contas em valor esperado, sem sorteio.
export function simular(ex, regra, semanas = ex.semanas) {
  const n = ex.discos.length, c = ex.discos.map(d => d.c), v = Array(n).fill(0), passos = []; let vendas = 0;
  for (let s = 0; s < semanas; s++) {
    // a ordem da casa: cliques somados, ou cliques por vez que o disco foi visto
    const pts = i => (regra.sinal === 'taxa' ? (c[i] + 1) / (v[i] + ex.discos[i].c / .5 + 4) : c[i]);
    const ord = [...Array(n).keys()].sort((a, b) => pts(b) - pts(a) || a - b), fixos = ord.slice(0, ex.lugares - regra.vagas), resto = ord.slice(ex.lugares - regra.vagas).sort((a, b) => v[a] - v[b] || a - b), vit = [...fixos, ...resto.slice(0, regra.vagas)];
    vit.forEach((i, k) => { const olho = ex.visitas * ganho(k); v[i] += olho; c[i] += olho * ex.discos[i].a; vendas += olho * ex.discos[i].a; }); passos.push({ vit, nunca: v.filter(x => x === 0).length, vendas: Math.round(vendas), vistas: [...v], maior: Math.max(...v) / v.reduce((a, b) => a + b, 0) });
  }
  return passos;
}
export function semanas(ex) {
  const regra = { vagas: null, sinal: null }; let passo = 0, travado = false, res = null; const metas = h('ul', { class: 'bc-metas' }), quadro = h('div', { class: 'sm-quadro' }), id = novo('sm');
  const grupo = (k, rot, ops) => h('fieldset', { class: 'ms-campo' }, h('legend', {}, rot), h('div', { class: 'ms-ops' }, ops.map(([v, r], i) => h('div', { class: 'ms-op' }, h('input', { type: 'radio', name: `${id}${k}`, id: `${id}${k}${i}`, onchange: () => { regra[k] = v; res = null; passo = 0; pintar(); } }), h('label', { for: `${id}${k}${i}` }, r)))));
  const campos = [ex.sinais ? grupo('sinal', nome(ex, 'ordena', 'A loja ordena por', 'The store sorts by'), [['soma', nome(ex, 'soma', 'total de cliques', 'total clicks')], ['taxa', nome(ex, 'taxa', 'cliques por vez que foi visto', 'clicks per time seen')]]) : null, grupo('vagas', nome(ex, 'vagas', 'Dos {n} lugares, quantos ficam para disco pouco visto?', 'Of the {n} slots, how many go to little-seen records?', { n: ex.lugares }), [0, 1, 2, 3].filter(v => v < ex.lugares).map(v => [v, String(v)]))].filter(Boolean); if (!ex.sinais) regra.sinal = 'soma';
  const fim = () => res && passo >= ex.semanas, val = (m, u) => (m.op === '>=' ? u[m.m] >= m.x : u[m.m] <= m.x), ms = () => ex.metas.map(m => [!!fim() && val(m, res[passo - 1]), m.t, m.porque]);
  const bt = botao('', 'tinta', () => { if (regra.vagas == null || regra.sinal == null) { aviso.textContent = L('Escolha as regras primeiro.', 'Choose the rules first.'); return; } aviso.textContent = ''; if (fim() || !res) { res = simular(ex, regra); passo = 0; } passo++; pintar(); const u = res[passo - 1]; anunciar(placar(u)); }), aviso = h('p', { class: 'cd-estado', role: 'status' });
  const placar = u => nome(ex, 'placar', 'Semana {s} de {n}. Escutas somadas: {v}. Discos que ninguém viu: {x}.', 'Week {s} of {n}. Total listens: {v}. Records nobody saw: {x}.', { s: passo, n: ex.semanas, v: u.vendas, x: u.nunca });
  function pintar() {
    metasLista(metas, ms()); bt.textContent = !res ? L('Abrir a semana 1', 'Open week 1') : fim() ? L('Recomeçar da semana 1', 'Start again from week 1') : L(`Avançar para a semana ${passo + 1}`, `Go to week ${passo + 1}`); bt.disabled = travado;
    const u = res && passo ? res[passo - 1] : null, mx = u ? Math.max(...u.vistas) : 1;
    limpar(quadro).append(u ? [h('p', { class: 'vt-placar' }, placar(u)), h('p', { class: 'q-tit' }, nome(ex, 'barras', 'Quantas vezes cada disco foi visto', 'How many times each record was seen')), h('ol', { class: 'sm-barras' }, ex.discos.map((d, i) => { const b = h('i'); b.style.width = `${u.vistas[i] / mx * 100}%`; return h('li', { class: d.meu ? 'sua' : null }, h('span', { class: 'bar-w' }, tx(d.t), u.vit.includes(i) ? h('small', {}, ` · ${nome(ex, 'lugar', 'lugar', 'slot')} ${u.vit.indexOf(i) + 1}`) : null), h('span', { class: 'bar-t', 'aria-hidden': 'true' }, b), h('span', { class: 'bar-v' }, String(Math.round(u.vistas[i])))); }))] : h('p', {}, nome(ex, 'vazio', 'A loja ainda não abriu. Escolha as regras e avance semana a semana.', 'The store is not open yet. Choose the rules and go week by week.')));
  }
  pintar();
  return { el: h('div', { class: 'mesa' }, h('div', { class: 'ms-bilhete' }, caixaMetas(metas), campos, bt, aviso), h('div', { class: 'ms-lado' }, quadro)), focar: () => campos[0].querySelector('input'),
    conferir() { if (!fim()) return { vazio: L(`Avance até a semana ${ex.semanas} antes de verificar.`, `Go on to week ${ex.semanas} before checking.`) }; return faltaMeta(ms()); }, travar() { travado = true; campos.forEach(f => f.querySelectorAll('input').forEach(i => { i.disabled = true; })); pintar(); } };
}

// ---------- bandit ----------
// taxas verdadeiras ficam escondidas até o fim; o sorteio tem semente fixa, então a mesma jogada dá sempre o mesmo resultado
export const sorteio = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
function beta(r, a, b) { const g = k => { let s = 0; for (let i = 0; i < k; i++) s -= Math.log(1 - r()); return s; }; const x = g(a), y = g(b); return x / (x + y); } // soma de exponenciais: serve para a e b inteiros
export function thompson(ex, r = sorteio(ex.semente + 99)) { const ok = ex.taxas.map(() => 0), n = ex.taxas.map(() => 0); for (let t = 0; t < ex.visitas; t++) { const am = ex.taxas.map((_, i) => beta(r, 1 + ok[i], 1 + n[i] - ok[i])), a = am.indexOf(Math.max(...am)); n[a]++; if (r() < ex.taxas[a]) ok[a]++; } return { ok, n }; }
const NA_VITRINE = [[['Motor Frio', 'rock'], ['Maresia 2.0', 'eletrônica'], ['Improviso para Elevador', 'jazz']], [['Terreiro Molhado', 'samba'], ['Serra Azul', 'forró'], ['Batom na Taça', 'brega']], [['Viola e Verso', 'MPB'], ['Aparelhagem', 'brega'], ['Peixe Fora d\'Água', 'MPB']]]; // só enfeite: o que cada janela mostra não muda a conta
export function bandit(ex) {
  const nomes = 'ABC', k = ex.taxas.length; let rs, ok, n, final = null, travado = false, errou = false; const zera = () => { errou = false; rs = ex.taxas.map((_, i) => sorteio(ex.semente + i * 7)); ok = Array(k).fill(0); n = Array(k).fill(0); final = null; }; zera();
  const corpo = h('div', {}), id = novo('bd'), total = () => n.reduce((a, b) => a + b, 0), melhor = ex.taxas.indexOf(Math.max(...ex.taxas)), esperado = v => v.reduce((s, q, i) => s + q * (ex.taxas[melhor] - ex.taxas[i]), 0);
  function pintar(foco) {
    const resta = ex.visitas - total();
    limpar(corpo).append(h('p', { class: 'vt-placar', role: 'status' }, L(`Visitas que ainda faltam repartir: ${resta}`, `Visits still to hand out: ${resta}`)), h('div', { class: 'bd-tres' }, ex.taxas.map((_, i) => h('section', { class: 'bd-v' }, h('div', { class: 'bd-jan', 'aria-hidden': 'true' }, NA_VITRINE[i].map(([d, g]) => capinha(d, g))), h('p', { class: 'bd-n' }, L(`Vitrine ${nomes[i]}`, `Window ${nomes[i]}`)), h('dl', {}, h('div', {}, h('dt', {}, L('Visitas', 'Visits')), h('dd', {}, String(n[i]))), h('div', {}, h('dt', {}, L('Vendas', 'Sales')), h('dd', {}, String(ok[i]))), h('div', {}, h('dt', {}, L('Taxa vista', 'Rate seen')), h('dd', {}, n[i] ? `${br(ok[i] / n[i] * 100, 1)}%` : '—'))),
      h('button', { type: 'button', class: 'btn vazado mini', 'data-i': i, disabled: travado || resta < ex.bloco, onclick: () => { for (let q = 0; q < ex.bloco; q++) if (rs[i]() < ex.taxas[i]) ok[i]++; n[i] += ex.bloco; pintar(i); anunciar(L(`Vitrine ${nomes[i]}: ${ok[i]} vendas em ${n[i]} visitas`, `Window ${nomes[i]}: ${ok[i]} sales in ${n[i]} visits`)); } }, L(`Mandar ${ex.bloco} visitas`, `Send ${ex.bloco} visits`))))),
      resta === 0 ? h('fieldset', { class: 'ms-campo' }, h('legend', {}, L('Qual vitrine fica na loja?', 'Which window stays in the store?')), h('div', { class: 'ms-ops' }, ex.taxas.map((_, i) => { const r = h('input', { type: 'radio', name: id, id: `${id}-${i}`, disabled: travado || errou, onchange: () => { final = i; } }); r.checked = final === i; return h('div', { class: 'ms-op' }, r, h('label', { for: `${id}-${i}` }, L(`Vitrine ${nomes[i]}`, `Window ${nomes[i]}`))); }))) : null);
    if (foco != null) (corpo.querySelector(`[data-i="${foco}"]:not(:disabled)`) || corpo.querySelector('input'))?.focus();
  }
  pintar();
  const T = (() => { const r = sorteio(ex.semente + 5); let s = 0; for (let i = 0; i < 30; i++) s += esperado(thompson(ex, r).n); return s / 30; })();
  return { el: h('div', { class: 'bandit' }, corpo), focar: () => corpo.querySelector('button'), recomecar: botao(L('Recomeçar', 'Start over'), 'vazado', () => { if (!travado) { zera(); pintar(); } }),
    conferir() {
      if (errou) return { vazio: L('Trocar a resposta agora seria chute. Recomece e reparta as visitas de outro jeito.', 'Switching the answer now would be a guess. Start over and hand out the visits another way.') };
      if (total() < ex.visitas) return { vazio: L('Reparta todas as visitas antes de decidir.', 'Hand out every visit before deciding.') }; if (final == null) return { vazio: L('Escolha a vitrine que fica.', 'Choose the window that stays.') };
      const conta = L(`Taxas verdadeiras: ${ex.taxas.map((t, i) => `${nomes[i]} ${br(t * 100, 1)}%`).join(', ')}. Testando assim, você deixou de vender ${br(esperado(n), 1)} discos, em média. O Thompson Sampling, com as mesmas ${ex.visitas} visitas, deixaria de vender ${br(T, 1)}.`, `True rates: ${ex.taxas.map((t, i) => `${nomes[i]} ${br(t * 100, 1)}%`).join(', ')}. Testing this way cost you ${br(esperado(n), 1)} sales on average. Thompson Sampling, with the same ${ex.visitas} visits, would cost ${br(T, 1)}.`);
      if (final !== melhor || n.some(x => x < ex.bloco)) { errou = true; pintar(); }
      if (n.some(x => x < ex.bloco)) return { ok: false, msg: L('Uma das vitrines não recebeu nenhuma visita: não há como saber nada sobre ela.', 'One window got no visits at all: nothing can be known about it.'), detalhe: 'sem visita' };
      return final === melhor ? { ok: true, msg: conta, detalhe: 'melhor' } : { ok: false, quase: true, msg: L('Não é essa. Com poucas visitas em cada uma, o acaso engana. Recomece e dê mais visitas às duas que parecem melhores.', 'Not that one. With few visits each, chance misleads. Start over and give more visits to the two that look best.'), detalhe: 'errou' };
    }, travar() { travado = true; pintar(); } };
}
