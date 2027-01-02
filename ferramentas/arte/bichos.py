"""Os bichos e os objetos das capas: fotos recortadas de papel, com retícula de impressão e beirada branca."""
import pathlib, functools
from pilha import *
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
PR, CRE, VM, AMA, TEAL, AZ, ROSA, LAR, BR = '#17151a', '#f4e6c8', '#c8321f', '#f2b62c', '#14808a', '#2a3f8f', '#e77f7a', '#ea6a24', '#fffaf0'
F800 = pathlib.Path(__file__).resolve().parent/'fontes/Unbounded-800.ttf'
@functools.cache
def _f(): f = TTFont(F800); return f, f.getGlyphSet(), f.getBestCmap(), f['hmtx'], f['OS/2'].sCapHeight
def largura(t, h): _, _, cm, hm, cap = _f(); return sum(hm[cm[ord(q)]][0] for q in t)*h/cap
def letras(t, x, y, h, c=PR, a='start', esp=0):
    """Linha em Unbounded; h = altura da maiúscula; y = linha de base."""
    _, gs, cm, hm, cap = _f(); e = h/cap; X = 0; s = ''
    for q in t:
        n = cm[ord(q)]; p = SVGPathPen(gs); gs[n].draw(p); s += f'<path d="{p.getCommands()}" transform="translate({X/e:.1f} 0)"/>'; X += hm[n][0]*e+esp
    x -= {'start': 0, 'middle': (X-esp)/2, 'end': X-esp}[a]; return f'<g fill="{c}" transform="translate({x:.1f} {y:.1f}) scale({e:.5f} {-e:.5f})">{s}</g>'
def titulo(R, t, x, y, w, cor=CRE, r=0, seed=1, f=1.):
    """Título grosso da capa, na largura w, com a tinta falhada de impressão velha. Devolve a altura da maiúscula."""
    h = w/largura(t, 1); m = R._r(g(letras(t, 0, 0, h, '#000'), x, y, 1, r))[..., 3]; fa = ruido(m.shape, 3.2*R.k, 70+seed, 3); gr = ruido(m.shape, 46*R.k, 90+seed, 2)
    m = m*np.clip((fa-.16-.20*f*(gr > .56)*(gr-.5)*4)*14, 0, 1); R.c = mistura(R.c, np.ones_like(R.c)*hexa(cor), m); return h
def _ponto(sh, k, cel=5.2):
    yy, xx = np.mgrid[0:sh[0], 0:sh[1]].astype(np.float32); t = math.radians(35); u, v = xx*math.cos(t)+yy*math.sin(t), -xx*math.sin(t)+yy*math.cos(t); return (np.cos(2*math.pi*u/(cel*k))+np.cos(2*math.pi*v/(cel*k)))/4+.5
def chapado(R, m, cor, arte='', s=6., cont=None, sombra=True):
    """Tinta chapada: a cor, uma segunda tinta do lado da sombra e uma faixa de retícula entre as duas. Nada de volume."""
    k = R.k; r = R._r(m)[..., 3]; c = hexa(cor); lum = float(c@np.array([.3, .59, .11], np.float32)); q = np.ones_like(R.c)*c
    if cont: e_ = np.clip(cont[1]*k+.5-nd.distance_transform_edt(r < .5), 0, 1); R.c = mistura(R.c, np.ones_like(R.c)*hexa(cont[0]), e_); R.A = np.maximum(R.A, e_)
    if arte: z = R._r(arte); q = mistura(q, z[..., :3], z[..., 3])
    if sombra and s > 2.5:
        d1 = nd.shift(r, (-s*.75*k, -s*.6*k), order=1); d2 = nd.shift(r, (-s*1.9*k, -s*1.5*k), order=1); esc = np.clip(1-d1, 0, 1); fx = np.clip(1-d2, 0, 1)*np.clip((_ponto(r.shape, k)-.46)*5*k, 0, 1)
        t = np.maximum(esc, fx); q = mistura(q, q*np.array([.66, .66, .76], np.float32) if lum > .2 else q+np.array([.13, .14, .22], np.float32), t)
    R.c = mistura(R.c, q.astype(np.float32), r); R.A = np.maximum(R.A, r)
