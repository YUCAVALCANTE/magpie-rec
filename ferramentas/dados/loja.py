"""A loja Lado B: 96 discos inventados, 600 ouvintes simulados e 26 semanas de movimento.

Ninguém aqui existe. As regras de cada ouvinte estão escritas abaixo, e é por isso que o jogo consegue comparar o que um
método sugere com o que a pessoa gostaria de verdade, coisa que loja nenhuma sabe. Ficha completa em conteudo/FICHA-DA-BASE.md."""
import functools, pathlib
import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
GENEROS = ["samba", "forró", "rock", "jazz", "eletrônica", "MPB", "brega", "rap"]
N_OUV, SEMANAS, LUGARES = 600, 26, 10
BANDA = 35            # índice do disco da Banda da Garagem: chegou agora, ninguém ouviu
GOSTA = 0.55          # afinidade a partir da qual a pessoa diria "gostei"


@functools.cache
def discos():
    d = []
    for l in (AQUI / "discos.txt").read_text(encoding="utf-8").splitlines():
        if not l or l[0] == "#": continue
        i, tit, banda, ano, gen, agito, eletrico, fama, etq, pt, en = l.split("|")
        d.append(dict(id=int(i) - 1, t=tit, b=banda, ano=int(ano), g=GENEROS.index(gen), x=float(agito), y=float(eletrico), fama=float(fama), e=etq.split(), pt=pt, en=en))
    assert len(d) == 96 and [x["id"] for x in d] == list(range(96))
    return d


def _sig(x): return 1 / (1 + np.exp(-x))


@functools.cache
def mundo():
    """O que a loja NÃO vê: gosto de cada ouvinte (muda no meio do ano para um terço deles) e afinidade verdadeira."""
    r = np.random.default_rng(54); D = discos(); n = len(D)
    G = np.eye(8)[[d["g"] for d in D]]; xy = np.array([[d["x"], d["y"]] for d in D])
    gosto = r.dirichlet(np.full(8, .28), N_OUV)
    novo = gosto.copy(); muda = r.random(N_OUV) < .35
    novo[muda] = .45 * gosto[muda] + .55 * np.eye(8)[r.integers(0, 8, muda.sum())]
    clima = r.normal(0, .55, (N_OUV, 2))
    oculto_d = r.normal(0, 1, (n, 3)) * .5; oculto_u = r.normal(0, 1, (N_OUV, 3))   # o que etiqueta nenhuma descreve
    qual = r.normal(0, .35, n); qual[BANDA] = .45
    fixo = clima @ xy.T * .9 + oculto_u @ oculto_d.T * .75 + qual + r.normal(0, .25, (N_OUV, n)) - 1.25
    return dict(antes=3.1 * gosto @ G.T + fixo, depois=3.1 * novo @ G.T + fixo, muda=muda, xy=xy, G=G,
                rigor=r.normal(0, .75, N_OUV), escala=r.uniform(.6, 1.25, N_OUV), visita=r.gamma(3, .42, N_OUV), curioso=r.beta(2, 4, N_OUV), rng=int(r.integers(1 << 30)))


def afin(s):
    """afinidade verdadeira na semana s (1 a 26); a mudança de gosto acontece aos poucos entre as semanas 12 e 18"""
    m = mundo(); p = np.clip((s - 12) / 6, 0, 1)
    return (1 - p) * m["antes"] + p * m["depois"]


def olha(pos): return 1 / np.log2(np.asarray(pos) + 2)   # quem está no primeiro lugar é visto sempre; no décimo, 29% das vezes


@functools.cache
def eventos():
    """O que a loja vê. Cada linha: ouvinte, disco, semana, lugar na vitrine, ouviu até o fim, comprou, nota (0 = não deu)."""
    m = mundo(); r = np.random.default_rng(m["rng"]); D = discos(); n = len(D); linhas = []
    pop = np.array([d["fama"] for d in D]) * 6 + 2.; pop[BANDA] = 0; conhece = np.zeros((N_OUV, n), bool); ult = np.full(N_OUV, -1)
    g = np.array([d["g"] for d in D]); xy = m["xy"]
    for s in range(1, SEMANAS + 1):
        A = afin(s)
        for u in np.flatnonzero(r.random(N_OUV) < _sig(m["visita"] - .6)):
            for _ in range(1 + r.poisson(m["visita"][u] * .5)):
                # a vitrine da loja: quase sempre os mais vendidos; quem é curioso folheia a caixa do gênero de que gosta
                if r.random() < .55 * (1 - m["curioso"][u]) + .15: p = pop ** 1.15
                else: p = np.exp(.9 * A[u]) * (pop ** .35)
                if ult[u] >= 0: p = p * np.exp(-1.1 * np.abs(xy - xy[ult[u]]).sum(1)) * np.where(g == g[ult[u]], 1.8, 1)   # o último disco puxa o próximo
                p[BANDA] = 0; p = p / p.sum()
                vit = r.choice(n, LUGARES, False, p); vit = vit[np.argsort(-pop[vit] * r.uniform(.6, 1.4, LUGARES))]
                for pos, i in enumerate(vit):
                    if r.random() > olha(pos): linhas.append((u, i, s, pos, 0, 0, 0, 0)); continue
                    if conhece[u, i]: continue
                    ouviu = r.random() < _sig(2.1 * A[u, i] - .5); comprou = ouviu and r.random() < _sig(1.5 * A[u, i] - 1.6); nota = 0
                    if ouviu and r.random() < (.5 if comprou else .22):
                        nota = int(np.clip(np.rint(3.35 + m["rigor"][u] + m["escala"][u] * .8 * A[u, i] + r.normal(0, .35)), 1, 5))
                    linhas.append((u, i, s, pos, 1, int(ouviu), int(comprou), nota))
                    if ouviu: conhece[u, i] = True; pop[i] += .12 + .5 * comprou; ult[u] = i
    return np.array(linhas, dtype=np.int32)   # colunas: U I S POS VIU OUVIU COMPROU NOTA


U, I, S, POS, VIU, OUVIU, COMPROU, NOTA = range(8)


@functools.cache
def recibos():
    """1.200 recibos do caixa, com pares plantados. A sacola está em quase todo recibo, e a agulha anda com o disco riscado."""
    r = np.random.default_rng(5400); nomes = ["sacola", "Motor Frio", "Janela para Dentro", "agulha", "escova", "plástico", "Coração de Plástico", "Terreiro Molhado", "toca-discos", "cabo", "pôster", "Fumaça Lenta", "Poeira Boa", "caixa de som", "Luz Estroboscópica", "flanela"]
    base = dict(zip(nomes, [.80, .24, .22, .07, .05, .12, .15, .17, .035, .04, .10, .10, .14, .03, .13, .05])); rec = []
    for _ in range(1200):
        c = {k for k, p in base.items() if r.random() < p}
        if "agulha" in c and r.random() < .55: c.add("escova")
        if "toca-discos" in c and r.random() < .7: c.add("agulha")
        if "toca-discos" in c and r.random() < .45: c.add("caixa de som")
        if "caixa de som" in c and r.random() < .6: c.add("cabo")
        if "Fumaça Lenta" in c and r.random() < .42: c.add("Janela para Dentro")
        if "Terreiro Molhado" in c and r.random() < .3: c.add("Poeira Boa")
        if c: rec.append(frozenset(c))
    return rec, nomes
