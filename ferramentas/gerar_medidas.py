"""Roda os métodos sobre a base da loja e guarda os resultados em conteudo/medidas.json.
  python3 ferramentas/gerar_medidas.py             refaz o arquivo
  python3 ferramentas/gerar_medidas.py --conferir  refaz e compara com o guardado (usado no CI)
A parte das duas torres e do SASRec vem de ferramentas/medir_modelos.py (PyTorch), rodado uma vez: ferramentas/dados/modelos.json."""
import itertools, json, pathlib, sys
import numpy as np
RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "ferramentas" / "dados"))
from loja import *
import metodos as M

D = discos(); NI = len(D); G = np.array([d["g"] for d in D]); GG = np.eye(8)[G]; BD = np.array([d["b"] for d in D])
VOC = sorted({e for d in D for e in d["e"]}); ETQ = np.array([[w in d["e"] for w in VOC] for d in D], float)
E = eventos(); OUV = E[E[:, OUVIU] == 1]; CORTE = 21
NOMES = [d["t"] for d in D]
def tab(e, n=N_OUV): R = np.zeros((n, NI)); R[e[:, U], e[:, I]] = 1; return R
def r4(x): return round(float(x), 4)

JUCA = 564   # o ouvinte que faz o papel do Juca: só ouvia brega e, no meio do ano, abriu espaço para a MPB
CONH = np.bincount(OUV[OUV[:, S] <= CORTE, I], minlength=NI); POUCO = CONH < np.sort(CONH)[NI // 2]       # a metade menos ouvida do catálogo
TR, TE = OUV[OUV[:, S] <= CORTE], OUV[OUV[:, S] > CORTE]; R0 = tab(TR); T0 = (tab(TE) > 0) & (R0 == 0); AF = afin(SEMANAS); OR0 = (AF > GOSTA) & (R0 == 0)
VISTO = np.zeros_like(R0, bool); _e = E[(E[:, S] > CORTE) & (E[:, VIU] == 1)]; VISTO[_e[:, U], _e[:, I]] = True

def extra(L, O=None):
    """o que a lista faz com o catálogo"""
    O = OR0 if O is None else O; c = np.bincount(L.ravel(), minlength=NI); al = np.arange(len(L))[:, None]
    return dict(gosta=O[al, L].mean(), cob=(c > 0).mean(), nunca=int((c == 0).sum()), gini=M.gini(c), gen=np.mean([len(set(G[l])) for l in L]), pouco=POUCO[L].mean())
def vit(L, u=JUCA, O=None): O = OR0 if O is None else O; return [[int(i), int(O[u, i])] for i in L[u]]
def sai(m, **q): return {"m": {k: (v if isinstance(v, int) else r4(v)) for k, v in m.items()}, **q}

def lab_sinais():
    """O que entra na conta da lista popular. Cada sinal dá um “top 10” diferente."""
    out = {}
    for s, j in itertools.product(["clique", "ouviu", "compra", "nota", "nota_votos"], ["tudo", "mes"]):
        e = E[E[:, S] > (0 if j == "tudo" else SEMANAS - 4)]; c = lambda col, w=None: np.bincount(e[:, I], e[:, col] if w is None else w, NI).astype(float)
        if s == "clique": p = c(VIU)
        elif s == "ouviu": p = c(OUVIU)
        elif s == "compra": p = c(COMPROU)
        else:
            n = np.bincount(e[:, I], e[:, NOTA] > 0, NI); so = c(NOTA); mu = so.sum() / n.sum(); k = 0 if s == "nota" else 20; p = (so + k * mu) / np.maximum(n + k, 1)
        n = np.bincount(e[:, I], e[:, NOTA] > 0, NI); L = np.argsort(-p, kind="stable")[:10]
        gos = (AF[:, L] > GOSTA).mean(); out[f"sinal={s}|janela={j}"] = sai(dict(gosta1=gos, menos=int(min(n[L])), gen10=len(set(G[L]))), barras=[[NOMES[i], r4(p[i])] for i in L])
    return out

def lab_regras():
    """Apriori de verdade sobre 1.200 recibos: só conjuntos frequentes, podando os que têm parte rara."""
    rec, nomes = recibos(); N = len(rec); out = {}; PT_EN = {}
    for sup, cf, lf in itertools.product([.005, .02, .05], [.1, .3, .6], [0, 1.2]):
        cont = {frozenset([x]): sum(x in r for r in rec) for x in nomes}; fre = {k: v for k, v in cont.items() if v / N >= sup}; contados = len(cont); nivel = list(fre)
        todos = dict(fre)
        while nivel:
            cand = {a | b for a in nivel for b in nivel if len(a | b) == len(a) + 1}; cand = [c for c in cand if all(c - {x} in todos for x in c)]; contados += len(cand)
            nv = {c: sum(c <= r for r in rec) for c in cand}; nivel = [c for c, v in nv.items() if v / N >= sup]; todos.update({c: nv[c] for c in nivel})
        rg = []
        for c, v in todos.items():
            if len(c) != 2: continue
            for y in c:
                x = next(iter(c - {y})); conf = v / todos[frozenset([x])]; lift = conf / (todos[frozenset([y])] / N)
                if conf >= cf and lift >= lf: rg.append((x, y, v / N, conf, lift, v))
        rg.sort(key=lambda t: (-t[4] if lf else -t[3], t[0], t[1]))
        out[f"sup={sup}|conf={cf}|lift={lf}"] = sai(dict(regras=len(rg), contados=contados, sacola=sum(t[1] == "sacola" for t in rg), liftmin=min([t[4] for t in rg], default=0)), regras=[[t[0], t[1], r4(t[2]), r4(t[3]), round(t[4], 2), t[5]] for t in rg[:8]])
    return out

def descr():
    """texto de cada disco: etiquetas + descrição"""
    import re, unicodedata
    vazias = set("de do da dos das e a o as os um uma que na no com para em sem por seu sua se ao ou não mais nem à quase".split())
    tk = [[w for w in re.findall(r"[a-zà-ÿ]{3,}", (d["pt"] + " " + " ".join(d["e"]) + " " + GENEROS[d["g"]]).lower()) if w not in vazias] for d in D]; v = sorted({w for t in tk for w in t})
    C = np.array([[t.count(w) for w in v] for t in tk], float); idf = np.log((1 + NI) / (1 + (C > 0).sum(0))) + 1
    return C, C * idf, v
CT, TFIDF, _ = descr()
REP = {"genero": GG, "etiquetas": np.hstack([ETQ, GG]), "tfidf": TFIDF}
def lab_conteudo():
    out = {}; s0 = NOMES.index("Farol Alto")
    for rep, mesma in itertools.product(REP, ["sim", "nao"]):
        K = M.cos(REP[rep]); P = M.cos(R0 @ REP[rep], REP[rep]) + 1e-6 * np.arange(NI)[::-1]
        L = M.lista(P, R0 > 0)
        if mesma == "nao":   # no máximo um disco por banda na lista
            o = np.argsort(-np.where(R0 > 0, -np.inf, P), 1, kind="stable"); Ln = []
            for l in o:
                b, x = set(), []
                for i in l:
                    if BD[i] not in b: b.add(BD[i]); x.append(i)
                    if len(x) == 10: break
                Ln.append(x)
            L = np.array(Ln)
        ja = [set(BD[np.flatnonzero(r)]) for r in R0]; m = M.mede(L, T0); x = extra(L); rp = np.mean([10 - len(set(BD[l])) for l in L])
        out[f"rep={rep}|mesma={mesma}"] = sai(dict(p10=m["p10"], ndcg=m["ndcg"], gosta=x["gosta"], gen=x["gen"], repete=rp, cob=x["cob"]), l=vit(L))
    return out
def parecidos():
    """os cinco discos mais parecidos com um disco, por representação (para as telas)"""
    out = {}
    for s in ("Farol Alto", "Fumaça Lenta", "Sapo na Chuva"):
        i = NOMES.index(s)
        for rep in REP: k = M.cos(REP[rep])[i].copy(); k[i] = -1; o = np.argsort(-k, kind="stable")[:5]; out[f"{s}|{rep}"] = [[int(j), r4(k[j])] for j in o]
    return out

NT = E[E[:, NOTA] > 0]; NTR, NTE = NT[NT[:, S] <= CORTE], NT[NT[:, S] > CORTE]
def rmse(P, e): return float(np.sqrt(np.mean((e[:, NOTA] - np.clip(P[e[:, U], e[:, I]], 1, 5)) ** 2)))
GUARDA = {}   # previsões guardadas para medir a dúvida das comparações
def lab_vizinhos():
    N = np.zeros((N_OUV, NI)); N[NTR[:, U], NTR[:, I]] = NTR[:, NOTA]; Z = N > 0; mu = NTR[:, NOTA].mean(); out = {}
    mu_u = (N.sum(1) + 3 * mu) / (Z.sum(1) + 3); mu_i = (N.sum(0) + 3 * mu) / (Z.sum(0) + 3)
    for lado, k, cen, fr in itertools.product(["pessoa", "disco"], [2, 5, 20], ["nao", "sim"], ["nao", "sim"]):
        f = 1. if fr == "sim" else 0.   # o freio: um voto emprestado, que vale a média da pessoa
        base = mu_u[:, None] if cen == "sim" else np.zeros((N_OUV, 1)); X = np.where(Z, N - base, 0); Y = X if lado == "pessoa" else X.T; ZZ = Z if lado == "pessoa" else Z.T
        W = Y @ Y.T; nn = np.sqrt(np.maximum((Y ** 2) @ ZZ.T, 1e-9)); W = W / (nn * nn.T) ; c = ZZ.astype(float) @ ZZ.T; W = np.where(c >= 2, W * c / (c + 4), 0); np.fill_diagonal(W, 0); W = np.maximum(W, 0)
        P = np.zeros_like(Y); SW = np.zeros_like(Y)
        for j in range(Y.shape[1]):
            d = np.flatnonzero(ZZ[:, j])
            if not len(d): continue
            w = W[:, d]; kk = min(k, len(d)); o = np.argpartition(-w, kk - 1, 1)[:, :kk]; ww = np.take_along_axis(w, o, 1); P[:, j] = (ww * Y[d, j][o]).sum(1) / np.maximum(ww.sum(1) + f, 1e-9); SW[:, j] = ww.sum(1)
            P[ww.sum(1) < 1e-9, j] = np.nan
        P, SW = (P, SW) if lado == "pessoa" else (P.T, SW.T); P = P + base
        if cen == "nao" and f: P = P + f * mu_u[:, None] / (SW + f)
        GUARDA[f"viz|{lado}|{k}|{cen}|{fr}"] = np.where(np.isnan(P), mu_u[:, None], P)
        viz = ~np.isnan(P[NTE[:, U], NTE[:, I]]); P = np.where(np.isnan(P), mu_u[:, None], P)
        out[f"lado={lado}|k={k}|centrar={cen}|freio={fr}"] = sai(dict(rmse=rmse(P, NTE), cobre=viz.mean()))
    GUARDA["media"] = np.tile(mu_u[:, None], (1, NI)); out_base = rmse(np.tile(mu_i, (N_OUV, 1)), NTE); out_med = rmse(np.tile(mu_u[:, None], (1, NI)), NTE)
    return out, dict(disco=r4(out_base), pessoa=r4(out_med), geral=r4(np.sqrt(np.mean((NTE[:, NOTA] - mu) ** 2))))
def lab_fatores():
    out = {}; a = (NTR[:, U], NTR[:, I], NTR[:, NOTA].astype(float), N_OUV, NI)
    for met, k, reg in itertools.product(["svd", "als"], [2, 8, 32], ["nada", "pouca", "muita"]):
        P = M.svd_notas(*a, k=k, reg=dict(nada=0., pouca=.05, muita=.2)[reg]) if met == "svd" else M.als_notas(*a, k=k, reg=dict(nada=.02, pouca=.2, muita=.6)[reg])
        GUARDA[f"fat|{met}|{k}|{reg}"] = P; out[f"met={met}|k={k}|reg={reg}"] = sai(dict(rtr=rmse(P, NTR), rte=rmse(P, NTE), numeros=int((N_OUV + NI) * (k + 1) + 1)))
    return out

def pontos(R, met, **k):
    return dict(pop=lambda: M.pop(R), conteudo=lambda: M.perfil(R, REP["tfidf"]), usuario=lambda: M.userknn(R), item=lambda: M.itemknn(R), als=lambda: M.als(R), bpr=lambda: M.bpr(R))[met]()
METS = ["pop", "conteudo", "usuario", "item", "als", "bpr"]
def lab_ordem():
    out = {}; r = np.random.default_rng(1)
    for corte in ("sorteio", "tempo"):
        te = r.random(len(OUV)) < (OUV[:, S] > CORTE).mean() if corte == "sorteio" else OUV[:, S] > CORTE
        R = tab(OUV[~te]); T = (tab(OUV[te]) > 0) & (R == 0); O = (AF > GOSTA) & (R == 0)
        for met in METS:
            L = M.lista(pontos(R, met), R > 0); m = M.mede(L, T); x = extra(L, O); q = (T.sum(1) > 0); semr = 1 - VISTO[np.arange(N_OUV)[:, None], L].mean()
            out[f"met={met}|corte={corte}"] = sai({**m, **x, "semresp": semr}, l=vit(L, O=O))
    return out
def lab_negativos():
    """De onde sai o disco “não ouvido” que o BPR põe embaixo"""
    v = E[(E[:, S] <= CORTE) & (E[:, VIU] == 1)]; VIS = np.zeros_like(R0); VIS[v[:, U], v[:, I]] = 1; out = {}
    for tipo, ep in itertools.product(["sorteio", "famosos", "vistos"], [5, 60]):
        L = M.lista(M.bpr(R0, tipo=tipo, epocas=ep, vistos=VIS), R0 > 0); m = M.mede(L, T0); x = extra(L)
        out[f"tipo={tipo}|epocas={ep}"] = sai(dict(ndcg=m["ndcg"], gosta=x["gosta"], pouco=x["pouco"], cob=x["cob"]))
    return out

NOVOS = np.arange(N_OUV) % 4 == 0
def _frio():
    """Um quarto dos ouvintes entra como novato: o modelo aprende com os outros e recebe só as primeiras n escutas de cada novato."""
    velhos = np.flatnonzero(~NOVOS); nv = [u for u in np.flatnonzero(NOVOS) if (OUV[:, U] == u).sum() >= 10]; return velhos, np.array(nv)
def lab_frio():
    velhos, nv = _frio(); Rv = tab(OUV)[velhos]; out = {}; todos = {u: OUV[OUV[:, U] == u][:, I] for u in nv}
    for n in (0, 1, 3, 5):
        H = np.zeros((len(nv), NI)); T = np.zeros_like(H, bool)
        for a, u in enumerate(nv): H[a, todos[u][:n]] = 1; T[a, todos[u][5:]] = True
        T &= H == 0; pp = np.tile(Rv.sum(0), (len(nv), 1)).astype(float); z = lambda P: (P - P.mean(1, keepdims=True)) / (P.std(1, keepdims=True) + 1e-9)
        c = z(M.cos(H @ REP["etiquetas"], REP["etiquetas"]) if n else np.zeros_like(H)); a = z(M.als(Rv, dobrar=H)) if n else np.zeros_like(H); w = n / (n + 2)
        for met, P in dict(pop=pp, conteudo=c + 1e-9 * pp * (n == 0) if n else -np.tile(np.arange(NI), (len(nv), 1)).astype(float), als=a if n else -np.tile(np.arange(NI), (len(nv), 1)).astype(float), hibrido=(1 - w) * z(pp) + w * (.8 * a + .3 * c), aula=n / (n + 5) * a + 5 / (n + 5) * c + 1e-9 * pp).items():   # aula = a função que se escreve na missão
            L = M.lista(P, H > 0); m = M.mede(L, T); O = (AF[nv] > GOSTA) & (H == 0)
            out[f"met={met}|n={n}"] = sai(dict(ndcg=m["ndcg"], p10=m["p10"], gosta=O[np.arange(len(nv))[:, None], L].mean()))
    return out
def lab_perguntas():
    """O que perguntar a quem acabou de entrar. A pessoa responde o que de fato sente; quem não conhece o disco diz “não sei”."""
    velhos, nv = _frio(); Rv = tab(OUV)[velhos]; pp = Rv.sum(0); mm = M.als(Rv); gost = Rv.mean(0)
    fam = np.argsort(-pp)[:5]; X = mm - mm.mean(0); dv = np.std(mm, 0) * (pp > np.median(pp)); ob = np.argsort(pp + 999 * (np.arange(NI) == BANDA))[:5]
    div = []; 
    for i in np.argsort(-dv):   # os que mais dividem, sem repetir gênero
        if G[i] not in G[div]: div.append(int(i))
        if len(div) == 5: break
    r = np.random.default_rng(3); z = lambda P: (P - P.mean(1, keepdims=True)) / (P.std(1, keepdims=True) + 1e-9); out = {}; A = AF[nv]; T = tab(OUV)[nv] > 0; sab = r.random((len(nv), NI)) < np.clip(.25 + pp / pp.max(), 0, .95)
    for q, its in dict(nada=[], famosos=fam, dividem=div, raros=ob, generos=None).items():
        H = np.zeros((len(nv), NI))
        if its is None:
            g = np.stack([[A[a][G == k].mean() for k in range(8)] for a in range(len(nv))]); top = np.argsort(-g, 1)[:, :2]
            P = z(np.tile(pp, (len(nv), 1)).astype(float)) + 2.2 * np.stack([np.isin(G, t) for t in top]); infor = 1.0; toques = 2
        else:
            its = np.array(its, int); H[:, its] = (A[:, its] > .15) & sab[:, its]; nao = np.zeros_like(H); nao[:, its] = (A[:, its] <= .15) & sab[:, its]
            S_ = M.cos(Rv.T) ; n = (H.sum(1) + nao.sum(1))[:, None]; P = z(np.tile(pp, (len(nv), 1)).astype(float)) + 1.6 * (z(H @ (.5 * S_ + .5 * M.cos(REP["etiquetas"]))) * (H.sum(1) > 0)[:, None] - .6 * z(nao @ M.cos(REP["etiquetas"])) * (nao.sum(1) > 0)[:, None]); infor = float(sab[:, its].mean()) if len(its) else 0.; toques = len(its)
        pg = np.zeros_like(H, bool); pg[:, [*fam, *div, *ob]] = True   # os mesmos discos ficam fora da prova em todas as opções
        L = M.lista(P, pg); O = (A > GOSTA) & ~pg; out[f"q={q}"] = sai(dict(ndcg=M.mede(L, T & ~pg)["ndcg"], gosta=O[np.arange(len(nv))[:, None], L].mean(), respondem=infor, toques=toques), discos=[int(i) for i in (its if its is not None else [])])
    return out
def lab_lancamento():
    """O disco da Banda da Garagem tem zero escutas. Quem o recebe?"""
    R = tab(OUV); ja = R > 0; fas = AF[:, BANDA] > GOSTA; out = {}; z = lambda P: (P - P.mean(1, keepdims=True)) / P.std(1, keepdims=True); a = M.als(R); k = M.cos(REP["etiquetas"])[BANDA].copy(); k[BANDA] = 0; viz = np.argsort(-k)[:8]
    h = z(a); h[:, BANDA] = (h[:, viz] * k[viz]).sum(1) / k[viz].sum(); c = z(M.cos(R @ REP["etiquetas"], REP["etiquetas"]))
    for met, P in dict(pop=M.pop(R), als=a, conteudo=c, hibrido=h).items():
        for vaga in ("nao", "sim"):
            L = M.lista(P, ja); m0 = L
            if vaga == "sim":   # o último lugar vai para estreias, só para quem ouve coisa parecida
                alvo = h[:, BANDA] > np.quantile(h[:, BANDA], .7); L = L.copy(); tem = (L == BANDA).any(1); L[alvo & ~tem, -1] = BANDA
            ve = (L == BANDA).any(1); m = M.mede(L, T0 & ~ja) if False else None; O = (AF > GOSTA) & ~ja
            out[f"met={met}|vaga={vaga}"] = sai(dict(fas=ve[fas].mean(), outros=ve[~fas].mean(), mostrado=int(ve.sum()), gosta=O[np.arange(N_OUV)[:, None], L].mean()))
    return out

def lab_funil():
    """Uma cidade inteira: 20.000 discos gerados a partir dos 96 e 200 pedidos. Primeiro achar candidatos, depois ordenar com um modelo caro."""
    r = np.random.default_rng(8); k = 16; C = r.normal(0, 1, (96, k)); X = C[r.integers(0, 96, 20000)] + r.normal(0, .55, (20000, k)); X /= np.linalg.norm(X, axis=1, keepdims=True)
    Q = C[r.integers(0, 96, 200)] + r.normal(0, .5, (200, k)); Q /= np.linalg.norm(Q, axis=1, keepdims=True); S1 = Q @ X.T; caro = S1 + .055 * np.sin(6 * X @ r.normal(0, 1, (k, 1))).T + .03 * r.normal(0, 1, 20000)
    cen = X[r.choice(20000, 128, False)]
    for _ in range(8): a = np.argmax(X @ cen.T, 1); cen = np.array([X[a == j].mean(0) if (a == j).any() else cen[j] for j in range(128)]); cen /= np.linalg.norm(cen, axis=1, keepdims=True)
    a = np.argmax(X @ cen.T, 1); ordem = np.argsort(-(Q @ cen.T), 1); tam = np.bincount(a, minlength=128); out = {}; ideal = np.argsort(-caro, 1)[:, :10]
    for son, can in itertools.product([1, 4, 16, 128], [10, 100, 500]):
        ac = ap = 0.; ct = 0
        for q in range(200):
            g = ordem[q, :son]; ids = np.flatnonzero(np.isin(a, g)); ct += len(ids) + (128 if son < 128 else 0); cand = ids[np.argsort(-S1[q, ids])[:can]]; ap += np.isin(ideal[q], cand).mean(); fim = cand[np.argsort(-caro[q, cand])[:10]]; ac += np.isin(ideal[q], fim).mean()
        out[f"sondas={son}|cand={can}"] = sai(dict(achou=ac / 200, contas=int(round(ct / 200)), caras=int(can)))
    return out
def lab_modelos():
    f = RAIZ / "ferramentas/dados/modelos.json"; return json.loads(f.read_text()) if f.exists() else {}

def _mmr(R, P, lam, vagas, ja):
    L = M.mmr(np.where(ja, -np.inf, P), SIM, lam=lam) if lam else M.lista(P, ja)
    if vagas:
        L = L.copy(); pouco = np.argsort(np.argsort(R.sum(0))) < NI // 2
        for u in range(len(L)):
            resto = np.where(ja[u] | ~pouco | np.isin(np.arange(NI), L[u]), -np.inf, P[u]); esc = np.argsort(-resto, kind="stable")[:vagas]; esc = esc[np.isfinite(resto[esc])]; L[u, 10 - len(esc):] = esc
    return L
SIM = M.cos(REP["etiquetas"])
def lab_variar():
    P = M.als(R0); out = {}
    for lam, v in itertools.product([0, .3, .5, .8], [0, 2, 4]):
        L = _mmr(R0, P, lam, v, R0 > 0); m = M.mede(L, T0); x = extra(L); out[f"lam={lam}|vagas={v}"] = sai(dict(ndcg=m["ndcg"], **x), l=vit(L))
    return out
def lab_semanas():
    """A vitrine de hoje vira o dado de amanhã: cada regra governa a loja por doze semanas e aprende só com o que ela mesma mostrou."""
    out = {}
    for pol in ("pop", "als", "variada"):
        r = np.random.default_rng(99); R = tab(OUV[OUV[:, S] <= 4]); ja = R > 0; serie = []; bons = 0; CX = np.zeros(NI); A = AF; exp12 = np.zeros(NI)
        for s in range(1, 13):
            P = M.pop(R) if pol == "pop" else M.als(R, voltas=6); L = _mmr(R, P, .3 if pol == "variada" else 0, 2 if pol == "variada" else 0, ja)
            c = np.bincount(L.ravel(), minlength=NI); viu = r.random(L.shape) < olha(np.arange(10)); al = np.arange(N_OUV)[:, None]; ouv = viu & (r.random(L.shape) < 1 / (1 + np.exp(-(2.1 * A[al, L] - .5)))) & ~ja[al, L]
            uu, pp_ = np.nonzero(ouv); R[uu, L[uu, pp_]] = 1; ja = R > 0; bons += int((A[uu, L[uu, pp_]] > GOSTA).sum()); exp12 += c
            serie.append([int((c == 0).sum()), r4(M.gini(c)), r4(np.sort(c)[::-1][:10].sum() / c.sum()), bons])
            if s in (1, 6, 12): out[f"regra={pol}|sem={s}"] = sai(dict(fora=int((exp12 == 0).sum()), gini=M.gini(c), fatia=float(np.sort(c)[::-1][:10].sum() / c.sum()), bons=bons))
        out[f"regra={pol}|sem=12"]["serie"] = serie
    return out

TAXAS = dict(A=.060, B=.075, C=.090)
def lab_teste():
    """Duas vitrines, metade da clientela em cada uma. O efeito verdadeiro está escrito aqui; a loja só vê o sorteio."""
    out = {}
    for n, dif in itertools.product([200, 1000, 5000], ["nenhuma", "pequena"]):
        r = np.random.default_rng(1000 + n + (dif == "pequena") * 7); pa, pb = .08, .08 + (.018 if dif == "pequena" else 0); a, b = r.binomial(n, pa) / n, r.binomial(n, pb) / n; d = b - a; ep = np.sqrt(a * (1 - a) / n + b * (1 - b) / n)
        x, y = r.binomial(n, pa, 4000) / n, r.binomial(n, pb, 4000) / n; e = np.sqrt(x * (1 - x) / n + y * (1 - y) / n); pod = (np.abs(y - x) > 1.96 * e).mean()
        out[f"n={n}|dif={dif}"] = sai(dict(ta=a, tb=b, lo=d - 1.96 * ep, hi=d + 1.96 * ep, acusa=pod))
    return out
def lab_bandits():
    out = {}; p = np.array(list(TAXAS.values()))
    for est, T in itertools.product(["igual", "guloso", "egreedy", "thompson"], [300, 3000]):
        r = np.random.default_rng(77); nsim = 400; ok = np.zeros((nsim, 3)); n = np.zeros((nsim, 3)); al = np.arange(nsim); ven = np.zeros(nsim)
        for t in range(T):
            if est == "igual": a = np.full(nsim, t % 3)
            elif est == "thompson": a = r.beta(1 + ok, 1 + n - ok).argmax(1)
            else: a = np.where((n.min(1) < 5), n.argmin(1), (ok / np.maximum(n, 1) + 1e-9 * r.random((nsim, 3))).argmax(1)); a = np.where(r.random(nsim) < (.1 if est == "egreedy" else 0), r.integers(0, 3, nsim), a)
            g = r.random(nsim) < p[a]; ok[al, a] += g; n[al, a] += 1; ven += p[a]
        out[f"est={est}|visitas={T}"] = sai(dict(perdidas=float((T * p[2] - ven).mean()), naC=float((n[:, 2] / T).mean()), acertou=float(((ok / np.maximum(n, 1)).argmax(1) == 2).mean()), pior=float((n[:, 0] / T).mean())))
    return out
def lab_dados():
    """Quanto histórico é preciso? O mesmo modelo, com menos memória de cada pessoa."""
    out = {}; 
    for h, lem in itertools.product(("tudo", "doze", "quatro", "dez", "nada"), ("nao", "sim")):
        if h == "tudo": e = TR
        elif h == "doze": e = TR[TR[:, S] > CORTE - 12]
        elif h == "quatro": e = TR[TR[:, S] > CORTE - 4]
        elif h == "dez": e = np.concatenate([TR[TR[:, U] == u][-10:] for u in range(N_OUV)])
        else: e = TR[:0]
        # quem apaga também esquece o que a pessoa já ouviu, e a lista pode repetir disco; lembra=sim guarda só os números dos discos, sem data nem nota
        R = tab(e); P = M.pop(R0) if h == "nada" else M.als(R0, dobrar=R); L = M.lista(P, (R0 if lem == "sim" else R) > 0); m = M.mede(L, T0)
        out[f"hist={h}|lembra={lem}"] = sai(dict(ndcg=m["ndcg"], linhas=len(e) / N_OUV, gosta=extra(L)["gosta"]))
    return out
def lab_projeto():
    """O recomendador inteiro, montado peça por peça."""
    out = {}; k = M.cos(REP["etiquetas"])[BANDA].copy(); k[BANDA] = 0; viz = np.argsort(-k)[:8]; fas = AF[:, BANDA] > GOSTA
    for met, lam, v, es in itertools.product(["pop", "item", "als"], [0, .3], [0, 2], ["nao", "sim"]):
        P = pontos(R0, met)
        if es == "sim": P = P.astype(float); P[:, BANDA] = P[:, viz] @ k[viz] / k[viz].sum()   # quem tem zero escutas pega emprestado dos vizinhos de encarte
        L = _mmr(R0, P, lam, v, R0 > 0); GUARDA[f"proj|{met}|{lam}|{v}|{es}"] = L; m = M.mede(L, T0); b = (L == BANDA).any(1)
        out[f"met={met}|lam={lam}|vagas={v}|estreia={es}"] = sai(dict(ndcg=m["ndcg"], **extra(L), banda=int(b.sum()), fas=b[fas].mean()), l=vit(L))
    return out
def duvidas():
    """O intervalo de 95% de algumas comparações, sorteando de novo as PESSOAS da prova (2.000 vezes)."""
    r = np.random.default_rng(12); us = np.unique(NTE[:, U]); ix = np.searchsorted(us, NTE[:, U]); n = np.bincount(ix); W = r.multinomial(len(us), np.full(len(us), 1 / len(us)), 2000)
    def eq(nome): P = GUARDA[nome]; return np.bincount(ix, (NTE[:, NOTA] - np.clip(P[NTE[:, U], NTE[:, I]], 1, 5)) ** 2, len(us))
    def dif(a, b): f = lambda e: np.sqrt((W @ e) / (W @ n)); q = f(eq(a)) - f(eq(b)); return [r4(x) for x in np.quantile(q, [.025, .975])]
    def nd(nome): L = GUARDA[nome]; q = np.flatnonzero(T0.sum(1) > 0); return np.array([M.mede(L, T0, np.array([u]))["ndcg"] for u in q])
    d = nd("proj|als|0.3|2|sim") - nd("proj|pop|0|0|nao"); w = r.multinomial(len(d), np.full(len(d), 1 / len(d)), 2000) @ d / len(d)
    return dict(notas=len(NTE), pessoas=len(us), vizinhos=dif("viz|disco|20|sim|sim", "media"), svd=dif("fat|svd|8|muita", "media"), vitrine=[r4(x) for x in np.quantile(w, [.025, .975])])

def juca_ficha():
    o = OUV[OUV[:, U] == JUCA]; n = NT[NT[:, U] == JUCA]; return dict(u=JUCA, ouviu=[[int(i), int(s)] for i, s in o[:, [I, S]]], notas=[[int(i), int(x)] for i, x in n[:, [I, NOTA]]], antes=[int(i) for i in np.flatnonzero(mundo()["antes"][JUCA] > GOSTA)], depois=[int(i) for i in np.flatnonzero(mundo()["depois"][JUCA] > GOSTA)])

def gerar():
    viz, base = lab_vizinhos()
    d = dict(discos=[dict(t=d["t"], b=d["b"], a=d["ano"], g=d["g"], d={"pt": d["pt"], "en": d["en"]}) for d in D], conh=[int(x) for x in CONH], juca=juca_ficha(), parecidos=parecidos(), bases=base,
                resumo=dict(eventos=len(E), ouviu=len(OUV), comprou=int(E[:, COMPROU].sum()), notas=len(NT), densidade=r4(len(OUV) / N_OUV / NI), densnotas=r4(len(NT) / N_OUV / NI)),
                labs=dict(sinais=lab_sinais(), regras=lab_regras(), conteudo=lab_conteudo(), vizinhos=viz, fatores=lab_fatores(), ordem=lab_ordem(), negativos=lab_negativos(), frio=lab_frio(), perguntas=lab_perguntas(), lancamento=lab_lancamento(), funil=lab_funil(), modelos=lab_modelos(), variar=lab_variar(), semanas=lab_semanas(), teste=lab_teste(), bandits=lab_bandits(), dados=lab_dados(), projeto=lab_projeto()))
    d["duvidas"] = duvidas(); return d

def difere(a, b, onde=""):
    if isinstance(a, dict): return [x for k in {*a, *b} for x in (difere(a[k], b[k], f"{onde}/{k}") if k in a and k in b else [f"{onde}/{k}"])] if isinstance(b, dict) else [onde]
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return [] if abs(a - b) <= max(.02, .05 * abs(a)) else [f"{onde}: {a} x {b}"]
    return []   # listas de nomes podem trocar de ordem entre versões do NumPy quando há empate

if __name__ == "__main__":
    f = RAIZ / "conteudo" / "medidas.json"; novo = json.loads(json.dumps(gerar(), ensure_ascii=False))
    if "--conferir" in sys.argv:
        d = difere(json.loads(f.read_text(encoding="utf-8")), novo); print("\n".join(d[:20]) or "medidas.json confere"); sys.exit(bool(d))
    f.write_text(json.dumps(novo, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); print(f"medidas.json: {f.stat().st_size // 1024} KB")