def Cx(R, x, y, e, r=0): return lambda m, cor, mat='', arte='', b=10, alt=1, sombra=1, cont=None, sb=None, **k: chapado(R, g(m, x, y, e, r), cor, g(arte, x, y, e, r) if arte else '', min(9, b*.32 if sb is None else sb)*e, (cont[0], cont[1]*e) if cont else None, bool(sombra))
def cola(R, fn, x0, y0, w, h, borda=5, alt=7, seed=1, cor=BR):
    """Desenha a figura à parte, falha a tinta, recorta com beirada branca e cola na folha. (x0,y0,w,h) na escala da folha."""
    S = Pilha(w, h, '#fff', R.k, (x0, y0, w, h), seed, True); fn(S); f, a = S.fim(); idx = nd.distance_transform_edt(a < .5, return_indices=True); ed = np.clip(borda*R.k+.5-nd.gaussian_filter(idx[0], 1.2*R.k), 0, 1)
    f = f[tuple(idx[1])]*a[..., None]+np.ones_like(f)*hexa(cor)*(1-a[..., None]) if False else f[tuple(idx[1])]; fa = ruido(a.shape, 2.6*R.k, seed+50, 2); gr = ruido(a.shape, 40*R.k, seed+51, 2); f = mistura(f, np.ones_like(f)*hexa(cor), np.clip((fa-.90+.12*(gr-.5))*16, 0, .55).astype(np.float32))
    m = ed; sh = nd.shift(nd.gaussian_filter(m, alt*.5*R.k), (alt*.8*R.k, alt*.5*R.k), order=1)*.42
    H, W = a.shape; X, Y = round((x0-R.vb[0])*R.k), round((y0-R.vb[1])*R.k); xa, ya = max(0, X), max(0, Y); xb, yb = min(R.W, X+W), min(R.H, Y+H); J = (slice(ya, yb), slice(xa, xb)); I = (slice(ya-Y, yb-Y), slice(xa-X, xb-X))
    c = R.c[J]*(1-sh[I]*(1-m[I]))[..., None]; c = mistura(c, np.ones_like(c)*hexa(cor), m[I]); R.c[J] = mistura(c, f[I], a[I]); R.A[J] = np.maximum(R.A[J], m[I]); return R
def pega(R, x, y, e=1., humor='normal'):
    """Magpie: pega-rabuda (Pica pica) de perfil para a direita, pés em y=0. Cauda escalonada, asa dobrada azul, escápula e barriga brancas."""
    c = Cx(R, x, y, e); N = '#1d1b22'; V = (-80, -152); A = -161
    # cauda: um leque fechado; as penas do meio são as mais longas, e as de fora encurtam em degraus
    pena = lambda l, u, v: Z([(0,u),(l-20,u),(l,(u+v)/2),(l-12,v),(0,v)])
    for l, u, v, cor in ((196,8,24,N),(238,2,18,'#22306e'),(282,-5,11,'#0f5f6b'),(322,-12,4,'#22306e'),(352,-20,-3,'#14707a')): c(g(pena(l, -v, -u), *V, 1, A), cor, sb=0, arte=g(tr([(26,-(u+v)/2),(l-16,-(u+v)/2)], 2, c=PR), *V, 1, A))
    c(g(Z([(-20,-26),(92,-24),(66,-8),(84,4),(54,12),(64,26),(-20,30)]), *V, 1, A), N, sb=0)
    # pernas
    for dx in (-34, 30):
        c(tr([(dx-2,-74),(dx+6,-38),(dx,-4)], 8)+''.join(tr([(dx,-4),(dx+u,0)], 6) for u in (28,17,-18)), N, sb=0); c(Z([(dx-26,-108),(dx+30,-108),(dx+12,-58),(dx-4,-54)]), N, sb=0)
    # corpo preto de uma peça só: cabeça, peito, dorso e a base da cauda por baixo
    c(F([(150,-300,1),(122,-324),(84,-322),(54,-296),(40,-262),(-14,-224),(-78,-186),(-112,-158,1),(-96,-122,1),(-34,-92),(60,-98),(118,-136),(146,-186),(150,-236),(156,-256,1)], '#000'), N, sb=5)
    c(F([(112,-150,1),(74,-142),(38,-152),(-10,-140),(-70,-124,1),(-40,-84),(16,-70),(68,-80),(104,-112)], '#000'), '#fbf4e6', sb=6)
    # bico forte, as duas metades presas na cabeça
    if humor == 'feliz': c(F([(138,-282,1),(202,-272,1),(182,-246),(138,-252,1)], '#000'), '#b3261e', sb=0); c(F([(138,-260,1),(174,-254),(208,-240,1),(174,-240),(138,-250,1)], '#000'), '#3b3844', sb=0); c(F([(136,-294,1),(182,-294),(210,-287),(228,-274,1),(192,-274),(136,-274,1)], '#000'), '#3b3844', sb=3)
    else: c(F([(136,-270,1),(210,-262,1),(180,-254),(136,-254,1)], '#000'), '#2c2933', sb=0); c(F([(136,-291,1),(184,-287),(213,-277),(228,-260,1),(198,-264),(136,-268,1)], '#000'), '#3b3844', sb=3)
    c(el(120,-274,27,34), N, sb=0)
    # asa longa e dobrada; a mancha branca do ombro por cima
    c(F([(78,-178),(60,-206),(6,-206),(-62,-180),(-178,-140,1),(-92,-126),(-6,-122),(54,-136)], '#000'), '#22306e', sb=5, arte=F([(66,-162),(10,-160),(-60,-152),(-150,-138,1),(-92,-126),(-6,-120),(54,-134)], '#14707a')+''.join(tr(p, 2.6, c=CRE) for p in ([(40,-160),(-30,-156),(-138,-141)], [(46,-148),(-10,-142),(-96,-134)], [(30,-176),(-40,-168),(-96,-154)])))
    c(F([(66,-214,1),(30,-226),(-12,-214),(-54,-186,1),(-6,-188),(42,-184),(76,-188,1)], '#000'), '#fbf4e6', sb=4)
    if humor in ('pisca', 'feliz'): c(tr([(102,-278),(116,-290),(130,-278)] if humor == 'feliz' else [(102,-282),(116,-276),(130,-282)], 5.5), CRE, sb=0); return R
    c(el(116,-282,13), CRE, sb=0); c(el(118,-282,8.5), PR, sb=0); c(el(121,-286,2.8), CRE, sb=0)
    if humor == 'preocupa': c(tr([(96,-296),(110,-306),(128,-307)], 5), CRE, sb=0)
    return R
