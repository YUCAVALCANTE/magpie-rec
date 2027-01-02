// Cuidados que o teste de quem só acerta não pega: duplo clique, apagar com confirmação, sair com um laço infinito rodando,
// avisos do leitor de tela, missão fechada aberta por link, solução do Python para quem trava, marca máxima sem chute, e a oficina com aspas, ANSI e troca de idioma.
// Uso: node testes/cuidados.mjs http://localhost:8765/
import { createRequire } from 'module';
import { C, CHAVE, responder, botao, cdn } from './ajudante.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
let falhas = 0, oks = 0, n = 0;
const ok = (c, m) => { if (c) oks++; else { falhas++; console.log('  FALHOU:', m); } };
const b = await chromium.launch(), feita = passo => ({ etapas: {}, transf: null, concluida: true, concluidaEm: Date.now(), passo, previsoes: {}, erros: [] });
async function pagina(missoes, op = {}) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR', ...op }); await cdn(ctx);
  if (missoes) await ctx.addInitScript(([k, e]) => { if (!localStorage.getItem(k)) localStorage.setItem(k, JSON.stringify(e)); }, [CHAVE, { v: 1, xp: 9, missoes }]);
  const p = await ctx.newPage(); p.setDefaultTimeout(10000); p.erros = []; p.on('pageerror', e => p.erros.push(e.message)); p.va = h => p.goto(`${BASE}?n=${n++}${h}`); return p;
}
const todas = passo => Object.fromEntries(C.ordem.map(i => [i, feita(passo)]));
const casos = {
  async duploClique() {
    const p = await pagina(todas(1)); await p.va('#/missao/m01a'); await p.locator('.foco-corpo h1').waitFor(); await responder(p, C.missoes.m01a.etapas[0]);
    await botao(p, 'Verificar').dblclick(); await p.waitForTimeout(300); ok(await p.locator('.retorno.ok').isVisible(), 'duplo clique em Verificar deixa a explicação na tela');
    ok(/Isso|porque|sinal/i.test(await p.locator('#anuncio').textContent()), 'o leitor de tela ouve o retorno');
    await p.va('#/'); await p.getByRole('button', { name: /Ajustes/ }).first().click(); await p.locator('dialog[open] .perigo').dblclick(); await p.waitForTimeout(200);
    const tem = () => p.evaluate(k => Object.values(JSON.parse(localStorage.getItem(k)).missoes).filter(m => m.concluida).length, CHAVE);
    ok(await tem() === C.ordem.length, 'duplo clique em Apagar não apaga'); if (!await p.locator('dialog[open] .aj-apagar').count()) await p.locator('dialog[open] .perigo').click(); await p.locator('dialog[open] .aj-apagar .perigo').click(); ok(await tem() === 0, 'confirmado, apaga');
    ok(!p.erros.length, `sem erro ${p.erros}`);
    const c = await pagina(todas(0)); await c.va('#/missao/m01a'); await c.locator('.foco-corpo h1').waitFor(); await c.evaluate(() => { Storage.prototype.setItem = () => { throw new DOMException('cheio', 'QuotaExceededError'); }; }); await c.locator('.piso .btn').last().click(); ok(await c.locator('.sem-guardar').isVisible(), 'armazenamento cheio avisa no meio da missão');
  },
  async lacoInfinito() {
    const k = C.missoes.m01b.etapas.findIndex(e => e.tipo === 'codigo'), p = await pagina(todas(k + 1)); await p.va('#/missao/m01b'); await p.locator('.cd-rodar').waitFor();
    await p.locator('.foco-corpo textarea, .foco-corpo [contenteditable=true]').first().fill('while True: pass'); await p.locator('.cd-rodar').click(); await p.locator('.cd-estado', { hasText: 'Rodando' }).waitFor({ timeout: 60000 });
    await p.evaluate(() => { location.hash = '#/mundo/1'; }); await p.waitForTimeout(300); await p.evaluate(() => { location.hash = '#/missao/m01b'; }); await p.locator('.cd-rodar').waitFor();
    await responder(p, C.missoes.m01b.etapas[k]); await botao(p, 'Verificar').click(); await p.locator('.retorno.ok').waitFor({ timeout: 60000 }).catch(() => {}); ok(await p.locator('.retorno.ok').count() === 1, 'depois de sair de um laço infinito, o código novo roda');
  },
  async presoNoPython() {
    const k = C.missoes.m11b.etapas.findIndex(e => e.tipo === 'codigo'), p = await pagina(todas(k + 1)); await p.va('#/missao/m11b'); await p.locator('.cd-rodar').waitFor();
    for (let i = 0; i < 3; i++) { await p.locator('.piso .btn').first().click(); await p.waitForTimeout(450); }
    await p.locator('.raciocinio .btn').click(); await botao(p, 'Verificar').click(); await p.locator('.retorno.ok').waitFor({ timeout: 60000 }).catch(() => {}); ok(await p.locator('.retorno.ok').count() === 1, 'quem trava no Python leva a solução para o editor e segue');
  },
  async chute() {
    // clicar em todas as opções passa, mas não dá a marca máxima
    const p = await pagina(null), m = C.missoes.m01a; await p.va('#/missao/m01a'); await botao(p, 'Começar').click(); const verifica = async () => { await botao(p, 'Verificar').click(); await p.waitForTimeout(450); };
    const erradas = m.etapas[0].opcoes.map((o, i) => i).filter(i => !m.etapas[0].opcoes[i].certa); for (const i of erradas) { await p.locator('.fichas label').nth(i).click(); await verifica(); }
    await responder(p, m.etapas[0]); await verifica(); await botao(p, 'Seguir').click(); for (const e of [m.etapas[1], m.transf]) { await responder(p, e); await verifica(); await botao(p, 'Seguir').click(); await p.waitForTimeout(450); }
    await botao(p, 'Anotar').click(); ok(await p.locator('.marca-missao.d2').count() === 1, 'dois erros no A/B/C tiram a marca máxima');
  },
  async bandit() {
    const ex = C.missoes.m10b.etapas[0], p = await pagina(todas(1)); await p.va('#/missao/m10b'); await p.locator('.bd-tres').waitFor(); await responder(p, ex, false); await botao(p, 'Verificar').click();
    ok(await p.locator('.bandit fieldset input:not(:disabled)').count() === 0, 'errou a vitrine: só recomeçando para responder de novo'); await botao(p, 'Recomeçar').click(); await responder(p, ex); await p.waitForTimeout(450); await botao(p, 'Verificar').click(); ok(await p.locator('.retorno.ok').count() === 1, 'e recomeçando dá para acertar');
  },
  async jaSei() {
    for (let a = 1; a <= C.atos.length; a++) { const p = await pagina(null), v = new Set(); await p.va(`#/diagnostico/${a}`); for (let i = 0; i < 4; i++) { v.add(await p.locator('.foco-corpo h1').textContent()); await p.locator('.fichas label').first().click(); await botao(p, 'Seguir').click(); await p.waitForTimeout(450); } ok(v.size === 4, `caixa ${a}: quatro perguntas diferentes`); }
  },
  async palavras() {
    // fora da loja de discos, o exercício usa as próprias palavras, nos dois idiomas
    for (const l of ['pt', 'en']) for (const id of ['m02b', 'm03c', 'm07a', 'm09b']) { const p = await pagina(todas(3)); await p.goto(`${BASE}?lang=${l}&n=${n++}#/missao/${id}`); await p.locator('.foco-corpo h1').waitFor(); await responder(p, C.missoes[id].transf); await p.locator('.piso .btn').last().click(); ok(await p.locator('.retorno.ok').count() === 1, `${id} ${l}: resolve`); const x = await p.locator('.foco-corpo').innerText(); ok(!/object Object|undefined|\{\w\}|(^|\s)(disco|record)s?\b(?! sets)/i.test(x.replace(/erro custa discos|mistake costs records|\d+ records|in 30 records|every record|more records/gi, '')), `${id} ${l}: sem palavra solta da loja`); await p.context().close(); }
  },
  async links() {
    const p = await pagina(null); await p.va('#/missao/m05a'); ok(await p.locator('h1', { hasText: /fechada/ }).first().waitFor({ timeout: 8000 }).then(() => true, () => false), 'missão fechada explica por que não abre'); ok(await p.locator('a[href="#/missao/m01a"]').count() > 0, 'e leva à vez da pessoa');
    await p.va('#/mundo/5'); ok(await p.locator('h1', { hasText: /lacrado/ }).first().waitFor({ timeout: 8000 }).then(() => true, () => false), 'mundo fechado também explica');
    for (const h of ['#/missao/constructor', '#/missao/xxx', '#/mundo/99']) { await p.va(h); await p.locator('.entrada h1').waitFor(); } ok(!p.erros.length, `endereço inválido vai ao início sem erro ${p.erros}`);
    const q = await pagina({ m01a: feita('abc') }); await q.va('#/missao/m01a'); ok(!/NaN/.test(await q.locator('.foco').textContent()) && !q.erros.length, 'passo estragado recomeça a missão');
    const s = await pagina(null); await s.addInitScript(() => { Object.defineProperty(window, 'localStorage', { get() { throw new Error('bloqueado'); } }); }); await s.va('#/'); await s.locator('.entrada h1').waitFor(); ok(await s.locator('.sem-guardar').isVisible(), 'sem armazenamento, o aviso aparece na tela');
  },
  async oficina() {
    const p = await pagina(todas(0)); await p.va('#/oficina'); await p.locator('#of-tx').fill('"pão, integral",café\n"pão, integral",café\ncafé,leite\nleite'); await p.locator('.oficina button', { hasText: 'Procurar regras' }).click();
    ok(/4 compras, 3 itens/.test(await p.locator('.of-res').textContent()), 'vírgula dentro de aspas não parte o item');
    ok(await p.evaluate(async () => { const { lerCestas } = await import('./js/jogo/cesta.js'); return lerCestas('disco 12",compacto 7",café').cestas[0].length; }) === 3, 'polegada não é aspa de planilha');
    await p.locator('.oficina .ms-soltar').click(); await p.locator('.oficina .bc-tab tbody tr').waitFor(); await p.locator('.topo .lang button', { hasText: 'EN' }).click();
    ok(/integral/.test(await p.locator('#of-tx').inputValue()) && await p.locator('.oficina .bc-tab tbody tr').count() === 1, 'trocar o idioma não apaga as compras nem o caderno');
    await p.locator('#of-arq').setInputFiles({ name: 'v.csv', mimeType: 'text/csv', buffer: Buffer.from('caf\xe9;p\xe3o\ncaf\xe9;p\xe3o\nleite;p\xe3o\n', 'latin1') }); await p.waitForFunction(() => /café;pão/.test(document.querySelector('#of-tx').value), null, { timeout: 5000 }).catch(() => {}); ok(/café;pão/.test(await p.locator('#of-tx').inputValue()), 'planilha em ANSI mantém os acentos'); ok(!p.erros.length, `sem erro ${p.erros}`);
  },
};
await Promise.all(Object.entries(casos).map(([nome, f]) => f().catch(e => ok(false, `${nome}: ${e.message.slice(0, 300)}`))));
await b.close(); console.log(`cuidados: ${oks} verificações certas, ${falhas} falhas`); process.exit(falhas ? 1 : 0);
