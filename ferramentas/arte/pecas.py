"""O resto da arte: a loja da abertura, os bichos, os retratos, as texturas, a mesa, os selos e as marcas.
  python3 ferramentas/arte/pecas.py            tudo
  python3 ferramentas/arte/pecas.py loja og    só essas"""
import sys
from scipy import ndimage as nd
from PIL import Image
from cenas import *
def guarda(R, nome, q=84, alfa=True): r, al = R.fim(); grava(r, str(IMG/nome), al if alfa else None, q)

def _parede(R, w, h, l=196, escuro=.62, x0=-46, y0=-60):
    n = 0
    for j in range(int((h-y0)/l)+1):
        for i in range(int((w-x0)/l)+1): capa_(R, x0+i*l, y0+j*l, l-12, (i*5+j*3+i*j) % 72, n+1); n += 1
    R.tom(ret(-20, -20, w+40, h+40), escuro, 1)
def loja():
    """A loja por dentro, sem a pega: ela entra por cima, viva. À esquerda fica a folha de apresentação."""
    R = Pilha(1600, 820, PR, 1.25, None, 3); _parede(R, 1600, 820); disco(R, 1430, 372, 246, TEAL); R.camada(ret(940, 84, 560, 590, 2), AMA, 'liso', alt=11, b=3, arte=el(1224, 420, 214, None, VM)); titulo(R, 'LADO B', 972, 184, 496, PR, 0, 60); gasto(R, 940, 84, 560, 590, 77, 1.3)
    caixote(R, -40, 690, 860, 190, 6); caixote(R, 812, 690, 900, 190, 4); guarda(R, 'loja.webp', 80, False)
def loja_cel():
    R = Pilha(780, 760, PR, 1, None, 4); _parede(R, 780, 760, 170); disco(R, 590, 330, 210, TEAL); R.camada(ret(130, 76, 500, 520, 2), AMA, 'liso', alt=10, b=3, arte=el(380, 372, 190, None, VM)); titulo(R, 'LADO B', 158, 166, 444, PR, 0, 61); gasto(R, 130, 76, 500, 520, 78, 1.2); caixote(R, -40, 612, 880, 170, 5); guarda(R, 'loja-cel.webp', 78, False)
def bichos():
    for nome, hu in (('magpie', 'normal'), ('magpie-pisca', 'pisca'), ('magpie-feliz', 'feliz'), ('magpie-preocupa', 'preocupa')):
        R = Pilha(700, 380, '#fff', 1.2, (-454, -364, 700, 380), 3, True); cola(R, lambda S: pega(S, 0, 0, 1, hu), -450, -360, 692, 372, 6, 3); guarda(R, f'{nome}.webp')
    for nome, w, h, fn in (('vera', 420, 470, lambda S: (texugo(S, 210, 440, 1.04), texugo_maos(S, 210, 440, 1.04))), ('juca', 400, 400, lambda S: camundongo(S, 190, 380, 1.2))):
        R = Pilha(w, h, '#fff', 1, None, 3, True); cola(R, fn, 6, 4, w-12, h-12, 6, 3); guarda(R, f'{nome}.webp')
    R = Pilha(560, 440, '#fff', 1, None, 3, True); cola(R, lambda S: (sapo(S, 150, 290, 1., '#6f9e3c', inst='voz'), sapo(S, 400, 290, 1., '#c9783a', inst='caixa')), 6, 6, 548, 300, 5, 3, 4); cola(R, lambda S: sapo(S, 272, 420, 1.1, '#3f8f93', inst='guitarra'), 60, 140, 440, 292, 5, 6, 5); guarda(R, 'banda.webp')