def disco(R, x, y, r_, cor=VM, furo=True):
    """Disco de vinil impresso: sulcos finos e dois leques de luz chapados."""
    c = lambda m, q: R.tinta(m.replace('#000', q)); R.camada(el(x, y, r_), '#1b1a1e', 'liso', alt=4, b=1)
    c(''.join(anel(x, y, q, '#3a3742' if i % 4 else '#0b0a0d', r_*.008) for i, q in enumerate(np.arange(r_*.44, r_*.97, max(2.6, r_*.034)))), PR)
    lq = lambda a, w, r1: f'<path d="M{x} {y}L{x+r1*math.cos(a-w):.1f} {y+r1*math.sin(a-w):.1f}A{r1} {r1} 0 0 1 {x+r1*math.cos(a+w):.1f} {y+r1*math.sin(a+w):.1f}Z" fill="#f4e6c8" opacity=".20"/>'
    c(''.join(lq(a, .17, r_*.96)+lq(a+.02, .07, r_*.96) for a in (-.75, -.75+math.pi)), PR); c(el(x, y, r_*.36, None, cor)+anel(x, y, r_*.30, CRE, r_*.022)+el(x, y, r_*.05 if furo else .1, None, CRE), PR)
def gasto(R, x, y, w, h, seed=1, f=1., anel_=True, rot=0):
    """Marcas de uso: anel do disco, cantos brancos, riscos e vincos."""
    r = random.Random(seed); s = ''
    for _ in range(int(46*f)): a, b = x+r.random()*w, y+r.random()*h; s += f'<path d="M{a:.1f} {b:.1f}l{r.uniform(-16,16):.1f} {r.uniform(-3,3):.1f}" stroke="{BR}" stroke-width="{r.uniform(.5,1.3):.2f}" opacity=".5"/>'
    # desgaste: a beirada perde tinta em lascas irregulares, mais fundas nos cantos
    lasca = lambda A, B, n, f0: '<path fill="#e6dac3" d="M'+'L'.join(f'{a:.1f} {b:.1f}' for a, b in [A]+[(A[0]+(B[0]-A[0])*(i+.5)/n+n_[0]*q_, A[1]+(B[1]-A[1])*(i+.5)/n+n_[1]*q_) for i in range(n) for q_ in (f0*math.sin(math.pi*(i+.5)/n)*r.uniform(.25, 1.),)]+[B])+'Z"/>'
    ql = min(w, h)/300
    for (X0, Y0), (X1, Y1), n_ in (((x,y),(x+w,y),(0,1)), ((x,y+h),(x+w,y+h),(0,-1)), ((x,y),(x,y+h),(1,0)), ((x+w,y),(x+w,y+h),(-1,0))):
        L_ = math.hypot(X1-X0, Y1-Y0)
        for _ in range(max(2, int(7*f))): u = r.random()*.9; du = r.uniform(.03, .10); s += lasca((X0+(X1-X0)*u, Y0+(Y1-Y0)*u), (X0+(X1-X0)*(u+du), Y0+(Y1-Y0)*(u+du)), 9, r.uniform(1.5, 4)*max(.45, ql))
    for a, b, sx, sy in ((x,y,1,1),(x+w,y,-1,1),(x,y+h,1,-1),(x+w,y+h,-1,-1)):
        R_ = r.uniform(7, 15)*max(.4, ql); q = [(a+sx*R_*math.cos(t_)*k_, b+sy*R_*math.sin(t_)*k_) for t_ in np.linspace(0, math.pi/2, 9) for k_ in (r.uniform(.55, 1.),)]; s += '<path fill="#e6dac3" d="M'+'L'.join(f'{u:.1f} {v:.1f}' for u, v in [(a, b)]+q)+'Z"/>'
    R.tinta(f'<clipPath id="gt{seed}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'+g(f'<g clip-path="url(#gt{seed})">{s}</g>', 0, 0))
    if anel_: q = min(w, h)*.46; R.tinta(''.join(arc(x+w/2, y+h/2, q+k, a0, a1, 1.6, BR) for k, a0, a1 in ((0,-70,40),(3,-60,10),(0,110,230),(-3,130,200))), .30)
