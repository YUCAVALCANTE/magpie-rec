"""Os métodos do jogo em versões curtas de NumPy, feitas para serem lidas. Todas devolvem uma tabela de pontos (ouvintes x discos)."""
import numpy as np

def pop(R): return np.tile(R.sum(0), (len(R), 1)).astype(float)
def cos(A, B=None):
    B = A if B is None else B; n = lambda M: M / np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9)
    return n(A) @ n(B).T
def perfil(R, X): return cos(R @ X, X)
def itemknn(R, k=20, enc=6):
    C = R.T @ R; s = np.sqrt(np.maximum(np.diag(C), 1e-9)); W = C / np.outer(s, s) * (C / (C + enc)); np.fill_diagonal(W, 0)
    corte = -np.sort(-W, 1)[:, [k - 1]]; return R @ np.where(W >= corte, W, 0).T
def userknn(R, k=40):
    W = cos(R); np.fill_diagonal(W, 0); corte = -np.sort(-W, 1)[:, [k - 1]]; return np.where(W >= corte, W, 0) @ R
def als(R, k=12, reg=8., alfa=6., voltas=12, sem=7, dobrar=None):
    r = np.random.default_rng(sem); V = r.normal(0, .1, (R.shape[1], k)); C = alfa * R; I = reg * np.eye(k)
    def lado(C, V): G = V.T @ V + I; return np.stack([np.linalg.solve(G + (V.T * c) @ V, V.T @ (c + (c > 0))) for c in C])
    for _ in range(voltas): U = lado(C, V); V = lado(C.T, U)
    U = lado(C if dobrar is None else alfa * dobrar, V); return U @ V.T
