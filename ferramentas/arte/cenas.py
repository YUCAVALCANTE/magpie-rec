"""As doze capas. Cada mundo é um disco: fechado, está num envelope branco; em andamento, só a capa; concluído, o vinil aparece para fora.
  python3 ferramentas/arte/cenas.py          as 36 imagens
  python3 ferramentas/arte/cenas.py 1 6      só esses mundos"""
import sys, pathlib
from concurrent.futures import ProcessPoolExecutor
from bichos import *
IMG = pathlib.Path(__file__).resolve().parents[2] / 'img'; L_ = 600; FORA = 104; ESC = 1.3
def chapa(R, m, cor, f=1.): R.camada(m, cor, 'liso', alt=0, b=1, sombra=0)   # tinta chapada, sem volume
def raios(x, y, r, n, cor, ini=0.): q = 2*math.pi/n; return ''.join(f'<path d="M{x} {y}L{x+r*math.cos(a):.1f} {y+r*math.sin(a):.1f}L{x+r*math.cos(a+q/2):.1f} {y+r*math.sin(a+q/2):.1f}Z" fill="{cor}"/>' for a in np.arange(ini, ini+2*math.pi-1e-6, q))
def xicara(R, x, y, e=1., cor=CRE):
    c = Cx(R, x, y, e); c(el(0,0,92,15), '#e9dabb', b=6, alt=4); c(f'<path fill-rule="evenodd" d="M50 -84C104 -92 104 -24 44 -28L46 -42C80 -40 80 -74 50 -68Z"/>', cor, b=8); c(F([(-62,-104,1),(62,-104,1),(54,-40),(30,-8),(-30,-8),(-54,-40)], '#000'), cor, b=26); c(el(0,-104,62,14), cor, b=4, alt=0, sombra=0); c(el(0,-102,54,10), '#4a2a16', 'liso', b=3, alt=0, sombra=0)
def pao(R, x, y, e=1.):
    c = Cx(R, x, y, e); c(F([(-124,-30),(-96,-72),(0,-88),(96,-72),(124,-30),(92,-6),(0,2),(-92,-6)], '#000'), '#c8792a', b=42, arte=''.join(F([(a,-70),(a+30,-60),(a+18,-28),(a-8,-36)], '#eabf72') for a in (-78,-30,18,64)))
def caixa_som(R, x, y, w, h):
    q = Cx(R, 0, 0, 1); q(ret(x,y,w,h,3), '#2b2730', sb=5); q(el(x+w/2,y+h*.68,w*.38)+el(x+w/2,y+h*.24,w*.2), CRE, sb=0); q(el(x+w/2,y+h*.68,w*.31)+el(x+w/2,y+h*.24,w*.14), '#4a4552', sb=5); q(el(x+w/2,y+h*.68,w*.11)+el(x+w/2,y+h*.24,w*.05), CRE, sb=0)
def colar(R, fn, x0, y0, w, h, seed=1, borda=5): return cola(R, fn, x0, y0, w, h, borda, 8, seed)

def c01(R):   # Balcão: a dona da loja e o primeiro disco
    chapa(R, ret(0,0,600,600), TEAL); chapa(R, ''.join(ret(0,30+i*46,600,15) for i in range(10)), CRE); chapa(R, el(300,240,206), AMA)
    colar(R, lambda S: (texugo(S,300,470,1.02), texugo_maos(S,300,470,1.02)), 90, 40, 420, 436, 3); chapa(R, ret(0,452,600,148), VM); chapa(R, ret(0,452,600,9), PR); titulo(R, 'BALCÃO', 26, 572, 548, CRE, 0, 1)
def c02(R):   # Pares: o que anda junto de verdade
    chapa(R, ret(0,0,600,600), TEAL); chapa(R, el(206,222,190), AMA); chapa(R, el(394,222,190), CRE)
    chapa(R, f'<clipPath id="v2"><circle cx="206" cy="222" r="190"/></clipPath><circle cx="394" cy="222" r="190" fill="#000" clip-path="url(#v2)"/>', VM)
    colar(R, lambda S: xicara(S,168,310,1.12), 40, 150, 260, 190, 2); colar(R, lambda S: pao(S,430,282,1.06), 285, 170, 290, 130, 6); titulo(R, 'PARES', 26, 566, 548, CRE, 0, 2)
def c03(R):   # Encarte: a descrição por trás da capa
    chapa(R, ret(0,0,600,600), CRE); chapa(R, ret(0,0,132,600), VM); chapa(R, ''.join(ret(300,58+i*36,(250,210,250,150,250,230,180,250,120)[i],12) for i in range(9)), AZ); chapa(R, ret(300,58,110,12)+ret(430,166,100,12)+ret(300,274,120,12), VM)
    disco(R, 262, 270, 150, AMA); titulo(R, 'ENCARTE', 106, 574, 548, CRE, -90, 3); colar(R, lambda S: pega(S,414,572,.68), 112, 318, 480, 268, 5)