def retratos():
    """Rostos em capinhas de compacto: 200 x 200, cada um com a sua cor."""
    for nome, cor, sol, fn in (('magpie', TEAL, CRE, lambda S: pega(S, -8, 318, .86)), ('magpie-feliz', TEAL, CRE, lambda S: pega(S, -8, 318, .86, 'feliz')), ('magpie-preocupa', TEAL, CRE, lambda S: pega(S, -8, 318, .86, 'preocupa')),
                               ('vera', AMA, CRE, lambda S: texugo(S, 101, 358, .87)), ('juca', ROSA, CRE, lambda S: camundongo(S, 101, 278, .84)), ('banda', VM, AMA, lambda S: sapo(S, 100, 246, .96, '#3f8f93', inst='nada'))):
        R = Pilha(200, 200, cor, 1.6, None, 3); R.camada(ret(-9, -9, 220, 220), cor, 'liso', alt=0, b=1, sombra=0, arte=el(100, 104, 80, None, sol)); cola(R, fn, -150, -20, 500, 360, 4, 5, 4); gasto(R, 0, 0, 200, 200, 31, .8); guarda(R, f'retrato-{nome}.webp', 86, False)
def posteres():
    """Um disco por personagem, para a abertura da missão que fala dele."""
    for nome, cor, sol, t, fn, j in (('juca', LAR, CRE, 'JUCA', lambda S: camundongo(S, 292, 592, 1.34), (80, 170, 460, 424)), ('banda', PR, VM, 'GARAGEM', lambda S: (sapo(S, 170, 500, 1.05, '#6f9e3c', inst='voz'), sapo(S, 430, 500, 1.05, '#c9783a', inst='caixa'), sapo(S, 300, 590, 1.16, '#3f8f93', inst='guitarra')), (20, 180, 560, 414)),
                                  ('vera', AZ, AMA, 'VERA', lambda S: (texugo(S, 300, 600, 1.12), texugo_maos(S, 300, 600, 1.12)), (100, 140, 400, 460)), ('magpie', ROSA, CRE, 'MAGPIE', lambda S: pega(S, 392, 574, .88), (20, 250, 570, 330))):
        R = Pilha(L_, L_, cor, ESC, None, 44); chapa(R, ret(0, 0, 600, 600), cor); chapa(R, el(300, 372, 214), sol); titulo(R, t, 26, 34+548/largura(t, 1) if len(t) > 4 else 150, 548 if len(t) > 4 else 116*largura(t, 1), AMA if nome == 'banda' else CRE, 0, 80+len(nome)); cola(R, fn, *j, 6, 8, 3); gasto(R, 0, 0, L_, L_, 33, 1.1); a = R.fim()[0]
        R = Pilha(L_+FORA+12, L_+20, '#fff', ESC, None, 61, True); disco(R, 6+L_-292+FORA, 306, 288, VM); sombra_em(R, 6, 6, L_, L_); cola_capa(R, a); salva(R, f'poster-{nome}.webp')
