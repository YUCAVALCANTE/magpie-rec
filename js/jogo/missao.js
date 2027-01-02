// Magpie.rec: uma missão inteira em tela focada.
// Abertura (o caso e a ideia) → etapas → situação nova (transferência) → regra para o caderno → resultado e próxima missão.
import { capinhaDe } from './capinha.js';
import { t, tx, L, nomeMundo } from './i18n.js';
import { h, rico, ricoBlocos, fala, anunciar, limpar, cena, bicho, rodape } from './ui.js';
import * as E from './estado.js';
import { lerRascunho, guardarRascunho } from './rascunho.js';
import { abrirFoco } from './foco.js';
import { montarExercicio, contexto } from './exercicios.js';
import { quadroCodigo } from './quadros.js';
import { guia } from './mascote.js';
import { som, vozDoBicho } from './sons.js';
import { ev } from './metricas.js';
import { dominio, liberada } from './progresso.js';
import { idsGanhas, novasDesde, avisoNovas } from './conquistas.js';

const XP_ETAPA = 10, XP_TRANSF = 20, XP_MISSAO = 25, BONUS = { marca: 15, desafio: 20 };
const FALAS_OK = [
  () => L('Isso. E você sabe dizer por quê, que é a parte que conta.', 'That\'s it. And you can say why, which is the part that counts.'),
  () => L('Boa! Essa a Vera assinava embaixo.', 'Nice! Vera would sign off on that.'),
  () => L('Vale para qualquer vitrine, não só para a da Lado B.', 'It holds for any shop window, not just Side B.'),
];

// onde tentar é jogar (ou programar), errar não tira a marca máxima
const TENTAR = ['bancada', 'codigo', 'vitrine', 'podar', 'vizinhos', 'fatores', 'perguntar', 'semanas', 'bandit'];

