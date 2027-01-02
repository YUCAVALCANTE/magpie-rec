// Magpie.rec: os sons do jogo, calculados na hora com Web Audio, sem nenhum arquivo. Capas passadas com os dedos, a agulha no disco e a matraca da pega.
// Dois controles nos ajustes: os sons do jogo e a voz do bicho. Nada toca antes do primeiro toque da pessoa.
let ligado = true, voz = true, a = null, ultimo = 0;
export const somLigado = () => ligado;
export const vozLigada = () => voz;
export function ligarSons(sons, bicho) { ligado = !!sons; voz = !!bicho; }

const vezes = (n, f) => { for (let i = 0; i < n; i++) f(i); };
const mesa = (a, saida) => {
  const tom = (f, t, d, v, tipo = 'sine', { ate = f, ataque = 0.006, meio = 0 } = {}) => {
    const o = a.createOscillator(), g = a.createGain(); o.type = tipo; o.frequency.setValueAtTime(f, t);
    if (meio) o.frequency.exponentialRampToValueAtTime(meio, t + d * 0.4);
    o.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(g).connect(saida); o.start(t); o.stop(t + d + 0.03);
  };
  const sopro = (t, d, v, f, { ate = f, q = 1, ataque = 0.01, tipo = 'bandpass' } = {}) => {
    const n = Math.ceil(a.sampleRate * d), b = a.createBuffer(1, n, a.sampleRate), x = b.getChannelData(0); for (let i = 0; i < n; i++) x[i] = Math.random() * 2 - 1;
    const s = a.createBufferSource(), k = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; k.type = tipo; k.Q.value = q; k.frequency.setValueAtTime(f, t); k.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    s.connect(k).connect(g).connect(saida); s.start(t);
  };
  return { tom, sopro, a, saida };
};
const VOLUME = {certo: 0.52, erro: 0.49, pagina: 0.72, fim: 0.27, bicho: 0.37};
const SONS = {
  // os dedos passando as capas dentro da caixa
  pagina: ({ sopro }, t) => { [0, .055, .11].forEach((d, i) => sopro(t + d, .05, .34 - i * .05, 1500 + i * 300, { ate: 2600, q: 1.1, ataque: .006 })); return .26; },
  // a agulha encosta no disco e vem um acorde curto
  certo: ({ tom, sopro }, t) => { sopro(t, .03, .4, 1800, { q: 2, ataque: .001 }); sopro(t + .05, .25, .05, 5200, { q: .6, ataque: .02 }); [294, 370, 440, 554].forEach((f, i) => tom(f, t + .08 + i * .012, .75 - i * .06, .17, 'triangle', { ataque: .006 })); tom(147, t + .08, .5, .3, 'sine', { ataque: .008 }); return .95; },
  // a agulha pula: dois estalos e a nota que escorrega
  erro: ({ tom, sopro }, t) => { sopro(t, .02, .7, 2600, { q: 1.5, ataque: .001 }); tom(240, t + .02, .16, .22, 'triangle', { ate: 205 }); sopro(t + .2, .02, .6, 2300, { q: 1.5, ataque: .001 }); tom(228, t + .22, .24, .2, 'triangle', { ate: 160 }); return .5; },
  // o disco acaba de tocar: linha de baixo, acorde e prato
  fim: ({ tom, sopro }, t) => { [98, 123.5, 146.8, 196].forEach((f, i) => tom(f, t + i * .17, .2, .6, 'triangle', { ataque: .005 })); vezes(4, i => sopro(t + i * .17, .03, .25, 6000, { q: .8, ataque: .001 })); [392, 494, 587, 740].forEach((f, i) => tom(f, t + .72 + i * .015, 1.3 - i * .08, .17, 'triangle', { ataque: .01 })); tom(98, t + .72, 1, .5, 'sine', { ataque: .006 }); sopro(t + .72, .9, .16, 7000, { q: .5, ataque: .003, tipo: 'highpass' }); return 2.1; },
  // a pega: a matraca rouca e rápida, chac-chac-chac
  bicho: ({ tom, sopro }, t) => { vezes(7, i => { const d = t + i * .082 + (i > 4 ? .03 : 0), f = 2500 - i * 60; sopro(d, .05, .95, f, { ate: f * .72, q: 2.4, ataque: .003 }); sopro(d, .04, .5, f * 1.7, { q: 3, ataque: .002 }); tom(f * .46, d, .045, .2, 'sawtooth', { ate: f * .34, ataque: .003 }); }); return .75; }
};
function tocar(nome) {
  if (document.hidden || (navigator.userActivation && !navigator.userActivation.hasBeenActive)) return;
  try {
    a ||= new (window.AudioContext || window.webkitAudioContext)();
    if (a.state === 'suspended') a.resume();
    const g = a.createGain(); g.gain.value = VOLUME[nome]; g.connect(a.destination);
    SONS[nome](mesa(a, g), a.currentTime + 0.02);
  } catch { /* sem áudio, sem problema */ }
}
// dois sons no mesmo instante viram um só
function efeito(nome) {
  if (!ligado || performance.now() - ultimo < 250) return;
  ultimo = performance.now(); tocar(nome);
}
export const som = { certo: () => efeito('certo'), erro: () => efeito('erro'), pagina: () => efeito('pagina'), fim: () => efeito('fim') };
let falou = 0;
export function vozDoBicho() {
  if (!voz || performance.now() - falou < 900) return;
  falou = performance.now(); tocar('bicho');
}