def bpr(R, k=12, passo=.06, reg=.02, epocas=60, tipo="sorteio", vistos=None, sem=7):
    """BPR: o disco ouvido tem de ficar acima do não ouvido. tipo = de onde sai o não ouvido:
    sorteio (qualquer disco), famosos (em proporção à fama) ou vistos (estava na vitrine daquela pessoa, ela viu e não ouviu)"""
    r = np.random.default_rng(sem); nu, ni = R.shape; U = r.normal(0, .1, (nu, k)); V = r.normal(0, .1, (ni, k)); b = np.zeros(ni); us, is_ = np.nonzero(R)
    p = np.ones(ni) if tipo == "sorteio" else R.sum(0) + 1e-9; p = p / p.sum()
    q = None if tipo != "vistos" else vistos * (R == 0); tem = None if q is None else q.sum(1) > 0; ac = None if q is None else np.cumsum(q / np.maximum(q.sum(1, keepdims=True), 1), 1)
    for e in range(epocas):
        o = r.permutation(len(us)); j = r.choice(ni, len(us), p=p)
        if q is not None: j = np.where(tem[us], np.minimum((ac[us] < r.random((len(us), 1))).sum(1), ni - 1), r.integers(0, ni, len(us)))
        for t in np.array_split(o, max(1, len(o) // 256)):
            u, i, jj = us[t], is_[t], j[t]; ok = R[u, jj] == 0; u, i, jj = u[ok], i[ok], jj[ok]
            g = 1 / (1 + np.exp(((U[u] * (V[i] - V[jj])).sum(1) + b[i] - b[jj])))[:, None]
            dU = g * (V[i] - V[jj]) - reg * U[u]; dV = g * U[u]
            np.add.at(U, u, passo * dU); np.add.at(V, i, passo * (dV - reg * V[i])); np.add.at(V, jj, passo * (-dV - reg * V[jj])); np.add.at(b, i, passo * g[:, 0]); np.add.at(b, jj, -passo * g[:, 0])
    return U @ V.T + b
def svd_notas(u, i, n, nu, ni, k=8, reg=.1, passo=.02, epocas=60, sem=7):
    """O “SVD” da Netflix e do Surprise: média + viés da pessoa + viés do disco + fatores, treinado só nas notas que existem."""
    r = np.random.default_rng(sem); mu = n.mean(); bu, bi = np.zeros(nu), np.zeros(ni); U, V = r.normal(0, .1, (nu, k)), r.normal(0, .1, (ni, k))
    for e in range(epocas):
        for t in np.array_split(r.permutation(len(u)), max(1, len(u) // 32)):
            a, b = u[t], i[t]; er = (n[t] - mu - bu[a] - bi[b] - (U[a] * V[b]).sum(1))[:, None]
            dU, dV = er * V[b] - reg * U[a], er * U[a] - reg * V[b]
            np.add.at(bu, a, passo * (er[:, 0] - reg * bu[a])); np.add.at(bi, b, passo * (er[:, 0] - reg * bi[b])); np.add.at(U, a, passo * dU); np.add.at(V, b, passo * dV)
    return mu + bu[:, None] + bi + U @ V.T
def als_notas(u, i, n, nu, ni, k=8, reg=.1, voltas=15, sem=7):
    r = np.random.default_rng(sem); mu = n.mean(); bu, bi = np.zeros(nu), np.zeros(ni)
    for _ in range(10):
        bu = np.bincount(u, n - mu - bi[i], nu) / (np.bincount(u, minlength=nu) + 2); bi = np.bincount(i, n - mu - bu[u], ni) / (np.bincount(i, minlength=ni) + 2)
    e = n - mu - bu[u] - bi[i]; U, V = r.normal(0, .1, (nu, k)), r.normal(0, .1, (ni, k))
    def lado(a, b, Y, q):
        X = np.zeros((q, k))
        for x in range(q):
            m = a == x
            if m.any(): Z = Y[b[m]]; X[x] = np.linalg.solve(Z.T @ Z + reg * m.sum() * np.eye(k) + 1e-6 * np.eye(k), Z.T @ e[m])
        return X
    for _ in range(voltas): U = lado(u, i, V, nu); V = lado(i, u, U, ni)
    return mu + bu[:, None] + bi + U @ V.T

# ---------- a lista e as medidas ----------
def lista(P, ja, n=10): P = np.where(ja, -np.inf, P); return np.argsort(-P, 1, kind="stable")[:, :n]
def mede(L, quer, quem=None):
    """precision, recall, NDCG e MAP nos lugares da lista; quer = tabela de sim ou não"""
    quem = np.flatnonzero(quer.sum(1) > 0) if quem is None else quem; L = L[quem]; q = quer[quem]; n = L.shape[1]
    h = np.take_along_axis(q, L, 1).astype(float); tot = q.sum(1); d = 1 / np.log2(np.arange(n) + 2); ideal = np.array([d[:min(n, t)].sum() for t in tot])
    pr = h.cumsum(1) / np.arange(1, n + 1)
    return dict(p10=h.mean(), r10=(h.sum(1) / tot).mean(), ndcg=(h @ d / ideal).mean(), map=((pr * h).sum(1) / np.minimum(tot, n)).mean())
def gini(c): c = np.sort(np.asarray(c, float)); n = len(c); return float((2 * np.arange(1, n + 1) - n - 1) @ c / (n * c.sum()))
def mmr(P, sim, n=10, lam=.5, corte=40):
    """reordena: a cada lugar, pontos altos menos o parecido com o que já entrou"""
    Ls = []
    for p in P:
        c = np.argsort(-p, kind="stable")[:corte]; c = c[np.isfinite(p[c])]; x = p[c]; x = (x - x.min()) / (np.ptp(x) + 1e-9); dentro = []; livre = list(range(len(c)))
        while len(dentro) < n:
            s = [(1 - lam) * x[j] - lam * max((sim[c[j], c[k]] for k in dentro), default=0) for j in livre]; j = livre.pop(int(np.argmax(s))); dentro.append(j)
        Ls.append(c[dentro])
    return np.array(Ls)
