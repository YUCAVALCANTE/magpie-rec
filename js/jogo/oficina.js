// Magpie.rec: a oficina livre. Três mesas, sem nota: procurar regras nas próprias compras, rodar as bancadas com a configuração
// que quiser (o caderno sai em CSV) e desenhar uma capa de disco (sai em PNG).
// As compras da pessoa são lidas e calculadas aqui no aparelho. Nada delas é guardado nem enviado.
import { t, L } from './i18n.js';
import { h, limpar, rodape, anunciar } from './ui.js';
import { bancada } from './bancada.js';
import { barras, pct } from './medidas.js';
import { lerCestas, regrasDe } from './cesta.js';
import * as E from './estado.js';

const op = (v, pt, en) => ({ v, t: { pt, en: en ?? pt } }), c = (id, pt, en, ops, ini, curto) => ({ id, rot: { pt, en }, ops, ini, curto });
const NS = [op('nao', 'Não', 'No'), op('sim', 'Sim', 'Yes')], MET = { pop: op('pop', 'Mais populares', 'Most popular'), conteudo: op('conteudo', 'Conteúdo', 'Content'), usuario: op('usuario', 'Vizinhos: pessoas', 'Neighbours: people'), item: op('item', 'Vizinhos: discos', 'Neighbours: records'), als: op('als', 'ALS'), bpr: op('bpr', 'BPR'), hibrido: op('hibrido', 'Híbrido', 'Hybrid') }, met = (...k) => k.map(x => MET[x]), METODO = { pt: 'Método', en: 'Method' };
export const BANCADAS = [
  { id: 'ordem', nome: ['Métodos', 'Methods'], colunas: ['ndcg', 'gosta', 'cob', 'nunca'], campos: [c('met', 'O método', 'The method', met('pop', 'conteudo', 'usuario', 'item', 'als', 'bpr'), 'pop', METODO), c('corte', 'A prova', 'The test', [op('sorteio', 'Sorteio', 'Random'), op('tempo', 'Tempo', 'Time')], 'tempo')] },
  { id: 'regras', nome: ['Apriori', 'Apriori'], colunas: ['regras', 'contados', 'liftmin'], campos: [c('sup', 'Suporte mínimo', 'Minimum support', [op('0.005', '0,5%', '0.5%'), op('0.02', '2%'), op('0.05', '5%')], '0.02', { pt: 'Suporte', en: 'Support' }), c('conf', 'Confiança mínima', 'Minimum confidence', [op('0.1', '10%'), op('0.3', '30%'), op('0.6', '60%')], '0.3', { pt: 'Confiança', en: 'Confidence' }), c('lift', 'Lift mínimo', 'Minimum lift', [op('0', 'Nenhum', 'None'), op('1.2', '1,2', '1.2')], '1.2', { pt: 'Lift', en: 'Lift' })] },
  { id: 'vizinhos', nome: ['Vizinhos (KNN)', 'Neighbours (KNN)'], colunas: ['rmse', 'cobre'], campos: [c('lado', 'Comparar', 'Compare', [op('pessoa', 'Pessoas', 'People'), op('disco', 'Discos', 'Records')], 'pessoa', { pt: 'Lado', en: 'Side' }), c('k', 'Quantos vizinhos', 'How many neighbours', ['2', '5', '20'].map(x => op(x, x)), '5', { pt: 'k', en: 'k' }), c('centrar', 'Descontar a média da pessoa', 'Subtract the person\'s mean', NS, 'sim', { pt: 'Média', en: 'Mean' }), c('freio', 'Freio: um voto emprestado da média da pessoa', 'Brake: one vote borrowed from the person\'s mean', NS, 'sim', { pt: 'Freio', en: 'Brake' })] },
  { id: 'fatores', nome: ['SVD e ALS', 'SVD and ALS'], colunas: ['rtr', 'rte', 'numeros'], campos: [c('met', 'O método', 'The method', [op('svd', 'SVD'), op('als', 'ALS')], 'svd', METODO), c('k', 'Números por pessoa e por disco', 'Numbers per person and per record', ['2', '8', '32'].map(x => op(x, x)), '8', { pt: 'Números', en: 'Numbers' }), c('reg', 'Freio (regularização)', 'Brake (regularization)', [op('nada', 'Nenhum', 'None'), op('pouca', 'Leve', 'Light'), op('muita', 'Forte', 'Strong')], 'pouca', { pt: 'Freio', en: 'Brake' })] },
  { id: 'frio', nome: ['Início frio', 'Cold start'], colunas: ['ndcg', 'p10', 'gosta'], campos: [c('met', 'O método', 'The method', met('pop', 'conteudo', 'als', 'hibrido'), 'pop', METODO), c('n', 'Quantas escutas a pessoa já tem', 'How many listens the person has', ['0', '1', '3', '5'].map(x => op(x, x)), '0', { pt: 'Escutas', en: 'Listens' })] },
  { id: 'variar', nome: ['Variedade', 'Variety'], colunas: ['ndcg', 'gosta', 'nunca', 'gini'], campos: [c('lam', 'Peso da variedade (MMR)', 'Weight of variety (MMR)', [op('0', '0'), op('0.3', '0,3', '0.3'), op('0.5', '0,5', '0.5'), op('0.8', '0,8', '0.8')], '0', { pt: 'Variedade', en: 'Variety' }), c('vagas', 'Lugares para disco pouco ouvido', 'Slots for little-heard records', ['0', '2', '4'].map(x => op(x, x)), '0', { pt: 'Lugares', en: 'Slots' })] },
  { id: 'bandits', nome: ['Bandits', 'Bandits'], colunas: ['perdidas', 'naC', 'acertou'], campos: [c('est', 'A estratégia', 'The strategy', [op('igual', 'Dividir por igual', 'Split evenly'), op('guloso', 'Guloso', 'Greedy'), op('egreedy', 'Epsilon-greedy', 'Epsilon-greedy'), op('thompson', 'Thompson Sampling')], 'igual', { pt: 'Estratégia', en: 'Strategy' }), c('visitas', 'Visitas', 'Visits', [op('300', '300'), op('3000', '3.000', '3,000')], '300')] },
];
const botao = (rot, cls, fn) => h('button', { type: 'button', class: `btn ${cls}`, onclick: fn }, rot);
function baixar(nome, blob) { const a = h('a', { href: URL.createObjectURL(blob), download: nome }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); E.ajustar('oficina', 1); }
const aba = (rot, lista, aoMudar, ini) => {
  let atual = ini || lista[0].id; const g = h('div', { class: 'of-abas', role: 'group', 'aria-label': rot }, lista.map(m => h('button', { type: 'button', class: 'of-aba', 'aria-pressed': String(m.id === atual), onclick: () => { atual = m.id; g.querySelectorAll('button').forEach((b, i) => b.setAttribute('aria-pressed', String(lista[i].id === atual))); aoMudar(atual); } }, L(...m.nome)))); return g;
};