def capa_(R, x, y, l, k, seed=1, alt=5, borda=True):
    """Capa abstrata, quadrada, lado l; k escolhe o desenho e as três cores."""
    PAL = [(VM,CRE,PR),(TEAL,AMA,CRE),(AMA,VM,PR),(AZ,ROSA,CRE),(CRE,TEAL,VM),(ROSA,AZ,CRE),(LAR,CRE,TEAL),(PR,AMA,VM)][k % 8]; a, b, c = PAL; q = l/100; m = ''
    t = k % 9
    if t == 0: m = el(50,54,34,c=b)+el(50,54,22,c=a)+el(50,54,10,c=c)
    if t == 1: m = ''.join(ret(0, i*20, 100, 10, 0, b) for i in range(5))+el(68,34,20,c=c)
    if t == 2: m = ''.join(f'<path d="M0 100A{100-i*18} {100-i*18} 0 0 1 {100-i*18} {i*18*0+0+100-(100-i*18)}V100Z" fill="{[b,a,c,a,b][i]}"/>' for i in range(5))
    if t == 3: m = f'<path d="M0 0H100L0 100Z" fill="{b}"/>'+ret(30,30,40,40,0,c)
    if t == 4: m = ''.join(tr([(x_,20+i*16) if j % 2 else (x_,30+i*16) for j, x_ in enumerate(range(-10,121,20))], 6, c=[b,c][i % 2]) for i in range(5))
    if t == 5: m = ''.join(el(20+i*30, 20+j*30, 11, None, [b,c][(i+j) % 2]) for i in range(3) for j in range(3))
    if t == 6: m = f'<path d="M50 6L94 94H6Z" fill="{b}"/>'+el(50,62,17,c=c)
    if t == 7: m = ''.join(ret(10+i*17, 90-h_, 11, h_, 0, [b,c][i % 2]) for i, h_ in enumerate((30,62,44,74,52)))
    if t == 8: m = f'<path d="M0 50A50 50 0 0 1 100 50Z" fill="{b}"/><path d="M0 50A50 50 0 0 0 100 50Z" fill="{c}"/>'
    R.camada(ret(x, y, l, l, 1), a, 'liso', alt=alt, b=2, arte=f'<clipPath id="c{seed}"><rect width="100" height="100"/></clipPath>'+g(f'<g clip-path="url(#c{seed})">{m}</g>', x, y, q)); gasto(R, x, y, l, l, seed, .7)
def caixote(R, x, y, w, h, seed=1, cor='#b98a4e', n=26, alto=34):
    """Caixa de madeira com as bordas dos discos à mostra. y = tampo da frente."""
    r = random.Random(seed); R.camada(ret(x+6, y-alto-14, w-12, alto+30, 3), '#4a3018', 'madeira', b=3, alt=3); i = x+14
    while i < x+w-20: q = r.uniform(5, 11); R.camada(ret(i, y-alto+r.uniform(-9,9), q, alto+30, 1), r.choice((VM,CRE,AMA,TEAL,AZ,ROSA,LAR,PR,'#8a8f99')), 'liso', alt=1.6, b=1.4); i += q+r.uniform(.5,1.6)
    e = h/3; R.camada(ret(x, y-9, w, 14, 2), '#dcb277', 'madeira', b=2, alt=2)
    for j in range(3): R.camada(ret(x, y+j*e, w, e-5, 3), cor, 'madeira', b=4, alt=4)
    for a in (x, x+w-26): R.camada(ret(a, y-6, 26, h+8, 3), '#a2743a', 'madeira', b=4, alt=4, veio=90); R.camada(''.join(el(a+13, y+e*(j+.42), 3.4) for j in range(3)), '#cfd2d6', 'metal', b=3, alt=1)