def texturas():
    # encarte: papel creme com a beirada lascada, usado como moldura de nove fatias
    # os quatro lados e o miolo se repetem sem emenda: o recorte e a fibra são periódicos no tamanho da fatia
    T = 432; rg = np.random.default_rng(9); t = (np.arange(480)-24) % T
    def borda(): v = sum(p*nd.gaussian_filter1d(rg.standard_normal(T), q, mode='wrap')*math.sqrt(q) for p, q in ((1.5, 14), (1.2, 5), (.8, 1.6))); return np.clip(8.5+v*1.5, 2, 17)[t]
    yy, xx = np.mgrid[0:480, 0:480]; l, r, c_, b_ = (borda() for _ in range(4)); dist = np.minimum(np.minimum(xx-l[yy], 479-r[yy]-xx), np.minimum(yy-c_[xx], 479-b_[xx]-yy)); m = nd.binary_fill_holes(dist > 0)
    fib = sum(p*nd.gaussian_filter(rg.standard_normal((T, T)), q, mode='wrap')*q for p, q in ((1, 1.), (1.2, 4), (.8, 16)))[np.ix_(t, t)]; rgb = np.ones((480, 480, 3), np.float32)*hexa('#fbf3e2')*(1+.008*fib)[..., None]
    bei = np.clip(1-(nd.distance_transform_edt(m)-1)/5, 0, 1)*.55; rgb = mistura(rgb.astype(np.float32), np.ones_like(rgb)*hexa('#d3c3a0'), bei.astype(np.float32)); grava(rgb, str(IMG/'encarte.webp'), np.clip(nd.gaussian_filter(np.clip(dist+.5, 0, 1).astype(np.float32), .5), 0, 1), 92)
    # a madeira do caixote, para repetir de lado
    R = Pilha(720, 210, '#4a3018', 1, None, 12)
    for j in range(3): R.camada(ret(-20, j*70, 760, 65, 3), ('#bb8d50', '#b18347', '#c0935a')[j], 'madeira', b=4, alt=4)
    x = R.c; f = np.linspace(0, 1, 60, dtype=np.float32)[None, :, None]; x[:, -60:] = x[:, -60:]*(1-f)+x[:, :60][:, ::1]*f*1.; guarda(R, 'caixote.webp', 82, False)
    R = Pilha(40, 210, '#4a3018', 1, None, 13); R.camada(ret(2, -4, 36, 220, 3), '#a2743a', 'madeira', b=4, alt=5, veio=90); R.camada(''.join(el(20, 34+j*70, 4) for j in range(3)), '#cfd2d6', 'metal', b=3, alt=1); guarda(R, 'sarrafo.webp', 84, False)
def capinha(n, cor, des, tam=180, pasta=''):
    """Um compacto quadrado, com o vinil aparecendo de lado."""
    R = Pilha(tam, tam, '#fff', 1.6, (-60, -60, 128, 128), n, True); disco(R, 20, 0, 44, (AMA, VM, TEAL, ROSA)[n % 4]); R.camada(ret(-56, -52, 104, 104, 1), cor, 'liso', b=2, alt=4); p = lambda m, c: R.camada(m, c, 'liso', b=1.3, alt=1.2); des(p, R); gasto(R, -56, -52, 104, 104, n+40, .35, anel_=False); return R
def q_(x, y): return x-4, y     # o centro da capinha é (-4, 0)
def mesa():
    def d_oficina(p, R): [p(ret(-46, 30-h, 14, h, 1) if 0 else ret(-46+i*18, 34-h, 13, h, 1), c) for i, (h, c) in enumerate(((26, CRE), (48, AMA), (36, CRE), (62, AMA), (44, CRE)))]; p(ret(-50, 36, 94, 6), PR)
    def d_revisao(p, R): p(arc(-4, 2, 30, -50, 220, 9), PR); p(Z([(2, -44), (26, -26), (0, -12)]), VM); p(el(-4, 2, 8), PR)
    def d_diario(p, R): p(Z([(-44, -36), (-6, -28), (-6, 40), (-44, 32)])+Z([(36, -36), (-2, -28), (-2, 40), (36, 32)]), CRE); R.tinta(''.join(tr([(-38, -24+i*11), (-13, -19+i*11)], 3, c=AZ)+tr([(30, -24+i*11), (5, -19+i*11)], 3, c=AZ) for i in range(5)))
    def d_conquistas(p, R): p(estrela(-4, 0, 42, 20, 8), AMA); p(el(-4, 0, 17), VM)
    def d_diagnostico(p, R): p(ret(-30, -44, 52, 88, 2), CRE); p(Z([(-22, -36), (16, -46), (16, 52), (-22, 42)]), LAR); p(el(7, 4, 4.5), PR)
    def d_certificado(p, R): p(ret(-44, -34, 80, 54, 1), CRE); R.tinta(''.join(ret(-36, -26+i*10, (64, 48, 56)[i], 4, 0, AZ) for i in range(3))); p(Z([(6, 16), (16, 16), (16, 44), (8, 36), (0, 44), (0, 16)]), VM); p(el(8, 12, 13), AMA)
    def d_vitrola(p, R): p(ret(-50, -30, 92, 66, 4), LAR); disco(R, -12, 2, 27, VM); p(tr([(32, -20, 1), (32, 8, 1), (12, 18, 1)], 4.5), CRE); p(el(32, -20, 7), CRE)
    for i, (nome, cor, des) in enumerate((('oficina', TEAL, d_oficina), ('revisao', CRE, d_revisao), ('diario', VM, d_diario), ('conquistas', AZ, d_conquistas), ('diagnostico', AZ, d_diagnostico), ('certificado', TEAL, d_certificado), ('vitrola', CRE, d_vitrola))): guarda(capinha(i, cor, des), f'mesa/{nome}.webp', 86)