def c04(R):   # Vizinhos: dois gostos parecidos
    chapa(R, ret(0,0,600,600), ROSA); chapa(R, ''.join(anel(300,330,q,'#000',17) for q in range(40,560,58)), AZ); chapa(R, ret(0,0,600,128), AZ); titulo(R, 'VIZINHOS', 26, 96, 548, CRE, 0, 4); chapa(R, ret(0,540,600,60), CRE)
    colar(R, lambda S: camundongo(S,156,570,1.12), 6, 226, 346, 352, 2); colar(R, lambda S: sapo(S,446,570,1.2,'#6f9e3c',inst='voz'), 284, 262, 312, 318, 7)
def c05(R):   # Sulcos ocultos: a tabela cheia de buracos, e o que há por baixo
    chapa(R, ret(0,0,600,600), PR); r = random.Random(5); cs = [VM,AMA,TEAL]
    for i in range(6):
        for j in range(4):
            x, y = 42+i*88, 128+j*88
            if r.random() < .48: chapa(R, ret(x,y,74,74,3), cs[(i*2+j*j) % 3])
            else: R.tinta(ret(x+2,y+2,70,70,3,'none',f'stroke="{CRE}" stroke-width="3" stroke-dasharray="9 7" opacity=".75"'))
    titulo(R, 'SULCOS', 30, 104, 540, AMA, 0, 5); titulo(R, 'OCULTOS', 30, 574, 540, CRE, 0, 6)
    def lupa(S): c = Cx(S,0,0,1); c(tr([(392,382,1),(478,462,1)], 36), '#a2743a', sb=5); disco(S, 300, 296, 134, VM); c(anel(300,296,140,'#000',20), AMA, sb=5)
    colar(R, lupa, 130, 126, 380, 376, 3, 6)
def c06(R):   # Ordem: cinco letras, da que todo mundo vê à que ninguém vê
    chapa(R, ret(0,0,600,600), AMA); x = 26; hs = (168,122,88,62,40); z = (548-20)/sum(largura(q, h) for q, h in zip('ORDEM', hs))
    for i, (q, h) in enumerate(zip('ORDEM', hs)): w = largura(q, h*z); titulo(R, q, x, 190, w, VM if not i else PR, 0, 30+i); x += w+5
    for i in range(7): chapa(R, ret(0, 226+i*54, 600-i*74, 38), VM if i < 1 else PR)
    colar(R, lambda S: pega(S,388,572,.86), 30, 276, 560, 310, 3)
def c07(R):   # Primeira visita: a porta aberta e quem ainda não tem histórico
    chapa(R, ret(0,0,600,600), AZ); titulo(R, 'PRIMEIRA', 26, 92, 548, CRE, 0, 7); titulo(R, 'VISITA', 26, 192, 330, AMA, 0, 8)
    chapa(R, Z([(170,222),(430,222),(430,556),(170,556)]), LAR); chapa(R, Z([(170,556),(430,556),(560,600),(40,600)]), LAR); chapa(R, el(300,372,106), CRE); chapa(R, Z([(430,222),(566,150),(566,600),(430,556)]), '#7d2c17'); chapa(R, Z([(456,250),(540,210),(540,380),(456,380)])+Z([(456,402),(540,402),(540,552),(456,528)]), '#a23c20'); chapa(R, el(446,396,9), AMA); chapa(R, ret(158,210,284,13)+ret(158,210,13,346), CRE)
    colar(R, lambda S: camundongo(S,292,580,1.02), 138, 264, 350, 326, 5)
def c08(R):   # Duas torres: candidatos de um lado, pedido do outro. O nome está na lombada
    chapa(R, ret(0,0,600,600), AZ); chapa(R, el(304,206,124), AMA); r = random.Random(8); chapa(R, ''.join(ret(i*40,470-h,38,h+140) for i, h in enumerate((70,120,60,150,90,40,30,40,80,130,70,110,50,90,60))), '#1c2a66')
    for X, y0, t, cor in ((40,214,'DUAS',VM),(412,52,'TORRES',TEAL)):
        c = Cx(R,0,0,1); r.seed(len(t)); c(ret(X,y0,148,566-y0), cor, sb=7); chapa(R, ''.join(ret(X+(0 if i % 2 else 130),y0+14+i*24,18,8) for i in range(int((540-y0)/24))), CRE); titulo(R, t, X+74+.5*(530-y0)/largura(t,1), 548, 530-y0, CRE, -90, len(t)+10)
    chapa(R, ''.join(ret(206+i*34,300,20,8) for i in range(6)), CRE); chapa(R, ret(0,566,600,34), PR); colar(R, lambda S: pega(S,166,214,.36), 4, 76, 260, 144, 6, 4)
def c09(R):   # Câmara de eco: a mesma capa dentro da capa
    q = []; x = y = 0; l = 600
    for i in range(4): q.append((x,y,l)); x, y, l = x+.455*l, y+.05*l, .48*l
    for i, (x, y, l) in enumerate(q):
        chapa(R, ret(x-l*.022,y-l*.022,l*1.044,l*1.044) if i else ret(x,y,l,l), CRE); chapa(R, ret(x,y,l,l), (VM,ROSA,AZ,AMA)[i])
        if i < 3: titulo(R, 'ECO', x+.045*l, y+.19*l, .37*l, (CRE,PR,CRE)[i], 0, 40+i, .6)
    for i, (x, y, l) in reversed(list(enumerate(q))): e = .00127*l; colar(R, lambda S, e=e, x=x, y=y, l=l: pega(S,x+.56*l,y+.945*l,e), x+.56*l-430*e, y+.945*l-345*e, 690*e, 362*e, 3+i, max(1.6, 5*l/600))