def texugo(R, x, y, e=1.):
    """Vera Vinil: texugo (Meles meles) de frente, atrás do disco. Altura 400, base 0. Braços pretos inteiros, orelha de ponta branca."""
    c = Cx(R, x, y, e); CZ, P_ = '#8d8c93', '#1d1b22'
    c(F([(-70,-232,1),(-118,-170),(-134,-70),(-122,4,1),(122,4,1),(134,-70),(118,-170),(70,-232,1)], '#000'), CZ, sb=8, arte=''.join(tr([(sg*(118-i*5),-24-i*30,1),(sg*(104-i*5),-10-i*30,1)], 3.4, c='#5c5b63') for i in range(6) for sg in (-1,1)))
    c(Z([(-54,-226),(54,-226),(80,-120),(84,4),(-84,4),(-80,-120)]), P_, sb=0)
    c(Z([(-64,-166),(64,-166),(94,4),(-94,4)]), VM, sb=0); c(tr([(-56,-164,1),(-66,-224,1)], 12, ponta='butt')+tr([(56,-164,1),(66,-224,1)], 12, ponta='butt'), VM, sb=0)
    for sg in (-1, 1): c(el(sg*72,-368,23), '#fbf4e6', sb=0); c(f'<clipPath id="o{sg}"><rect x="{sg*72-30}" y="-372" width="60" height="40"/></clipPath><circle cx="{sg*72}" cy="-368" r="23.5" clip-path="url(#o{sg})"/>', P_, sb=0)
    c(F([(-90,-326),(-66,-378),(0,-394),(66,-378),(90,-326),(62,-262),(34,-212),(0,-196),(-34,-212),(-62,-262)], '#000'), '#fbf4e6', sb=7)
    for sg in (-1, 1): c(F(P([(20,-392,1),(56,-383,1),(70,-334),(50,-278),(30,-232,1),(16,-236,1),(18,-300)], sg), '#000'), P_, sb=0)
    c(F([(-24,-238),(0,-246),(24,-238),(12,-216),(0,-209),(-12,-216)], '#000'), P_, sb=0); c(tr([(0,-212),(0,-203)], 4)+tr([(-20,-208),(-9,-201),(0,-205),(9,-201),(20,-208)], 4.2), P_, sb=0)
    for sg in (-1, 1): c(el(sg*41,-312,13), CRE, sb=0); c(el(sg*40,-311,8.5), PR, sb=0); c(el(sg*40+3,-315,2.8), CRE, sb=0)
    c(tr([(-18,-312),(0,-318),(18,-312)], 5)+anel(-41,-312,23,'#000',5.5)+anel(41,-312,23,'#000',5.5), AMA, sb=0); return R
def texugo_maos(R, x, y, e=1.):
    c = Cx(R, x, y, e); disco(R, x, y-86*e, 92*e, AMA)
    for sg in (-1, 1):
        c(F(P([(70,-222,1),(104,-214),(136,-160),(150,-104),(128,-62),(84,-50),(62,-62),(62,-88),(84,-98),(98,-118),(84,-160)], sg), '#000'), '#1d1b22', sb=6, cont=(CRE, 2))
        c(''.join(Z([(sg*70,-91+j*11),(sg*70,-82+j*11),(sg*46,-85+j*10)]) for j in range(4)), CRE, sb=0)
    return R