def selos():
    """Selos de disco: o rótulo redondo do meio, com um desenho por conquista."""
    def um(nome, n, c1, c2, des):
        R = Pilha(150, 150, '#fff', 1.8, (-60, -60, 120, 120), n, True); R.camada(el(0, 0, 56), '#1b1a1e', 'liso', alt=4, b=3, arte=''.join(anel(0, 0, q, '#35333b', 1) for q in (47, 50, 53))); R.camada(el(0, 0, 44), c1, 'liso', alt=0, b=2, sombra=0, arte=f'<path d="M-44 8A44 44 0 0 0 44 8Z" fill="{c2}"/>'); p = lambda m, c=PR: R.camada(m, c, 'liso', b=1.2, alt=1.2); des(p); R.camada(el(0, 0, 3.2), '#1b1a1e', 'liso', alt=0, b=.5, sombra=0); guarda(R, f'selos/{nome}.webp', 88)
    num = lambda t: (lambda p: p(letras(t, 0, -12, 15, '#000', 'middle'), CRE))
    um('primeira', 0, TEAL, CRE, lambda p: (p(Z([(-10, -32), (14, -18), (-10, -4)]), AMA), p(ret(-20, 18, 40, 5), VM)))
    for k, (a, b) in enumerate(((VM, CRE), (AZ, AMA), (TEAL, ROSA), (PR, LAR)), 1): um(f'ato-{k}', k, a, b, lambda p, k=k: (p(letras('ABCD'[k-1], 0, -12, 19, '#000', 'middle'), CRE), p(''.join(ret(-17+i*10-(k-1)*0, 18, 6, 12) for i in range(k)), PR)))
    um('cacador', 5, AMA, CRE, lambda p: (p(anel(-5, -18, 11, '#000', 5), PR), p(tr([(4, -9, 1), (16, 2, 1)], 6), PR), p(ret(-22, 20, 44, 5), VM)))
    um('provas', 6, PR, CRE, lambda p: (p(tr([(-12, -30, 1), (-24, -18, 1), (-12, -6, 1)], 5)+tr([(12, -30, 1), (24, -18, 1), (12, -6, 1)], 5), AMA), p(ret(-18, 20, 36, 5), VM)))
    um('transferir', 7, LAR, CRE, lambda p: (p(ret(-26, -30, 18, 24, 1), CRE), p(Z([(-4, -22), (8, -22), (8, -30), (26, -18), (8, -6), (8, -14), (-4, -14)]), PR), p(ret(-18, 20, 36, 5), AZ)))
    um('calibrado', 8, ROSA, CRE, lambda p: (p(arc(0, -6, 22, 190, 350, 5), PR), p(tr([(0, -6, 1), (11, -22, 1)], 4), VM), p(ret(-18, 20, 36, 5), AZ)))
    um('revisao', 9, CRE, TEAL, lambda p: (p(arc(0, -16, 13, -40, 220, 5), PR), p(Z([(2, -38), (16, -28), (2, -20)]), VM), p(ret(-18, 20, 36, 5), CRE)))
    um('sequencia', 10, AZ, CRE, lambda p: (p(''.join(ret(-25+i*18, -8-h, 13, h, 1) for i, h in enumerate((10, 17, 25))), AMA), p(ret(-18, 20, 36, 5), VM)))
    um('projeto', 11, VM, AMA, lambda p: (p(ret(-25, -32, 50, 26, 1), CRE), p(''.join(ret(-21+i*14.5, -28, 12, 18, 1) for i in range(3)), TEAL), p(ret(-18, 20, 36, 5), PR)))
    um('oficina', 12, TEAL, AMA, lambda p: (p(tr([(-20, -28, 1), (20, -28, 1)], 4)+tr([(-20, -18, 1), (20, -18, 1)], 4)+tr([(-20, -8, 1), (20, -8, 1)], 4), CRE), p(el(-8, -28, 5)+el(10, -18, 5)+el(-2, -8, 5), VM), p(ret(-18, 20, 36, 5), PR)))
