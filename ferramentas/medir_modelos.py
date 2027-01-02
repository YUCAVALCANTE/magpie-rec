"""Duas torres e SASRec em PyTorch, sobre a mesma base e o mesmo corte no tempo. Roda uma vez, fora do CI (pede torch):
  python3 ferramentas/medir_modelos.py     escreve ferramentas/dados/modelos.json
Tarefa: dado o que a pessoa ouviu até ali, adivinhar o PRÓXIMO disco que ela ouve (semanas 22 a 26)."""
import json, pathlib, sys
import numpy as np, torch
import torch.nn as nn
PASTA = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(PASTA / "dados"))
from loja import *; import metodos as M
torch.set_num_threads(2); D = discos(); NI = len(D); E = eventos(); O = E[E[:, OUVIU] == 1]; VOC = sorted({e for d in D for e in d["e"]})
ATR = torch.tensor([[w in d["e"] for w in VOC] + [d["g"] == g for g in range(8)] + [d["x"], d["y"]] for d in D], dtype=torch.float32)
SEQ = {u: [(int(i), int(s)) for i, s in O[O[:, U] == u][:, [I, S]]] for u in range(N_OUV)}; L = 12
tr, te = [], []
for u, q in SEQ.items():
    for t in range(1, len(q)):
        h = [i for i, _ in q[:t]]; (tr if q[t][1] <= 21 else te).append((u, h, q[t][0]))
def pad(hs): return torch.tensor([([NI] * L + h)[-L:] for h in hs])
class Torres(nn.Module):
    """torre da pessoa: a média do que ela ouviu; torre do disco: número do disco + etiquetas. A nota é o produto interno."""
    def __init__(s, k=32): super().__init__(); s.e = nn.Embedding(NI + 1, k, padding_idx=NI); s.a = nn.Linear(ATR.shape[1], k); s.p = nn.Sequential(nn.Linear(k, 64), nn.ReLU(), nn.Linear(64, k)); s.d = nn.Sequential(nn.Linear(k, 64), nn.ReLU(), nn.Linear(64, k)); s.b = nn.Parameter(torch.zeros(NI))
    def forward(s, h): m = (h < NI).float().unsqueeze(-1); x = s.e(h) + torch.cat([s.a(ATR), torch.zeros(1, s.e.embedding_dim)])[h]; x = (x * m).sum(1) / m.sum(1); return s.p(x) @ s.d(s.e.weight[:NI] + s.a(ATR)).T + s.b
class SASRec(nn.Module):
    """atenção sobre a sequência: a ordem do que foi ouvido conta"""
    def __init__(s, k=32): super().__init__(); s.e = nn.Embedding(NI + 1, k, padding_idx=NI); s.pos = nn.Embedding(L, k); s.t = nn.TransformerEncoder(nn.TransformerEncoderLayer(k, 2, 64, .3, batch_first=True), 1, enable_nested_tensor=False); s.b = nn.Parameter(torch.zeros(NI))
    def forward(s, h):
        masc = torch.triu(torch.ones(L, L, dtype=bool), 1); x = s.e(h) + s.pos(torch.arange(L)); x = s.t(x, mask=masc, src_key_padding_mask=None); return x[:, -1] @ s.e.weight[:NI].T + s.b
def treina(rede, ep, wd, sem):
    torch.manual_seed(sem); m = rede(); o = torch.optim.AdamW(m.parameters(), 3e-3, weight_decay=wd); H = pad([h for _, h, _ in tr]); Y = torch.tensor([y for *_, y in tr])
    for _ in range(ep):
        for t in torch.randperm(len(Y)).split(128): o.zero_grad(); nn.functional.cross_entropy(m(H[t]), Y[t], label_smoothing=.05).backward(); o.step()
    m.eval(); return m, sum(p.numel() for p in m.parameters())
def nota(P):   # P: pontos (casos de teste x discos)
    for a, (_, h, _) in enumerate(te): P[a, h] = -1e9
    r = (P > P[np.arange(len(te)), [y for *_, y in te]][:, None]).sum(1); return dict(r10=round(float((r < 10).mean()), 4), ndcg=round(float(np.where(r < 10, 1 / np.log2(r + 2), 0).mean()), 4))
def main():
    R = np.zeros((N_OUV, NI)); e = O[O[:, S] <= 21]; R[e[:, U], e[:, I]] = 1; us = [u for u, *_ in te]; X = np.zeros((len(te), NI))
    for a, (_, h, _) in enumerate(te): X[a, h] = 1
    out = {"met=pop": dict(m=dict(**nota(np.tile(R.sum(0), (len(te), 1))), numeros=NI)), "met=als": dict(m=dict(**nota(M.als(R, dobrar=X)), numeros=(N_OUV + NI) * 12))}
    H = pad([h for _, h, _ in te])
    for n, c, ep, wd in (("torres", Torres, 12, .05), ("sasrec", SASRec, 20, .05)):
        ms = []
        for s in range(3):   # três treinos, média
            m, q = treina(c, ep, wd, s); ms.append(nota(m(H).detach().numpy().copy()))
        print(n, ms); out[f"met={n}"] = dict(m=dict(r10=round(np.mean([x["r10"] for x in ms]), 4), ndcg=round(np.mean([x["ndcg"] for x in ms]), 4), numeros=q))
    (PASTA / "dados/modelos.json").write_text(json.dumps(out)); print(len(tr), len(te), json.dumps(out, indent=1))
if __name__ == "__main__": main()