def sapo(R, x, y, e=1., cor='#6f9e3c', cor2='#e9e3b0', inst='guitarra'):
    """Sapo de frente, sentado. Altura 230, base 0."""
    c = Cx(R, x, y, e); esc = '#3f6420' if cor.startswith('#6') else '#7a3d16' if cor.startswith('#c') else '#1d5257'
    for sg in (-1, 1): c(F(P([(34,-58),(84,-78),(118,-50),(112,-18),(70,-6),(36,-14)], sg), '#000'), cor, b=22); c(''.join(F(tubo([(sg*66,-8),(sg*(66+u*.6),-7),(sg*(66+u),3)], 7, 5.5), '#000')+el(sg*(66+u),2,7.5,5.5) for u in (-28,-4,22,44)), cor, b=5)
    c(F([(-50,-150),(-70,-90),(-62,-24),(0,-8),(62,-24),(70,-90),(50,-150)], '#000'), cor, b=34); c(F([(-34,-140),(-46,-80),(-36,-26),(0,-16),(36,-26),(46,-80),(34,-140)], '#000'), cor2, b=22, alt=0, sombra=0)
    for sg in (-1, 1): c(el(sg*48,-212,27,26), cor, b=16)
    c(F([(-92,-166),(-72,-206),(0,-218),(72,-206),(92,-166),(70,-134),(0,-122),(-70,-134)], '#000'), cor, b=34, arte=''.join(el(a, b, q, q*.7, esc) for a, b, q in ((-14,-206,8),(12,-200,6),(0,-190,5),(-70,-176,6),(72,-178,6)))); c(F([(-86,-160),(0,-146),(86,-160),(66,-136),(0,-126),(-66,-136)], '#000'), cor2, b=12, alt=0, sombra=0)
    c(tr([(-82,-166),(-40,-150),(0,-146),(40,-150),(82,-166)], 4.6), '#1c1a14', 'liso', b=2, alt=0, sombra=0); c(el(-7,-178,2.6)+el(7,-178,2.6), '#1c1a14', 'liso', b=1, alt=0, sombra=0)
    for sg in (-1, 1): c(el(sg*48,-214,18.500), '#f4cf52', b=8, alt=0, sombra=0, cont=('#1c1a14',2)); c(el(sg*48,-213,11.500,8), '#121008', 'liso', b=4, alt=0, sombra=0); c(el(sg*48-5,-217,3.6), '#ffffff', 'liso', b=1, alt=0, sombra=0)
    mao = lambda a, b: c(el(a,b,11,10)+''.join(F(tubo([(a,b),(a+u,b-8),(a+u*1.5,b-13+abs(u)*.25)], 4.6, 4), '#000')+el(a+u*1.5,b-13+abs(u)*.25,5.2) for u in (-9,0,9)), cor, b=5, alt=2)
    if inst == 'nada': return R
    if inst == 'guitarra':
        c(g(ret(20,-7,112,14,3), 8, -66, 1, -24), '#8a5a2c', 'madeira', b=4, alt=3, arte=g(''.join(ret(30+i*13,-7,2,14,0,'#d8c9a0') for i in range(8)), 8, -66, 1, -24)); c(g(F([(-54,-4),(-46,-34),(-18,-36),(0,-22),(20,-30),(38,-14),(36,12),(18,26),(0,20),(-18,34),(-46,30)], '#000'), 0, -62, 1, -24), VM, b=9, alt=4, arte=g(el(4,-1,11,11,PR)+ret(-34,-9,7,18,0,PR), 0, -62, 1, -24)); c(g(F([(128,-10,1),(152,-14,1),(156,8,1),(130,9,1)], '#000'), 8, -66, 1, -24), PR, b=4, alt=3); R.tinta(g(g(''.join(tr([(-30,-5+i*3.4),(132,-5+i*3.4)], .9, c='#f4e6c8') for i in range(4)), 8, -66, 1, -24), x, y, e))
        c(braco([(-60,-118),(-84,-88),(-34,-64)], 24, 18), cor, b=9, alt=2); mao(-30,-60); c(braco([(58,-122),(92,-116),(80,-98)], 24, 17), cor, b=9, alt=2); mao(80,-96)
    if inst == 'caixa':
        c(F([(-62,-60,1),(62,-60,1),(62,-10,1),(-62,-10,1)], '#000', n=2)+el(0,-10,62,14), AMA, b=8, alt=3, arte=''.join(tr([(-62+i*20.6,-56),(-52+i*20.6,-6),(-41.500+i*20.6,-56)], 3, c=PR) for i in range(6))); c(el(0,-60,66,17), CRE, b=5, alt=2, cont=(PR,2.4)); 
        for sg in (-1, 1): c(tr([(sg*86,-116),(sg*8,-68)], 6.5)+el(sg*8,-68,6,5), '#d6a868', b=3, alt=3); c(braco([(sg*58,-122),(sg*94,-124),(sg*84,-112)], 24, 17), cor, b=9, alt=2); mao(sg*82,-112)
    if inst == 'voz':
        c(tr([(0,-96),(0,-4)], 6), '#b9bec6', 'cromo', b=3, alt=3); c(el(0,0,34,8), '#6b6e76', 'metal', b=5, alt=2); c(el(0,-108,13,17), '#cfd3da', 'metal', b=9, alt=4, arte=''.join(tr([(-14,-122+i*6),(14,-122+i*6)], 1.2, c='#555964') for i in range(6)), cont=(PR,1.6))
        for sg in (-1, 1): c(braco([(sg*56,-120),(sg*82,-84),(sg*20,-74)], 24, 17), cor, b=9, alt=2); mao(sg*14,-72)
    return R