def logo():
    a = largura('Magpie', 104); R = Pilha(round(a+largura('.rec', 104))+16, 190, '#fff', 1, None, 4, True); m = letras('Magpie', 8, 130, 104, PR)+letras('.rec', 8+a, 130, 104, VM); R.tinta(m); r, al = R.fim(); ru = ruido(al.shape, 5, 8); al = al*np.clip((ru-.17)*9, 0, 1); grava(r, str(IMG/'logo.webp'), al, 90)
def marcas():
    R = Pilha(200, 200, AMA, 2.56, None, 3); R.camada(ret(-9, -9, 220, 220), AMA, 'liso', alt=0, b=1, sombra=0, arte=el(104, 106, 78, None, VM)); cola(R, lambda S: pega(S, -8, 318, .86), -150, -20, 500, 360, 6, 6, 4); a, _ = R.fim()
    for n, t in (('icone-512', 512), ('icone-192', 192), ('apple-touch-icon', 180), ('favicon-32', 32)): Image.fromarray((a*255+.5).astype(np.uint8)).resize((t, t), Image.LANCZOS).save(IMG/f'{n}.png', optimize=True)
def og():
    R = Pilha(1200, 630, PR, 1, None, 3); _parede(R, 1200, 630, 158, .5, -30, -40); disco(R, 1050, 290, 196, TEAL); R.camada(ret(660, 40, 470, 490, 2), AMA, 'liso', alt=10, b=3, arte=el(896, 310, 180, None, VM)); titulo(R, 'LADO B', 690, 118, 412, PR, 0, 62); gasto(R, 660, 40, 470, 490, 77, 1.1); caixote(R, -40, 546, 1300, 130, 6); cola(R, lambda S: pega(S, 920, 545, .82), 520, 240, 620, 316, 6, 8, 3)
    R.camada(ret(40, 70, 560, 390, 1), CRE, 'liso', alt=9, b=2); R.camada(ret(40, 70, 560, 16), VM, 'liso', alt=0, b=1, sombra=0); R.tinta(letras('Magpie', 70, 176, 50, PR)+letras('.rec', 70, 246, 50, VM)+letras('Sistemas de', 70, 306, 23, PR)+letras('recomendação', 70, 342, 23, PR)+letras('12 mundos, grátis', 70, 396, 15, PR)+letras('yucavalcante.com/magpie-rec', 70, 430, 11.5, '#0f5c64')); Image.fromarray((R.fim()[0]*255+.5).astype(np.uint8)).save(IMG/'og.jpg', quality=88, optimize=True)
TUDO = dict(loja=loja, loja_cel=loja_cel, bichos=bichos, retratos=retratos, posteres=posteres, texturas=texturas, mesa=mesa, selos=selos, logo=logo, marcas=marcas, og=og)
def _faz(t): TUDO[t]()
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: list(ex.map(_faz, sys.argv[1:] or list(TUDO)))