// planilha salva no Excel em português costuma vir em ANSI (windows-1252), e não em UTF-8
async function lerTexto(f) { const b = await f.arrayBuffer(); try { return new TextDecoder('utf-8', { fatal: true }).decode(b); } catch { return new TextDecoder('windows-1252').decode(b); } }

// ---------- mesa 1: as suas compras ----------
// o que a pessoa pôs nas mesas fica enquanto a página estiver aberta: trocar o idioma ou ir ao mapa não apaga
const MESA = { compras: null, filtros: {}, procurou: false, bancada: null, cadernos: {}, capa: {} };
const EXEMPLO = () => L('pão, café, manteiga\ncafé, filtro, açúcar\npão, leite\npão, café, filtro\nleite, cereal\npão, manteiga\ncafé, filtro\npão, leite, cereal\npão, café, filtro, açúcar\nleite, cereal, banana\npão, banana\ncafé, açúcar, filtro', 'bread, coffee, butter\ncoffee, filters, sugar\nbread, milk\nbread, coffee, filters\nmilk, cereal\nbread, butter\ncoffee, filters\nbread, milk, cereal\nbread, coffee, filters, sugar\nmilk, cereal, banana\nbread, banana\ncoffee, sugar, filters');
function mesaCompras() {
  const area = h('textarea', { id: 'of-tx', rows: '8', spellcheck: 'false' }), arq = h('input', { type: 'file', id: 'of-arq', accept: '.txt,.csv,.tsv,text/plain,text/csv', class: 'visualmente-oculto' }), saida = h('div', { class: 'of-res', role: 'status' });
  const sel = (id, rot, ops, ini) => { const e = h('select', { id, onchange: () => { MESA.filtros[id] = e.value; if (saida.firstChild) procurar(); } }, ops.map(([v, r]) => h('option', { value: v }, r))); e.value = MESA.filtros[id] || ini; return [e, h('div', { class: 'of-sel' }, h('label', { for: id }, rot), e)]; };
  const [sup, supEl] = sel('of-su', L('Suporte mínimo', 'Minimum support'), [['.005', L('0,5%', '0.5%')], ['.02', '2%'], ['.05', '5%'], ['.15', '15%']], '.15'), [conf, confEl] = sel('of-co', L('Confiança mínima', 'Minimum confidence'), [['.1', '10%'], ['.3', '30%'], ['.6', '60%']], '.3'), [lif, lifEl] = sel('of-li', L('Lift mínimo', 'Minimum lift'), [['0', L('nenhum', 'none')], ['1.2', L('1,2', '1.2')], ['2', '2']], '1.2');
  const aviso = x => { limpar(saida).append(h('p', { class: 'retorno aviso' }, x)); };
  arq.addEventListener('change', async () => { const f = arq.files[0]; if (!f) return; if (f.size > 5e6) { aviso(L('Este arquivo passa de 5 MB. Use uma amostra.', 'This file is over 5 MB. Use a sample.')); return; } area.value = MESA.compras = await lerTexto(f); arq.value = ''; procurar(); });
  const br = x => x.toFixed(2).replace('.', L(',', '.'));
  area.addEventListener('input', () => { MESA.compras = area.value; });
  function procurar() {
    MESA.procurou = true;
    const { cestas, tabela } = lerCestas(area.value); if (cestas.length < 3) { aviso(L('Escreva pelo menos três compras, uma em cada linha.', 'Write at least three purchases, one per line.')); return; }
    if (!cestas.some(c => c.length > 1)) { aviso(L('Cada linha tem um item só. Separe os itens de uma compra com vírgula.', 'Every line has a single item. Separate the items of a purchase with commas.')); return; }
    const A = regrasDe(cestas, { suporte: +sup.value, confianca: +conf.value, lift: +lif.value }), R = A.regras.slice(0, 30);
    const csv = botao(L('Baixar as regras (CSV)', 'Download the rules (CSV)'), 'vazado mini', () => { const q = x => `"${String(x).replace(/^([=+\-@])/, "'$1").replaceAll('"', '""')}"`; baixar('magpie-rec-regras.csv', new Blob(['\ufeff', [[L('quem leva', 'who buys'), L('leva também', 'also buys'), L('compras', 'purchases'), L('suporte', 'support'), L('confiança', 'confidence'), 'lift'].map(q).join(','), ...A.regras.map(r => [q(r.se), q(r.entao), r.n, r.suporte.toFixed(4), r.confianca.toFixed(4), r.lift.toFixed(4)].join(','))].join('\r\n')], { type: 'text/csv;charset=utf-8' })); anunciar(L('Regras baixadas.', 'Rules downloaded.')); }); csv.disabled = !R.length;
    limpar(saida).append(h('p', { class: 'vt-placar' }, L(`${A.N} compras, ${A.itens} itens, ${A.regras.length} ${A.regras.length === 1 ? 'regra' : 'regras'}`, `${A.N} purchases, ${A.itens} items, ${A.regras.length} ${A.regras.length === 1 ? 'rule' : 'rules'}`)),
      tabela ? h('p', {}, L('Li como tabela: a primeira coluna é o número da compra, a segunda é o item.', 'Read as a table: the first column is the purchase number, the second is the item.')) : null,
      h('div', { class: 'of-duas' }, h('div', {}, h('h3', {}, L('O que mais sai', 'What sells most')), barras(A.top.slice(0, 10), { fmt: String })),
        h('div', {}, h('h3', {}, L('O que sai junto', 'What sells together')), R.length ? h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Regras', 'Rules') }, h('table', { class: 'tab-papel ct-tab so-leitura' }, h('thead', {}, h('tr', {}, [L('Quem leva', 'Who buys'), L('leva também', 'also buys'), L('Juntos', 'Together'), L('Confiança', 'Confidence'), 'Lift'].map((x, i) => h('th', { scope: 'col', class: i > 1 ? 'num' : null }, x)))), h('tbody', {}, R.map(r => h('tr', {}, h('th', { scope: 'row' }, r.se), h('td', { 'data-rot': L('leva também', 'also buys') }, r.entao), h('td', { class: 'num', 'data-rot': L('Juntos', 'Together') }, String(r.n)), h('td', { class: 'num', 'data-rot': L('Confiança', 'Confidence') }, pct(r.confianca)), h('td', { class: 'num', 'data-rot': 'Lift' }, br(r.lift))))))) : h('p', {}, L('Nenhum par passou por esses filtros. Baixe o suporte ou o lift.', 'No pair got through these filters. Lower the support or the lift.')))),
      h('p', { class: 'small' }, L(`Só conto pares em que cada item, sozinho, aparece em ${A.min} compras ou mais. Com poucas compras, lift alto pode ser sorte: olhe a coluna “Juntos”.`, `I only count pairs in which each item, alone, appears in ${A.min} purchases or more. With few purchases, a high lift may be luck: look at the “Together” column.`)), h('p', { class: 'acoes' }, csv));
  }
  area.value = MESA.compras ?? EXEMPLO(); if (MESA.procurou) procurar();
  return h('section', { class: 'of-mesa', 'aria-labelledby': 'of-1' }, h('h2', { id: 'of-1' }, L('As suas compras', 'Your purchases')),
    h('p', {}, L('Uma compra por linha, com os itens separados por vírgula. Serve também uma tabela com o número da compra e o item. A conta é feita neste aparelho, e nada é guardado nem enviado. Mesmo assim, deixe nomes de clientes de fora.', 'One purchase per line, with the items separated by commas. A table with the purchase number and the item works too. The sums run on this device, and nothing is stored or sent. Leave customers\' names out anyway.')),
    h('div', { class: 'of-area' }, h('label', { for: 'of-tx' }, L('Compras', 'Purchases')), area), h('div', { class: 'ms-ops of-ops' }, supEl, confEl, lifEl),
    h('p', { class: 'acoes' }, botao(L('Procurar regras', 'Find rules'), 'tinta', procurar), h('span', { class: 'of-arq' }, arq, h('label', { for: 'of-arq', class: 'btn vazado' }, L('Escolher arquivo', 'Choose a file'))), botao(L('Voltar ao exemplo', 'Back to the example'), 'vazado', () => { MESA.compras = null; area.value = EXEMPLO(); procurar(); })), saida);
}

// ---------- mesa 2: as bancadas soltas ----------
function mesaBancadas() {
  const lugar = h('div', {});
  function montar(id) {
    const m = BANCADAS.find(x => x.id === id), bx = botao(L('Baixar o caderno (CSV)', 'Download the notebook (CSV)'), 'vazado mini', () => { baixar(`magpie-rec-${m.id}.csv`, new Blob(['\ufeff', b.csv()], { type: 'text/csv;charset=utf-8' })); anunciar(L('Caderno baixado.', 'Notebook downloaded.')); }); bx.disabled = true;
    const b = bancada({ livre: true, rodadas: MESA.cadernos[id] ||= [], lab: m.id, campos: m.campos, colunas: m.colunas, aoRodar: () => { bx.disabled = !m.colunas.length; } }); b.recomecar.addEventListener('click', () => { bx.disabled = true; });
    MESA.bancada = id; bx.disabled = !m.colunas.length || !MESA.cadernos[id].length;
    limpar(lugar).append(b.el, h('p', { class: 'acoes' }, m.colunas.length ? bx : null, b.recomecar));
  }
  montar(MESA.bancada || BANCADAS[0].id);
  return h('section', { class: 'of-mesa', 'aria-labelledby': 'of-2' }, h('h2', { id: 'of-2' }, L('As bancadas, sem pedido', 'The benches, with no goal')), h('p', {}, L('As mesmas bancadas das missões, sobre a clientela da loja. Mude uma coisa por vez, e o caderno guarda cada rodada.', 'The same benches as in the missions, on the store\'s customers. Change one thing at a time, and the notebook keeps every run.')), aba(L('Bancada', 'Bench'), BANCADAS, montar, MESA.bancada), lugar);
}

// ---------- mesa 3: a capa ----------
const TINTAS = [['#0f6069', '#f2b62c', '#c8321f', '#f4e6c8'], ['#b3261e', '#f2b62c', '#17151a', '#f4e6c8'], ['#2a3f8f', '#e77f7a', '#f2b62c', '#f4e6c8'], ['#17151a', '#14808a', '#c8321f', '#f4e6c8'], ['#a8430c', '#f2b62c', '#17151a', '#f4e6c8'], ['#14808a', '#f4e6c8', '#17151a', '#c8321f']];
// quatro composições de cartaz moderno: faixas em degrau, leque de agulhas, janelas empilhadas e ondas de disco
const DESENHOS = {
  degraus(g, W, T, r) { const n = 7, y0 = W * .34; for (let i = 0; i < n; i++) { g.fillStyle = T[1 + i % 2]; const a = W * (.1 + i * .115), alt = W * (.1 + (i + r() * .9) * .075); g.fillRect(a, W * .93 - alt, W * .1, alt); } g.fillStyle = T[3]; g.fillRect(W * .1, W * .93, W * .8, W * .012); return y0; },
  leque(g, W, T, r) { g.save(); g.translate(W * .08, W * .96); for (let i = 0; i < 13; i++) { const a = -Math.PI / 2 * (i + .5) / 13, c = W * (.5 + r() * .42); g.save(); g.rotate(a); g.fillStyle = T[i % 3 + 1]; g.beginPath(); g.moveTo(W * .12, -W * .004); g.lineTo(c, -W * .022); g.lineTo(c, W * .022); g.lineTo(W * .12, W * .004); g.fill(); g.restore(); } g.restore(); },
  janelas(g, W, T, r) { for (let y = 0; y < 4; y++) for (let x = 0; x < 5; x++) { const a = W * (.1 + x * .163), b = W * (.37 + y * .145), l = W * .145, m = W * .125, k = Math.floor(r() * 3); g.fillStyle = T[1 + (x + y + k) % 3]; g.fillRect(a, b, l, m); g.fillStyle = T[0]; if (k === 1) g.fillRect(a, b + m * .4, l, m * .2); if (k === 2) { g.beginPath(); g.moveTo(a, b + m); g.lineTo(a + l, b); g.lineTo(a + l, b + m); g.fill(); } } },
  ondas(g, W, T, r) { const f = .8 + r() * .8; for (let i = 0; i < 9; i++) { g.strokeStyle = T[1 + i % 3]; g.lineWidth = W * .03; g.beginPath(); for (let x = -10; x <= W + 10; x += 8) { const y = W * (.42 + i * .062) + Math.sin(x / W * Math.PI * 2 * f + i * .45) * W * .045; if (x < 0) g.moveTo(x, y); else g.lineTo(x, y); } g.stroke(); } },
};
function mesaCapa() {
  const tela = h('canvas', { width: 1200, height: 1200, class: 'of-cartaz', role: 'img', 'aria-label': L('A sua capa', 'Your sleeve') }), tit = h('input', { type: 'text', id: 'of-ti', maxlength: '28', autocomplete: 'off', value: MESA.capa.tit ?? L('Lado B do sofá', 'Side B of the sofa') }), ban = h('input', { type: 'text', id: 'of-ba', maxlength: '32', autocomplete: 'off', value: MESA.capa.ban ?? L('Os Sem Plateia', 'The No Audience') }), magpie = h('input', { type: 'checkbox', id: 'of-pg' }); magpie.checked = MESA.capa.pega ?? true;
  let n = MESA.capa.n || 0, tinta = MESA.capa.tinta || 0, modo = MESA.capa.modo || 'degraus', pega = null; const acaso = s => { let x = s * 7919 + 13; return () => (x = (x * 16807) % 2147483647) / 2147483647; };
  async function desenhar() {
    await document.fonts.load("800 80px 'Unbounded'"); if (!pega) { pega = new Image(); pega.src = 'img/magpie.webp'; await pega.decode().catch(() => {}); }
    const g = tela.getContext('2d'), W = 1200, T = TINTAS[tinta], r = acaso(n + 3); g.globalAlpha = 1; g.fillStyle = T[0]; g.fillRect(0, 0, W, W); DESENHOS[modo](g, W, T, r);
    // o título ocupa a largura: uma ou duas linhas, do maior tamanho que couber
    const ps = (tit.value.trim() || '?').split(/\s+/), ls = ps.length > 2 ? [ps.slice(0, Math.ceil(ps.length / 2)).join(' '), ps.slice(Math.ceil(ps.length / 2)).join(' ')] : [ps.join(' ')]; let fs = 170; g.font = `800 ${fs}px 'Unbounded'`; const larg = Math.max(...ls.map(l => g.measureText(l).width)); fs = Math.min(ls.length > 1 ? 130 : 170, fs * (W - 150) / larg); g.font = `800 ${fs}px 'Unbounded'`; g.textBaseline = 'alphabetic'; g.fillStyle = T[3];
    ls.forEach((l, i) => g.fillText(l, 75, 90 + fs * (.8 + i * 1.02))); g.font = "700 40px 'Archivo'"; g.fillText(ban.value.trim(), 78, 90 + fs * (.8 + (ls.length - 1) * 1.02) + 66);
    if (magpie.checked && pega.naturalWidth) g.drawImage(pega, W - 660, W - 395, 620, 620 * 456 / 840);
    // uso: cantos gastos, marca do disco e pontinhos sem tinta
    const s = acaso(n + 77); g.strokeStyle = '#fff'; g.globalAlpha = .1; g.lineWidth = 9; g.beginPath(); g.arc(W / 2, W / 2, W * .47, 0, 7); g.stroke(); g.globalAlpha = .5; g.fillStyle = '#f4e6c8'; for (let i = 0; i < 900; i++) { const q = s() * 2.4, b = s() < .5; g.fillRect(b ? s() * W : (s() < .5 ? s() * 14 : W - s() * 14), b ? (s() < .5 ? s() * 14 : W - s() * 14) : s() * W, q * 2, q); } g.globalAlpha = 1;
    tela.setAttribute('aria-label', L(`Capa: ${tit.value}, de ${ban.value}`, `Sleeve: ${tit.value}, by ${ban.value}`));
  }
  [tit, ban].forEach(x => x.addEventListener('input', () => { MESA.capa[x === tit ? 'tit' : 'ban'] = x.value; desenhar(); })); magpie.addEventListener('change', () => { MESA.capa.pega = magpie.checked; desenhar(); }); desenhar();
  return h('section', { class: 'of-mesa', 'aria-labelledby': 'of-3' }, h('h2', { id: 'of-3' }, L('A sua capa', 'Your sleeve')), h('p', {}, L('Invente um disco, escolha o desenho e as tintas e baixe a capa.', 'Make up a record, choose the design and the inks and download the sleeve.')),
    h('div', { class: 'of-duas cartaz-mesa' }, h('div', {}, h('div', { class: 'of-area' }, h('label', { for: 'of-ti' }, L('Nome do disco', 'Record title')), tit), h('div', { class: 'of-area' }, h('label', { for: 'of-ba' }, L('Banda', 'Band')), ban),
      aba(L('Desenho', 'Design'), [{ id: 'degraus', nome: ['Degraus', 'Steps'] }, { id: 'leque', nome: ['Leque', 'Fan'] }, { id: 'janelas', nome: ['Janelas', 'Windows'] }, { id: 'ondas', nome: ['Ondas', 'Waves'] }], id => { modo = MESA.capa.modo = id; desenhar(); }, modo), h('div', { class: 'ms-op' }, magpie, h('label', { for: 'of-pg' }, L('Com a pega na capa', 'With the magpie on the sleeve'))),
      h('p', { class: 'acoes' }, botao(L('Trocar as tintas', 'Change the inks'), 'vazado', () => { tinta = MESA.capa.tinta = (tinta + 1) % TINTAS.length; n = MESA.capa.n = n + 1; desenhar(); }), botao(L('Baixar (PNG)', 'Download (PNG)'), 'tinta', () => tela.toBlob(x => { baixar('magpie-rec-capa.png', x); anunciar(L('Capa baixada.', 'Sleeve downloaded.')); }, 'image/png')))), tela));
}

export function telaOficina(raiz) {
  limpar(raiz).append(h('div', { class: 'pagina larga' }, h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')), h('article', { class: 'papel oficina' }, h('h1', { tabindex: '-1' }, t('oficina')),
    h('p', { class: 'lead' }, L('Três mesas sem missão e sem nota. Mexa, erre e leve o resultado com você.', 'Three tables with no mission and no score. Play, get it wrong and take the results with you.')), mesaCompras(), mesaBancadas(), mesaCapa()), rodape()));
  raiz.querySelector('h1').focus();
}