def ic(R, n, S=60):
    """Doze capinhas quadradas, 120 x 120, origem no centro."""
    F_ = [VM, AMA, TEAL, AZ, PR, LAR, ROSA, TEAL, VM, AMA, AZ, PR][n-1]; c = Cx(R, 0, 0, 1); f = lambda m, cor: c(m, cor, 'liso', b=1.4, alt=1.2)
    R.camada(ret(-56,-56,112,112,1), F_, 'liso', b=2, alt=3, arte={1: ret(-56,20,112,36,0,PR), 2: '', 3: ret(-56,-56,40,112,0,CRE), 4: el(0,0,50,50,ROSA), 5: '', 6: ret(-56,-56,112,30,0,CRE), 7: f'<path d="M-56 56L56 -56V56Z" fill="{AZ}"/>', 8: el(0,-14,40,40,AMA), 9: '', 10: ret(0,-56,56,112,0,CRE), 11: el(0,0,48,48,TEAL), 12: ''.join(f'<path d="M0 0L{90*math.cos(a):.0f} {90*math.sin(a):.0f}L{90*math.cos(a+.26):.0f} {90*math.sin(a+.26):.0f}Z" fill="{VM}"/>' for a in np.arange(0, 6.28, .524))}[n])
    if n == 1: f(F([(-34,20),(-30,-8),(0,-22),(30,-8),(34,20)], '#000')+ret(-40,18,80,8,2), AMA); f(el(0,-26,6), CRE); f(tr([(-40,-34),(-32,-26)], 5)+tr([(40,-34),(32,-26)], 5)+tr([(0,-46),(0,-38)], 5), CRE)
    if n == 2: f(el(-17,0,30), VM); f(el(17,0,30), TEAL); f(F([(0,-25),(13,0),(0,25),(-13,0)], '#000'), CRE)
    if n == 3: disco(R, 20, 0, 34, VM); f(Z([(-44,-38),(8,-38),(8,40),(-44,40)]), BR); R.tinta(''.join(tr([(-36,-24+i*12),(0 if i % 3 else -12,-24+i*12)], 4, c=PR) for i in range(6)))
    if n == 4:
        for sg, cor in ((-1, CRE), (1, AMA)): f(el(sg*20,-14,14)+F(P([(-2,32),(2,8),(20,4),(38,8),(42,32)], sg), '#000'), cor)
        f(tr([(-8,-34),(0,-40),(8,-34)], 5), VM)
    if n == 5:
        for i in range(4):
            for j in range(4):
                if (i, j) in ((1,0),(3,1),(0,2),(2,3),(2,1)): R.tinta(ret(-42+i*22,-42+j*22,18,18,2,'none',f'stroke="{CRE}" stroke-width="2.4" stroke-dasharray="4 3"'))
                else: f(ret(-42+i*22,-42+j*22,18,18,2), (VM,AMA,TEAL)[(i*2+j) % 3])
    if n == 6:
        for i, (w, cor) in enumerate(((80,PR),(60,TEAL),(42,VM),(26,AMA))): f(ret(-42,-46+i*25,w,17,2), cor)
    if n == 7: f(ret(-24,-40,48,84,2), CRE); f(Z([(-16,-32),(20,-42),(20,50),(-16,42)]), VM); f(el(10,4,4.500), AMA); f(tr([(-46,-10),(-32,-4)], 5)+tr([(-48,12),(-34,12)], 5), PR)
    if n == 8:
        for x, h, cor in ((-24,66,VM),(22,82,AZ)): f(ret(x-15,44-h,30,h,1)+Z([(x-19,44-h),(x,28-h),(x+19,44-h)]), cor); R.tinta(''.join(ret(x-8+i*10,54-h+j*14,6,8,0,CRE) for i in range(2) for j in range(4)))
    if n == 9: f(''.join(arc(-34,0,r_,-(62 if r_ < 58 else 40),62 if r_ < 58 else 40,8) for r_ in (24,41,58,75)), CRE); f(el(-34,0,11), AMA)
    if n == 10:
        f(Z([(-44,34),(-32,-30),(-20,-30),(-8,34),(-18,34),(-21,18),(-31,18),(-34,34)]), PR); R.tinta(Z([(-29,6),(-26,-12),(-23,6)]).replace('#000', AMA)); f(f'<path fill-rule="evenodd" d="M12 -30H30A16 16 0 0 1 36 0A17 17 0 0 1 30 34H12ZM22 -20H28A6 6 0 0 1 28 -6H22ZM22 5H28A9 9 0 0 1 28 24H22Z"/>', VM)
    if n == 11: f(ret(-34,-19,68,38,19), CRE); f(el(15,0,14), VM); f(tr([(-22,0),(-15,8),(-4,-8)], 5), AZ)
    if n == 12: f(estrela(0,2,40,17), AMA); f(el(0,2,8), PR)
    gasto(R, -56, -56, 112, 112, n+40, .35); return R