def c10(R):   # Prensa de teste: rótulo branco, lado A e lado B
    chapa(R, ret(0,0,600,600), CRE); chapa(R, ret(300,0,300,600), LAR); disco(R, 300, 330, 206, BR); chapa(R, f'<path d="M300 256A74 74 0 0 1 300 404Z"/>', PR); titulo(R, 'TESTE', 26, 134, 548, PR, 0, 12)
    R.tinta(letras('A', 264, 348, 38, PR, 'middle')+letras('B', 338, 348, 38, BR, 'middle')); chapa(R, el(300,330,8), '#8a8f99'); colar(R, lambda S: pega(S,396,580,.74), 60, 322, 510, 268, 4)
def c11(R):   # Consentimento: o botão que faltava
    chapa(R, ret(0,0,600,600), TEAL); titulo(R, 'CONSENTI-', 26, 92, 548, CRE, 0, 13); titulo(R, 'MENTO', 26, 174, 320, CRE, 0, 14); chapa(R, ''.join(ret(0,498+i*26,600,11) for i in range(4)), CRE)
    chapa(R, ret(50,206,500,188,94), CRE); Cx(R,0,0,1)(el(456,300,80), VM, sb=8); chapa(R, tr([(100,302),(134,336),(196,258)], 22), TEAL); colar(R, lambda S: camundongo(S,292,586,1.), 150, 268, 340, 326, 3)
def c12(R):   # Bis: a banda, finalmente no palco
    chapa(R, ret(0,0,600,600), PR); chapa(R, raios(300,330,640,22,VM,.07), VM); titulo(R, 'BIS', 40, 232, 520, AMA, 0, 15); chapa(R, ret(0,540,600,60), '#7d2c17'); chapa(R, ret(0,540,600,7), CRE); caixa_som(R,10,344,96,204); caixa_som(R,494,344,96,204)
    colar(R, lambda S: (sapo(S,186,500,.98,'#6f9e3c',inst='voz'), sapo(S,414,500,.98,'#c9783a',inst='caixa')), 50, 246, 500, 262, 4); colar(R, lambda S: sapo(S,298,584,1.02,'#3f8f93',inst='guitarra'), 120, 330, 370, 262, 5)
CAPAS = [c01,c02,c03,c04,c05,c06,c07,c08,c09,c10,c11,c12]; SELO = [AMA,VM,AZ,ROSA,TEAL,VM,LAR,AMA,ROSA,LAR,CRE,AMA]

def capa(n):
    """a capa impressa, com o desgaste de uso e o anel que o disco marca no papelão"""
    R = Pilha(L_, L_, PR, ESC, None, 20+n); CAPAS[n-1](R); gasto(R, 0, 0, L_, L_, n*3+1, 1.1); return R.fim()[0]
def sombra_em(R, x, y, l, h): R.camada(ret(x, y, l, h, 2), PR, 'liso', alt=9, b=1)
def cola_capa(R, a, x=6, y=6): X, Y = round(x*ESC), round(y*ESC); h, w = a.shape[:2]; R.c[Y:Y+h, X:X+w] = a; R.A[Y:Y+h, X:X+w] = 1
def salva(R, nome, q=82): r, al = R.fim(); grava(r, str(IMG/nome), al, q)
def mundo(n):
    a = capa(n); W_ = L_+FORA+12; H_ = L_+20
    for e in ('pronto', 'traco', 'tracejado'):
        R = Pilha(W_, H_, '#fff', ESC, None, 60+n, True)
        if e == 'pronto': disco(R, 6+L_-292+FORA, 306, 288, SELO[n-1])
        if e != 'tracejado': sombra_em(R, 6, 6, L_, L_); cola_capa(R, a)
        else:   # envelope branco de fábrica: papel, furo redondo e o selo do disco lá dentro
            R.camada(ret(6,6,L_,L_,2), '#f4efe3', 'liso', alt=9, b=3, arte=tr([(40,606),(58,300),(46,6)],2,c='#ded6c4')+tr([(6,88),(320,70),(606,96)],2,c='#e3dccb')); R.camada(el(306,306,112), '#17151a', 'liso', alt=0, b=1, sombra=0); disco_ = SELO[n-1]; R.camada(el(306,306,96), disco_, 'liso', alt=0, b=2, sombra=0, arte=anel(306,306,82,PR,3)); R.camada(el(306,306,12), '#f4efe3', 'liso', alt=0, b=1, sombra=0); R.tinta(anel(306,306,113,'#cfc6b2',3)); R.tinta(ret(7,7,598,598,2,'none','stroke="#d8cfbc" stroke-width="3"'))
        salva(R, f'cena-{n:02d}-{e}.webp')
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: list(ex.map(mundo, [int(a) for a in sys.argv[1:]] or range(1, 13)))
