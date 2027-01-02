// Magpie.rec: a capinha de cada disco. O desenho vem do gênero (samba é roda, rock é bico, rap é bloco...) e as cores saem do nome:
// o mesmo disco tem sempre a mesma capa, em qualquer tela, e discos do mesmo gênero parecem parentes.
const NS = 'http://www.w3.org/2000/svg';
const GEN = ['samba', 'forró', 'rock', 'jazz', 'eletrônica', 'MPB', 'brega', 'rap'];
const PR = '#17151a', CRE = '#f4e6c8', VM = '#c8321f', AMA = '#f2b62c', TEAL = '#14808a', AZ = '#2a3f8f', ROSA = '#e77f7a', LAR = '#ea6a24';
const CORES = [[VM, CRE, PR], [TEAL, AMA, CRE], [AMA, VM, PR], [AZ, ROSA, CRE], [CRE, TEAL, VM], [ROSA, AZ, CRE], [LAR, CRE, AZ], [PR, AMA, VM], [CRE, AZ, LAR], [AZ, AMA, CRE], [TEAL, CRE, VM]];
let GENERO = {};
export function guardarDiscos(lista) { GENERO = Object.fromEntries((lista || []).map(([t, g]) => [t, g])); }
const semente = t => [...t].reduce((s, c) => (s * 31 + c.codePointAt(0)) >>> 0, 7);
const c = (x, y, r, f) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${f}"/>`, r = (x, y, w, a, f) => `<rect x="${x}" y="${y}" width="${w}" height="${a}" fill="${f}"/>`, p = (d, f) => `<path d="${d}" fill="${f}"/>`;
const MOTIVO = [
  (b, k, v) => c([32, 32, 20][v], [32, 24, 40][v], 23, b) + c([32, 32, 20][v], [32, 24, 40][v], 14, k) + c([32, 32, 20][v], [32, 24, 40][v], 6, b) + (v ? r(0, 54, 64, 4, k) : ''),
  (b, k, v) => [0, 1, 2, 3].map(i => `<path d="M-4 ${14 + i * 15}l12 -9 12 9 12 -9 12 9 12 -9 12 9" fill="none" stroke="${i % 2 ? b : k}" stroke-width="${5 + v}"/>`).join(''),
  (b, k, v) => p(['M32 5L60 58H4Z', 'M4 5H60L32 58Z', 'M5 4L60 32L5 60Z'][v], b) + c([32, 32, 24][v], [42, 22, 32][v], 8, k),
  (b, k, v) => [18, 38, 27, 46, 33].map((h, i) => r(5 + i * 11.4, v === 1 ? 6 : 58 - h, 8.4, h, i % 2 ? k : b)).join('') + (v === 2 ? c(50, 13, 7, k) : ''),
  (b, k, v) => Array.from({ length: 9 }, (_, i) => c(13 + (i % 3) * 19, 13 + Math.floor(i / 3) * 19, [7, 4 + (i % 3) * 2, 8 - Math.floor(i / 3) * 2][v], (i + v) % 2 ? k : b)).join(''),
  (b, k, v) => [p('M4 32A28 28 0 0 1 60 32Z', b) + p('M4 32A28 28 0 0 0 60 32Z', k), p('M32 4A28 28 0 0 1 32 60Z', b) + p('M32 4A28 28 0 0 0 32 60Z', k), p('M4 30A28 28 0 0 1 60 30Z', b) + r(4, 36, 56, 6, k) + r(12, 47, 40, 6, k)][v],
  (b, k, v) => p('M32 58L7 31V15L19 7L32 18L45 7L57 15V31Z', b) + p(['M32 44L18 29V21L25 17L32 24L39 17L46 21V29Z', 'M32 58V18L45 7L57 15V31Z', 'M32 18L19 7L7 15V31Z'][v], k),
  (b, k, v) => r([6, 32, 6][v], 6, 26, 26, b) + r([32, 6, 6][v], 32, 26, 26, k) + r([38, 12, 38][v], 12, 14, 14, k) + (v === 2 ? r(38, 38, 20, 20, b) : ''),
];
// onde o papelão gastou: cinco desgastes diferentes
const GASTO = ['M0 0h4l-2 1.600-2 3zM64 40v6l-1.200-2.500z', 'M64 64h-5l3-1.500 2-3zM22 0h7l-3 1z', 'M0 64v-4l1.500 1.800 3 2.200zM64 12v5l-1-2z', 'M64 0v4.500l-1.700-2.500-3.300-2zM0 30v7l1.100-4z', 'M30 64h9l-5-1.200zM0 0h3l-3 2z'];
export function capinha(nome, genero, classe = '') {
  const g = Math.max(0, typeof genero === 'number' ? genero : GEN.indexOf(typeof genero === 'string' ? genero : genero?.pt)), s = semente(nome), [a, b, k] = CORES[s % CORES.length];
  const svg = document.createElementNS(NS, 'svg'); svg.setAttribute('viewBox', '0 0 64 64'); svg.setAttribute('class', `capinha ${classe}`.trim()); svg.setAttribute('aria-hidden', 'true'); svg.setAttribute('focusable', 'false');
  svg.innerHTML = r(0, 0, 64, 64, a) + MOTIVO[g](b, k, (s >>> 4) % 3) + `<path d="${GASTO[(s >>> 7) % GASTO.length]}" fill="#efe3c6"/>`;
  return svg;
}
// o disco citado em negrito no começo de uma resposta, ou em qualquer ponto de um enunciado
export function capinhaDe(texto, noComeco, classe) {
  for (const [, n] of String(texto || '').matchAll(/\*\*([^*]+)\*\*/g)) if (n in GENERO) return capinha(n, GENERO[n], classe); else if (noComeco) break;
  return null;
}