// quem já aparece na capa do mundo não precisa do retrato ao lado da fala
const NA_CAPA = { 1: 'vera', 3: 'magpie', 4: 'juca', 6: 'magpie', 7: 'juca', 8: 'magpie', 9: 'magpie', 10: 'magpie', 11: 'juca', 12: 'banda' };
// quem chega direto (pelo link de uma aula, por exemplo) a uma missão ainda fechada fica sabendo por quê e por onde entrar
export function fechada(C, raiz, id, mundo) {
  const vez = C.ordem.find(x => liberada(C, x) && !E.estado().missoes[x]?.concluida) || C.ordem[0], nn = String(C.missoes[id].mundo).padStart(2, '0');
  limpar(raiz).append(h('div', { class: 'pagina' }, h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')), h('section', { class: 'papel' },
    h('p', { class: 'kicker' }, mundo || tx(C.missoes[id].titulo)), h('h1', { tabindex: '-1' }, mundo ? L('Este disco ainda está lacrado', 'This record is still sealed') : L('Esta missão ainda está fechada', 'This mission is still closed')),
    h('p', {}, L('As missões abrem uma depois da outra. A sua vez agora é ', 'Missions open one after the other. Your next one is '), h('b', {}, `“${tx(C.missoes[vez].titulo)}”`), L('. Se você já conhece o assunto, quatro perguntas abrem a caixa inteira.', '. If you already know the subject, four questions open the whole crate.')),
    h('p', { class: 'acoes' }, h('a', { class: 'btn tinta', href: `#/missao/${vez}` }, L('Ir para a minha vez', 'Go to my next one')), h('a', { class: 'btn vazado', href: `#/diagnostico/${C.mundos[C.missoes[id].mundo - 1].ato}` }, t('jaSei')), h('a', { class: 'btn vazado', href: `aulas/${nn}/` }, L('Ler a aula', 'Read the lesson')))), rodape()));
  raiz.querySelector('h1').focus();
}
export function telaMissao(C, raiz, id) {
  const mi = Object.hasOwn(C.missoes, id) ? C.missoes[id] : null;
  if (!mi) { location.replace('#/'); return; }
  if (!liberada(C, id)) { fechada(C, raiz, id); return; }
  const mundo = C.mundos[mi.mundo - 1], nn = String(mundo.numero).padStart(2, '0');
  const reg = E.missao(id);
  const passos = ['abertura', ...mi.etapas.map((_, i) => i), 'transf', 'regra'], total = passos.length;
  let passo = Math.min(reg.passo || 0, total - 1), xpGanho = 0;
  const retomou = passo > 0, ganhasAntes = idsGanhas(C, E.estado());
  const F = abrirFoco(raiz, { fechar: `#/mundo/${mundo.numero}` });
  const G = guia(limpar, rico), dizer = G.dizer, reagir = G.reagir;
  const palavras = mi.termos?.length ? h('details', { class: 'palavras' }, h('summary', {}, t('termos')), h('dl', {}, mi.termos.map(x => h('div', {}, h('dt', {}, tx(x.t)), h('dd', {}, rico(x.d, 'span')))))) : null;
  F.lado.append(G.el, palavras || '');
  const largo = () => matchMedia('(min-width: 63.8em)').matches;
  ev('licao_inicio', { licao: id });

  const kicker = extra => h('p', { class: 'kicker' }, `${t('mundo', { n: nn })} · ${nomeMundo(mundo.numero)} · ${extra || tx(mi.titulo)}${mi.desafio ? ` · ${t('desafioAto')}` : ''}`);
  const botao = (rot, cls, fn) => h('button', { type: 'button', class: `btn ${cls}`, onclick: fn }, rot);
  const focarTitulo = () => { F.corpo.querySelector('h1')?.focus({ preventScroll: true }); scrollTo({ top: 0 }); };
  const mostrar = el => el.scrollIntoView({ block: 'nearest', behavior: document.documentElement.classList.contains('sem-movimento') ? 'auto' : 'smooth' });

  function ir(n) {
    passo = n; E.salvarPasso(id, Math.min(passo, total - 1));
    F.progresso(passo / total, { atual: passo + 1, total }); som.pagina();
    const p = passos[passo];
    F.pedirConfirmacao(p !== 'abertura');
    if (palavras) palavras.open = p === 'abertura' || largo();
    if (p === 'abertura') abertura(); else if (p === 'transf') exercicio(mi.transf, true); else if (p === 'regra') regra(); else exercicio(mi.etapas[p], false, p);
  }

  function abertura() {
    limpar(F.corpo).append(h('div', { class: 'cena-topo' }, mi.mostra ? cena(mi.mostra, 'pronto') : cena(mundo.numero, 'pronto')), kicker(L(`missão ${mundo.missoes.indexOf(id) + 1}`, `mission ${mundo.missoes.indexOf(id) + 1}`)), h('h1', { tabindex: '-1' }, tx(mi.titulo)),
      h('div', { class: !mi.mostra && NA_CAPA[mundo.numero] === mi.quem ? 'sem-retrato' : null }, fala(mi.quem, rico(mi.abertura))), mi.aparte ? fala(mi.aparte.quem, rico(mi.aparte.texto)) : null,
      h('section', { class: 'ideia' }, h('h2', {}, t('ideia')), ricoBlocos(mi.ideia)));
    dizer(retomou ? t('retomando') : L('Leia o caso com calma. Quando quiser, comece.', 'Read the case at your own pace. Start when you like.'));
    limpar(F.botoes).append(botao(t('comecarMissao'), 'tinta', () => ir(1)));
    focarTitulo();
  }

  // o enunciado, com a capa do disco de que ele fala
  const cabeca = ex => { const k = capinhaDe(tx(ex.enunciado), false, 'grande'), t1 = rico(ex.enunciado, 'h1', { tabindex: '-1' }); return k ? h('div', { class: 'com-capa' }, k, t1) : t1; };
  function exercicio(ex, transf, indice) {
    const gaveta = `${id}.${transf ? 'T' : indice}`, x = montarExercicio(ex.tipo === 'codigo' ? { ...ex, rascunho: { ler: () => lerRascunho(gaveta), guardar: v => guardarRascunho(gaveta, v) } } : ex), lab = ['bancada', 'codigo'].includes(ex.tipo);
    const retorno = h('div', { class: 'retorno', hidden: true });
    let errou = 0, pista = 0, pedidas = 0, demo = false, resolvido = false, certeza = null;
    const n = ex.pistas.length;
    const certezaEl = lab ? null : h('fieldset', { class: 'certeza', hidden: true }, h('legend', {}, t('certeza')),
      [1, 2, 3].map(k => { const i = `cz-${k}`; return h('label', { for: i, class: 'cz' }, h('input', { type: 'radio', name: 'certeza', id: i, value: String(k), class: 'visualmente-oculto', onchange: () => { certeza = k; } }), h('span', {}, t(`certeza${k}`))); }));
    limpar(F.corpo).append(kicker(transf ? t('casoNovo') : null), cabeca(ex), transf ? h('p', { class: 'sub' }, t('casoNovoTx')) : null,
      ex.apoio ? rico(ex.apoio, 'p', { class: 'apoio' }) : null, (ex.contexto || []).map(contexto), x.el,
      certezaEl, retorno);
    // a pergunta de certeza só aparece depois que a pessoa mexe na resposta (uma coisa de cada vez)
    if (certezaEl) ['change', 'input', 'click'].forEach(e => x.el.addEventListener(e, () => { if (!resolvido) certezaEl.hidden = false; }));
    reagir(null);
    dizer(transf ? L('Situação nova, mesma ideia. Você consegue.', 'New situation, same idea. You can do it.') : ex.tipo === 'codigo' ? L('O Python aqui é de verdade. Rode quantas vezes quiser.', 'The Python here is real. Run it as many times as you like.') : ex.tipo === 'bancada' ? L('Preveja, rode e leia o caderno. Pode rodar quantas vezes quiser.', 'Predict, run and read the notebook. Run it as many times as you like.')
      : ex.tipo === 'vitrine' ? L('Troque os discos de lugar e veja as metas mudarem.', 'Move the records around and watch the goals change.')
      : ex.tipo === 'podar' ? L('Contar custa uma passada pela pilha de recibos. Só conte o que não der para saber antes.', 'Counting costs a trip through the pile of receipts. Only count what you can\'t know beforehand.')
      : ex.tipo === 'vizinhos' ? L('Olhe as linhas com calma: quem dá nota alta nos mesmos discos?', 'Look at the rows calmly: who rates the same records highly?')
      : ex.tipo === 'fatores' ? L('Mexa num número por vez e siga o erro típico.', 'Move one number at a time and follow the typical error.')
      : ex.tipo === 'perguntar' ? L('Quem acabou de entrar tem pressa. Cada pergunta precisa valer a pena.', 'Someone who just walked in is in a hurry. Every question must earn its place.')
      : ex.tipo === 'semanas' ? L('Escolha a regra e passe as semanas. O que você mostra hoje vira o dado de amanhã.', 'Choose the rule and let the weeks go by. What you show today becomes tomorrow\'s data.')
      : ex.tipo === 'bandit' ? L('Ninguém sabe qual vitrine vende mais. Só dá para descobrir abrindo a porta.', 'Nobody knows which window sells more. The only way to find out is to open the door.')
      : ex.tipo === 'numero' ? L('Pode fazer a conta no verso de um recibo.', 'Feel free to do the sum on the back of a receipt.') : L('Leia com calma. A dica está logo abaixo, se precisar.', 'Take your time. There\'s a hint just below if you need it.'));

    const rotDica = () => (pista < n ? `${t('pedirDica')} ${pista + 1}/${n + 1}` : t('exemplo'));
    const dica = k => h('div', { class: 'retorno-dica' }, h('b', {}, L(`Dica ${k + 1}: `, `Hint ${k + 1}: `)), rico(ex.pistas[k], 'span'));
    const caixaDicas = h('div', { class: 'dicas', role: 'status' }); retorno.before(caixaDicas);
    // o raciocínio pronto; no Python, com a solução inteira, para ninguém ficar preso
    const pronto = () => [ricoBlocos(ex.explica), ex.tipo === 'codigo' ? [quadroCodigo({ arquivo: ex.arquivo, codigo: ex.solucao }), h('p', {}, L('É a solução inteira. Leia linha por linha, leve para o editor e rode.', 'This is the whole solution. Read it line by line, take it to the editor and run it.'))] : null];
    const copiar = () => (ex.tipo === 'codigo' ? h('p', {}, botao(L('Copiar para o editor', 'Copy to the editor'), 'tinta mini', () => { x.escrever(tx(ex.solucao)); anunciar(L('A solução está no editor.', 'The solution is in the editor.')); mostrar(x.focar().closest('.q-editor')); x.focar().focus({ preventScroll: true }); })) : null);
    const bDica = botao(rotDica(), 'vazado', () => {
      if (pista < n) { caixaDicas.append(dica(pista)); pista++; pedidas++; bDica.textContent = rotDica(); }
      else { demo = true; caixaDicas.append(h('div', { class: 'raciocinio' }, h('p', { class: 'rac-tit' }, t('exemplo')), pronto(), copiar())); bDica.disabled = true; }
      mostrar(caixaDicas.lastElementChild);
    });
    const bVer = botao(t('verificar'), 'tinta', conferir);
    x.el.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.matches('input[type=text]')) { e.preventDefault(); bVer.click(); } });
    limpar(F.botoes).append(bDica, x.recomecar || null, bVer);
    focarTitulo();

    // sem internet o exercício de Python não prende ninguém: dá para ler o raciocínio e seguir, como quem viu o exemplo
    const semPython = () => h('p', {}, botao(L('Seguir sem rodar', 'Go on without running it'), 'vazado mini', () => { demo = true; E.registrarEtapa(id, indice, { pista: pedidas, demo, transf }); x.travar(); resolvido = true;
      retorno.className = 'retorno aviso'; limpar(retorno).append(h('p', { class: 'retorno-tit' }, t('exemplo')), pronto()); limpar(F.botoes).append(botao(t('seguir'), 'tinta', () => ir(passo + 1))); mostrar(retorno); }));
    let conferindo = false;
    async function conferir() {
      if (resolvido || conferindo) return;
      conferindo = true; bVer.disabled = true;
      let r; try { r = await x.conferir(); } finally { conferindo = false; bVer.disabled = false; }
      if (!retorno.isConnected) return; // a pessoa saiu enquanto o Python rodava
      retorno.hidden = false;
      if (r.vazio) { limpar(retorno).append(h('p', { class: 'retorno-tit' }, r.vazio)); retorno.className = 'retorno aviso'; if (r.semPython) retorno.append(semPython()); anunciar(r.vazio); mostrar(retorno); return; }
      ev('resposta', { licao: id, exercicio: `${id}.${transf ? 'T' : indice + 1}`, acertou: !!r.ok, detalhe: r.detalhe });
      if (certeza) E.registrarPrevisao(id, transf ? 'transf' : indice, { certeza, acertou: !!r.ok });
      if (r.ok) {
        resolvido = true; x.travar(); if (ex.tipo === 'codigo') guardarRascunho(gaveta, null);
        if (certezaEl) { if (certeza) certezaEl.querySelectorAll('input').forEach(i => { i.disabled = true; }); else certezaEl.hidden = true; }
        const primeira = transf ? !reg.transf : !reg.etapas[indice];
        E.registrarEtapa(id, indice, { pista: pedidas, demo, transf, erro: errou });
        if (primeira) { const g = (transf ? XP_TRANSF : XP_ETAPA) / (demo ? 2 : 1); xpGanho += g; E.ganharXp(g); }
        retorno.className = 'retorno ok';
        limpar(retorno).append(h('p', { class: 'retorno-tit' }, t('certo')), certeza === 3 ? h('p', { class: 'calibra' }, t('calibrou')) : null, r.porque ? rico(r.porque) : null, ricoBlocos(ex.explica));
        dizer(demo ? (ex.tipo === 'codigo' ? L('Rodou. Agora leia linha por linha e veja o que mudou.', 'It ran. Now read it line by line and see what changed.') : L('Certo. Agora tente contar o motivo com as suas palavras.', 'Right. Now try telling the reason in your own words.')) : errou ? L('Agora sim. Leia o motivo, que é ele que fica.', 'There it is. Read the reason: that\'s the part that stays.') : FALAS_OK[((Number(indice) || 0) + (transf ? 2 : 0)) % 3]()); reagir('feliz'); som.certo();
        limpar(F.botoes).append(botao(t('seguir'), 'tinta', () => ir(passo + 1)));
        F.botoes.querySelector('button').focus({ preventScroll: true });
      } else {
        E.registrarErro(id, r.detalhe || ''); if (!TENTAR.includes(ex.tipo)) errou++;
        retorno.className = 'retorno nao';
        const dar = pista === 0 && !['bancada', 'vitrine', 'perguntar', 'semanas'].includes(ex.tipo); // nestas, a lista do que falta já é a dica
        limpar(retorno).append(h('p', { class: 'retorno-tit' }, r.quase ? t('quase') : t('ainda')), certeza === 3 ? h('p', { class: 'calibra' }, t('surpresa')) : null,
          r.porque ? rico(r.porque) : null, r.msg ? h('p', {}, r.msg) : null, dar ? dica(0) : null);
        if (dar) { pista = 1; bDica.textContent = rotDica(); }
        dizer(L('A agulha pulou. Leia o motivo e ponha o disco de novo.', 'The needle skipped. Read the reason and put the record back on.')); reagir('preocupa'); som.erro();
      }
      mostrar(retorno); anunciar(retorno.textContent);
    }
  }

  function regra() {
    limpar(F.corpo).append(kicker(), h('h1', { tabindex: '-1' }, t('regraDiario')), h('div', { class: 'regra-cartao' }, h('p', { class: 'rc-tit' }, tx(mi.titulo)), rico(mi.regra, 'p', { class: 'rc-regra' })));
    dizer(L('Esta vai para o caderno. Serve para qualquer lista de sugestões.', 'This one goes in the notebook. It works for any list of suggestions.')); reagir('feliz');
    limpar(F.botoes).append(botao(L('Anotar e concluir', 'Write it down and finish'), 'tinta', concluir));
    focarTitulo();
  }

  function concluir() {
    const primeira = !E.estado().missoes[id]?.concluida;
    E.concluirMissao(id); F.pedirConfirmacao(false);
    const d = dominio(C, id), bonus = primeira ? [d === 3 && [BONUS.marca, L('marca máxima', 'top mark')], mi.desafio && [BONUS.desafio, L('desafio', 'challenge')]].filter(Boolean) : [];
    if (primeira) { const g = XP_MISSAO + bonus.reduce((s, [v]) => s + v, 0); xpGanho += g; E.ganharXp(g); }
    ev('licao_fim', { licao: id });
    F.progresso(1, { atual: total, total, fim: true }); som.fim();
    setTimeout(() => { if (F.corpo.isConnected && F.corpo.querySelector('.fim')) vozDoBicho(); }, 2100); // depois da música, o bicho comemora
    const novas = novasDesde(C, E.estado(), ganhasAntes);
    const prox = C.ordem[C.ordem.indexOf(id) + 1], feitas = mundo.missoes.filter(m => E.estado().missoes[m]?.concluida).length;
    const pronto = feitas === mundo.missoes.length, falta = mundo.missoes.length - feitas;
    const quem = mi.quem === 'magpie' ? ['vera', 'juca', 'banda'][mundo.numero % 3] : mi.quem;
    limpar(F.corpo).append(h('div', { class: 'fim' },
      h('figure', { class: 'fim-cena', 'aria-hidden': 'true' }, cena(mundo.numero, pronto ? 'pronto' : 'traco'), bicho(quem, 'fim-bicho'), h('span', { class: 'pingos' }, Array.from({ length: 9 }, () => h('i')))),
      kicker(), h('h1', { tabindex: '-1' }, pronto ? L(`${nomeMundo(mundo.numero)}: disco à mostra!`, `${nomeMundo(mundo.numero)}: record out!`) : t('fimTitulo')),
      h('p', { class: 'fim-xp' }, xpGanho ? t('fimXp', { n: xpGanho }) : L('Sem XP novo: esta você já tinha feito.', 'No new XP: you had done this one before.'), bonus.map(([v, r]) => h('small', {}, L(` ${r}: +${v}`, ` ${r}: +${v}`)))), avisoNovas(novas),
      h('p', {}, pronto ? L('As três missões estão feitas. O disco saiu da capa e está pronto para tocar.', 'All three missions are done. The record is out of its sleeve and ready to play.') : L(`${falta === 1 ? 'Falta uma missão' : `Faltam ${falta} missões`} para o disco sair desta capa.`, `${falta} more mission${falta > 1 ? 's' : ''} until the record slides out of this sleeve.`)),
      h('div', { class: `marca-missao d${d}` }, h('span', { class: 'mm-disco', 'aria-hidden': 'true' }, `${d}/3`), h('b', {}, t('fimNivel', { n: t(`nivel${d}`) })), h('p', {}, t(`nivelExp${d}`)))));
    if (palavras) palavras.open = false;
    dizer(prox ? L(`A próxima: “${tx(C.missoes[prox].titulo)}”`, `Up next: “${tx(C.missoes[prox].titulo)}”`) : L('Os doze discos estão à mostra. Falta a vitrine nova!', 'All twelve records are out. Only the new window is left!')); reagir('feliz');
    limpar(F.botoes).append(botao(t('paraEstante'), 'vazado', () => { location.hash = '#/'; }),
      prox ? botao(t('proxima'), 'tinta', () => { location.hash = `#/missao/${prox}`; }) : C.projeto ? botao(t('projeto'), 'tinta', () => { location.hash = '#/projeto'; }) : null);
    focarTitulo(); anunciar(`${t('fimTitulo')}. ${xpGanho ? t('fimXp', { n: xpGanho }) : ''}`);
  }
  ir(passo);
}