def camundongo(R, x, y, e=1., fone=True):
    """Juca: camundongo de frente, sentado, de fone de ouvido. Altura 300, base 0. Marrom-acinzentado limpo."""
    c = Cx(R, x, y, e); P1, P2, CL, RS = '#7d6c60', '#94826f', '#f7ecd8', '#e9a396'
    c(tr([(50,-12),(118,-6),(152,-36),(146,-84),(172,-110)], 9), RS, sb=0)
    c(F([(-52,-128,1),(-82,-74),(-80,-18),(-52,0,1),(52,0,1),(80,-18),(82,-74),(52,-128,1)], '#000'), P1, sb=8)
    c(F([(-32,-124,1),(-48,-66),(-38,-8,1),(38,-8,1),(48,-66),(32,-124,1)], '#000'), CL, sb=0)
    for sg in (-1, 1): c(F(P([(14,2,1),(20,-14),(56,-18),(80,-4),(76,4,1)], sg), '#000'), RS, sb=0); c(''.join(tr([(sg*(56+i*9),-7,1),(sg*(58+i*9),2,1)], 2.4) for i in range(2)), '#a85f55', sb=0)
    for sg in (-1, 1): c(F(P([(36,-232,1),(50,-286),(96,-302),(124,-266),(106,-220),(64,-206,1)], sg), '#000'), P1, sb=5); c(F(P([(54,-238,1),(66,-274),(94,-282),(108,-258),(92,-230),(68,-224,1)], sg), '#000'), RS, sb=0)
    c(F([(-76,-204),(-58,-250),(0,-266),(58,-250),(76,-204),(46,-154),(18,-122),(0,-116),(-18,-122),(-46,-154)], '#000'), P2, sb=8)
    c(F([(-36,-158),(0,-180),(36,-158),(20,-124),(0,-116),(-20,-124)], '#000'), CL, sb=0)
    c(ret(-7,-122,6.4,13,1)+ret(.6,-122,6.4,13,1), BR, sb=0, cont=('#4b2d26',1.2)); c(F([(-22,-130,1),(0,-118),(22,-130,1),(12,-117),(0,-114),(-12,-117)], '#000'), '#4b2d26', sb=0); c(F([(-13,-148,1),(0,-152),(13,-148,1),(0,-130,1)], '#000'), '#c8463b', sb=0); c(tr([(0,-132),(0,-119)], 3), '#4b2d26', sb=0)
    for sg in (-1, 1): R.tinta(g(''.join(tr([(sg*26,-144+i*5),(sg*(62-i*4),-150+i*9)], 2, c='#3a2c26') for i in range(3)), x, y, e))
    for sg in (-1, 1): c(el(sg*33,-202,15), CRE, sb=0); c(el(sg*32,-201,10.5), PR, sb=0); c(el(sg*32+3.5,-206,3.4), CRE, sb=0)
    if fone:
        c(tr([(-80,-206),(-70,-264),(0,-294),(70,-264),(80,-206)], 13), PR, sb=0)
        for sg in (-1, 1): c(ret(sg*80-16,-226,32,56,11), VM, sb=4); c(ret(sg*87-6,-216,12,36,5), AMA, sb=0)
    for sg in (-1, 1): c(F(P([(50,-118,1),(76,-100),(72,-66),(34,-56,1),(30,-76,1),(50,-84)], sg), '#000'), P1, sb=3, cont=(CL,1.6)); c(F(P([(36,-80,1),(18,-78),(12,-66),(20,-55),(36,-54,1)], sg), '#000'), RS, sb=0); c(tr([(sg*14,-70),(sg*24,-69)], 2)+tr([(sg*16,-62),(sg*25,-62)], 2), '#a85f55', sb=0)
    return R
