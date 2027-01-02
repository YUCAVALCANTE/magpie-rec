"""Magpie.rec: peças para escrever o conteúdo das missões em Python (PT e EN lado a lado).
Os arquivos ato1.py … ato4.py usam estas funções; gerar_conteudo.py junta tudo em conteudo/jogo.json.

O código das missões é escrito uma vez, com nomes em português, dentro de cod(...). A versão em inglês sai do
glossário abaixo, palavra por palavra (distancia_exata vira distance_exact). Comentários e frases vão entre «português|inglês».
ferramentas/conferir_codigo.py roda os dois idiomas."""
import keyword, re, builtins

GLOSS = dict(x.split("=") for x in """
bloqueada=blocked bloqueadas=blocked_ones gostou=liked ja=already ordenados=ranked usadas=used amostras=samples boa=good certos=right_ones chute=guess clicou=clicked colaborativo=collaborative conteudo=content exponencial=exponential fundo=bottom hibrido=hybrid justa=fair leque=fan lote=batch meio=half misturar=blend olha=looks outro=other reordenar=rerank trocada=swapped varia=varies cima=top contrario=opposite dele=theirs dela=theirs diminui=shrinks medidas=measures perfeita=perfect queria=wanted vera=vera pontuar=score sozinho=alone silencio=silence acertos=hits alvo=target alvos=targets amostra=sample antes=before apagar=erase atual=current avaliar=evaluate base=base bom=good bons=good_ones cada=each candidatos=candidates candidato=candidate cesta=basket cestas=baskets chance=chance cheio=full cheia=full
cliques=clicks clique=click cobertura=coverage coluna=column colunas=columns comum=common comuns=shared confianca=confidence conjunto=itemset conjuntos=itemsets conta=count contar=count contagem=counts cosseno=cosine corte=cutoff dado=given dados=data de=of da=of do=of
depois=after desconta=discount descontar=discount desconto=discount descricao=description diferenca=difference disco=record discos=records distintos=distinct diversa=diverse diversidade=diversity dono=owner e=and em=in encolhe=shrinks encolhida=shrunk erro=error erros=errors escala=scale escolher=choose escolhe=picks escolhidos=chosen
escutas=listens escuta=listen etiquetas=tags etiqueta=tag exemplo=example explicar=explain faixa=interval falhas=failures fator=factor fatores=factors fatia=share fica=stays fora=outside frequentes=frequent futuro=future ganho=gain genero=genre generos=genres gini=gini gosto=taste
grupo=group historico=history ideal=ideal igual=equal iguais=same indice=index item=item itens=items janela=window juntos=together k=k lado=side limite=limit linha=row linhas=rows lista=ranking listas=rankings lugar=slot lugares=slots lojas=stores loja=store
maior=highest mais=most matriz=matrix media=mean_of medias=means medida=metric medir=measure melhor=best menor=lowest menos=minus minimo=minimum mistura=blend modelo=model montar=build motivo=reason muitos=many nao=not negativo=negative negativos=negatives nome=name nomes=names norma=norm nota=rating notas=ratings novo=new nova=new
numero=number numeros=numbers ordem=order ordenar=rank_all ouvidos=heard ouvido=heard ouviu=heard ouvinte=listener ouvintes=listeners par=pair pares=pairs parecenca=similarity parecidos=similar parecido=similar partes=parts passado=past passo=step passos=steps perda=loss perfil=profile perto=near pessoa=person pessoas=people peso=weight pesos=weights pior=worst podar=prune
pontos=points ponto=point popular=popular populares=popular_list posicao=position posicoes=positions precisao=precision previsao=prediction prever=predict primeiros=first probabilidade=probability produto=product qual=which quantos=how_many quem=who recibo=receipt recibos=receipts referencia=baseline regra=rule regras=rules regular=regularization resto=rest resultado=result resultados=results
rodada=round rodadas=rounds raiz=root semana=week semanas=weeks semente=seed sem=without sinal=signal sinais=signals sobra=left_over soma=total_of somar=add_up sortear=draw sorteio=draw suporte=support tamanho=size taxa=rate taxas=rates tempo=time teste=test testes=tests tirar=remove todas=all_of todos=all_of total=total treino=train troca=swap ultima=last ultimo=last
uteis=useful uns=some um=one dois=two tres=three valor=value valores=values vaga=free_slot vagas=free_slots variedade=variety vazio=empty vazia=empty vender=sell vendas=sales venda=sale vetor=vector vetores=vectors vezes=times vistas=views vistos=seen visto=seen visitas=visits vitrine=window vitrines=windows vizinho=neighbour vizinhos=neighbours voltas=rounds bandas=bands banda=band consulta=query torre=tower torres=towers
maximo=maximum dobrar=fold ajustar=fit com=with conhecidas=known conhecidos=known dentro=inside ate=up_to parar=stop centrar=center centradas=centered centrada=centered positivo=positive positivos=positives vence=wins uso=usage lembra=remembers memoria=memory compras=purchases compra=purchase no=in na=in por=per para=to ou=or falta=missing estimar=estimate fama=fame relevantes=relevant relevante=relevant
novidade=novelty ganhos=gains dividir=split mostrar=show mostrado=shown mostrados=shown guardar=store guardado=stored guardados=stored explicacao=explanation unicos=unique nunca=never sempre=always tem=has tudo=everything alguem=someone metade=half entrada=entry saida=output tabela=table chave=key frases=phrases texto=text textos=texts palavra=word palavras=words frequencia=frequency idf=idf tf=tf
pedidos=orders pedido=order caminho=path celula=cell celulas=cells regiao=region regioes=regions sondas=probes centro=center centros=centers alfa=alpha confia=trust repete=repeats atraso=delay anos=years idade=age consentiu=agreed dias=days dia=day hoje=today velhos=old registros=entries registro=entry cafe=coffee pao=bread filtro=filter_paper agulha=needle sacola=bag
cliente=customer clientes=customers pedir=ask zero=zero cair=drop quer=wants bloqueados=blocked bloqueado=blocked gerar=generate variada=varied primeira=first primeiro=first acha=finds achou=found achar=find maiores=highest menores=lowest meia=half empates=ties empate=tie nenhum=none pequena=small pequeno=small grande=large
""".split())
# palavras que já valem nos dois idiomas
IGUAIS = set(keyword.kwlist) | set(dir(builtins)) | set("""nA nB pA pB np numpy array dot sqrt argsort argmin argmax argpartition linalg norm axis mean sum abs max min round astype int8 float32 float64 zeros ones where arange isclose allclose shape clip log log2 log10 exp T linspace random default_rng normal beta choice uniform integers stack vstack hstack column_stack tolist size ndim concatenate unique cumsum eye solve svd full_matrices outer sign isnan nan nanmean full any all nonzero flatnonzero fill_diagonal ravel reshape copy newaxis inf isin keepdims True False None maximum minimum dtype errstate divide invalid ignore flip sort
Counter defaultdict itertools combinations permutations chain collections math heapq json re key reverse lower upper strip split join items keys values get pop insert remove extend append add index count find update setdefault union intersection issubset most_common self test py csv env os main
q x y z i j k n m d r s v p b c w u t g f ef M X W C A B Q R P U V I D E G H K L N O S Z dcg idcg ndcg bpr als svd knn mmr rmse sigma lr lam reg mu bu bi pu qi cos lift gini ids id ok a o
default diag rng thompson beta default_rng fit groupby iloc permutation sgd start pandas read_csv surprise Dataset load_from_df Reader rating_scale model_selection accuracy build_full_trainset""".split())
_ID = re.compile(r"(?<![0-9])[A-Za-zÀ-ÿ_][A-Za-zÀ-ÿ_0-9]*")
FALTAM = set()

def _palavra(w):

    if w in GLOSS: return GLOSS[w]
    if w.lower() in GLOSS: g = GLOSS[w.lower()]; return g.upper() if w.isupper() and len(w) > 1 else g[0].upper() + g[1:] if w[0].isupper() else g
    return None

def _nome(m, avisa=True):
    w = m.group(0)
    if w in IGUAIS: return w
    t = _palavra(w)
    if t: return t
    sai = []
    for p in re.split(r"(_|\d+)", w):
        if not p or p == "_" or p.isdigit(): sai.append(p); continue
        t = _palavra(p) if p not in ("test",) else p
        if t is None:
            if avisa and p not in IGUAIS and p.lower() not in IGUAIS: FALTAM.add(p)
            t = p
        sai.append(t)
    return "".join(sai)

def traduz(src, avisa=True):
    """Só o código; o que está em «pt|en» já vem escrito nos dois idiomas. O que está entre aspas fica como está: os nomes dos discos são os mesmos nos dois."""
    partes = re.split(r"(«[^»]*»|\"[^\"\n]*\"|'[^'\n]*')", src)
    return "".join(p[1:-1].split("|")[1] if p.startswith("«") else p if p[:1] in "\"'" else _ID.sub(lambda m: _nome(m, avisa), p) for p in partes)

def cod(src):
    if isinstance(src, dict): return src
    src = src.strip("\n")
    return {"pt": re.sub(r"«([^|»]*)\|[^»]*»", r"\1", src), "en": traduz(src)}

def L(pt, en):
    """Texto nos dois idiomas. Dentro de `crases`, o código pode ficar em português nos dois: o inglês é traduzido pelo glossário."""
    return {"pt": pt, "en": re.sub(r"`([^`]+)`", lambda m: "`" + traduz(m.group(1), False) + "`", en)}

# ---------- contextos ----------
def codigo(arquivo, src): return {"tipo": "codigo", "arquivo": cod(arquivo), "codigo": cod(src)}
def saida(pt, en=None, titulo=None): return {"tipo": "saida", "texto": L(pt, en) if en else cod(pt), **({"titulo": titulo} if titulo else {})}
def tabela(colunas, linhas, legenda=None): return {"tipo": "tabela", "colunas": colunas, "linhas": linhas, **({"legenda": legenda} if legenda else {})}
def nota(texto, titulo=None): return {"tipo": "nota", "texto": texto, **({"titulo": titulo} if titulo else {})}

# ---------- exercícios ----------
def _base(tipo, enunciado, explica, pistas, contexto=None, **extra):
    assert len(pistas) == 2, enunciado
    d = {"tipo": tipo, "enunciado": enunciado, "explica": explica, "pistas": pistas}
    if contexto: d["contexto"] = contexto if isinstance(contexto, list) else [contexto]
    d.update({k: v for k, v in extra.items() if v is not None})
    return d

_giro = [0]

def _girar(opcoes):
    """Põe a certa numa posição que gira (A, B, C, A...), mantendo a ordem das erradas.
    Sem isso, quem escreve tende a pôr a certa sempre no começo."""
    certa = next(o for o in opcoes if o[1])
    erradas = [o for o in opcoes if not o[1]]
    alvo = _giro[0] % len(opcoes)
    _giro[0] += 1
    return erradas[:alvo] + [certa] + erradas[alvo:]

def escolha(enunciado, opcoes, explica, pistas, contexto=None, apoio=None):
    """opcoes = [(texto, certa, porque)]: exatamente uma certa; o porquê aparece quando a pessoa escolhe aquela ficha."""
    assert sum(1 for o in opcoes if o[1]) == 1, enunciado
    opcoes = _girar(opcoes)
    return _base("escolha", enunciado, explica, pistas, contexto, apoio=apoio,
                 opcoes=[{"texto": t, "certa": c, "porque": p} for t, c, p in opcoes])

def multipla(enunciado, opcoes, explica, pistas, contexto=None, apoio=None):
    """opcoes = [(texto, certa)]"""
    assert any(c for _, c in opcoes) and not all(c for _, c in opcoes), enunciado
    return _base("multipla", enunciado, explica, pistas, contexto, apoio=apoio, opcoes=[{"texto": t, "certa": c} for t, c in opcoes])

def classificar(enunciado, categorias, itens, explica, pistas, contexto=None, apoio=None):
    """categorias = [(id, nome)]; itens = [(texto, id)]"""
    ids = {c[0] for c in categorias}
    assert all(i[1] in ids for i in itens), enunciado
    return _base("classificar", enunciado, explica, pistas, contexto, apoio=apoio,
                 categorias=[{"id": i, "nome": n} for i, n in categorias], itens=[{"texto": t, "cat": c} for t, c in itens])

def ordenar(enunciado, itens, explica, pistas, contexto=None, apoio=None):
    """itens já na ordem certa; o jogo embaralha"""
    return _base("ordenar", enunciado, explica, pistas, contexto, apoio=apoio, itens=itens)

def numero(enunciado, resposta, explica, pistas, contexto=None, unidade=None, tolerancia=0.05, rotulo=None, dica_erro=None, apoio=None):
    return _base("numero", enunciado, explica, pistas, contexto, apoio=apoio, resposta=resposta, unidade=unidade, tolerancia=tolerancia,
                 rotulo=rotulo, dicaErro=dica_erro)


def cacar(enunciado, arquivo, src, alvos, explica, pistas, porques=None, contexto=None):
    """Marcar linhas do código. alvos = trechos (em português) que identificam cada linha certa; porques = {trecho: por que não é essa}."""
    c = cod(src); pt, en = c["pt"].split("\n"), c["en"].split("\n"); assert len(pt) == len(en)
    def onde(t):
        q = [i for i, l in enumerate(pt) if t in l]; assert len(q) == 1, (t, q); return q[0]
    return _base("cacar", enunciado, explica, pistas, contexto, arquivo=cod(arquivo), linhas=[a if a == b else {"pt": a, "en": b} for a, b in zip(pt, en)], alvos=sorted(onde(a) for a in alvos),
                 porques={str(onde(k)): v for k, v in (porques or {}).items()} or None)

def op(v, pt, en=None): return {"v": v, "t": L(pt, en or pt)}
def param(id, rot, ops, ini=None, nota=None, curto=None):
    d = {"id": id, "rot": rot, "ops": ops}
    if ini is not None: d["ini"] = ini
    if nota: d["nota"] = nota
    if curto: d["curto"] = curto
    return d
def meta(texto, m, op, x, porque=None, com=None):
    """com = em que configurações a última rodada vale: {"campo": ["valor", ...]}."""
    return {"t": texto, "m": m, "op": op, "x": x, **({"porque": porque} if porque else {}), **({"com": com} if com else {})}
def prever(q, ops, certa, fim, quando=None):
    """quando = a configuração em que a previsão se confere; sem ela, a conferência sai na primeira rodada."""
    return {"q": q, "ops": ops, "certa": certa, "fim": fim, **({"quando": quando} if quando else {})}
def bancada(enunciado, lab, campos, colunas, solucao, explica, pistas, metas=None, cobrir=None, cobrirTx=None, prever=None, fixos=None, contexto=None, lista=None, legenda=None):
    """solucao = lista de configurações para rodar, na ordem; a última precisa cumprir todas as metas."""
    assert metas or cobrir; assert not cobrir or cobrirTx
    return _base("bancada", enunciado, explica, pistas, contexto, lab=lab, campos=campos, colunas=colunas, solucao=solucao, metas=metas or [], cobrir=cobrir, cobrirTx=cobrirTx, prever=prever, fixos=fixos or {}, lista=lista, legenda=legenda)

# ---------- exercícios da loja de discos (js/jogo/tipos.js) ----------
def disco(t, b, g, p, ja=False, novo=False, fam=False):
    """Um disco da caixa no exercício da vitrine. p = aposta do método, de 0 a 1."""
    return {"t": t, "b": b, "g": GEN[g], "p": p, **({"ja": 1} if ja else {}), **({"novo": 1} if novo else {}), **({"fam": 1} if fam else {})}
GEN = {k: (k if k == v else {"pt": k, "en": v}) for k, v in dict(samba="samba", forró="forró", rock="rock", jazz="jazz", eletrônica="electronic", MPB="MPB", brega="brega", rap="rap").items()}
def noticia(pt, en, assunto, topic, p, capa):
    return {"t": L(pt, en), "b": "", "g": L(assunto, topic), "p": p, "cap": capa}
def quer(texto, m, op, x, porque=None, d=None): return {"t": texto, "m": m, "op": op, "x": x, **({"porque": porque} if porque else {}), **({"d": d} if d is not None else {})}
def vitrine(enunciado, cands, lugares, metas, solucao, explica, pistas, ini=None, contexto=None, nomes=None):
    """nomes = palavras da tela quando o caso não é a loja de discos. metas = quer(texto, acerto|generos|maxgen|novos|fam|ja|bandas|lugar, op, x); solucao = posições dos discos em cands, na ordem da vitrine."""
    return _base("vitrine", enunciado, explica, pistas, contexto, cands=cands, lugares=lugares, metas=metas, ini=ini or [], solucao=solucao, nomes=nomes)
def podar(enunciado, conj, minimo, explica, pistas, contexto=None, nomes=None):
    """conj = [(letras, [nomes], compras)]"""
    return _base("podar", enunciado, explica, pistas, contexto, conj=[{"k": k, "i": i, "n": n} for k, i, n in conj], min=minimo, nomes=nomes)
def conta(r, tol=.01, un=None, porque=None): return {"r": r, "tol": tol, **({"un": un} if un else {}), **({"porque": porque} if porque else {})}
def tabelar(enunciado, colunas, linhas, explica, pistas, legenda=None, porque=None, contexto=None):
    """linhas = [(rótulo, [valor solto ou conta(resposta)])]"""
    return _base("tabelar", enunciado, explica, pistas, contexto, colunas=colunas, linhas=[{"rot": r, "v": v} for r, v in linhas], legenda=legenda, porque=porque)
def vizinhos(enunciado, discos, pessoas, alvo, k, explica, pistas, porque=None, contexto=None):
    """pessoas = [(nome, [notas ou None])]; a primeira é quem recebe a sugestão; alvo = coluna a prever"""
    return _base("vizinhos", enunciado, explica, pistas, contexto, discos=discos, pessoas=[{"n": n, "v": v} for n, v in pessoas], alvo=alvo, k=k, porque=porque)
def fatores(enunciado, discos, media, erro, solucao, explica, pistas, contexto=None):
    """discos = [(nome, [números do disco], nota dada ou None)]; solucao = números da pessoa"""
    return _base("fatores", enunciado, explica, pistas, contexto, discos=[{"t": t, "f": f, "n": n} for t, f, n in discos], media=media, erro=erro, solucao=solucao)
def perguntar(enunciado, perguntas, total, maximo, sobrar, solucao, explica, pistas, porque_sensivel=None, contexto=None, nomes=None):
    """perguntas = [(pergunta, resposta, [discos que continuam possíveis], sensível?)]; solucao = posições"""
    return _base("perguntar", enunciado, explica, pistas, contexto, perguntas=[{"q": p[0], "r": p[1], "s": p[2], **({"sensivel": 1} if len(p) > 3 and p[3] else {})} for p in perguntas], total=total, max=maximo, meta=sobrar, porqueSensivel=porque_sensivel, solucao=solucao, nomes=nomes)
def semanas(enunciado, discos, lugares, n, visitas, metas, solucao, explica, pistas, sinais=False, contexto=None, nomes=None):
    """discos = [(nome, gosto verdadeiro, cliques de partida, é o da Banda?)]; metas = quer(texto, vendas|nunca|maior, op, x); solucao = {vagas, sinal}"""
    return _base("semanas", enunciado, explica, pistas, contexto, discos=[{"t": d[0], "a": d[1], "c": d[2], **({"meu": 1} if len(d) > 3 and d[3] else {})} for d in discos], lugares=lugares, semanas=n, visitas=visitas, sinais=1 if sinais else None, metas=metas, solucao=solucao, nomes=nomes)
def bandit(enunciado, taxas, visitas, bloco, semente, solucao, explica, pistas, contexto=None):
    """solucao = a ordem das vitrines em que cada bloco de visitas é gasto"""
    return _base("bandit", enunciado, explica, pistas, contexto, taxas=taxas, visitas=visitas, bloco=bloco, semente=semente, solucao=solucao)

def caso(nome, depois="", antes="", espera="passa", porque=None):
    return {"nome": nome, "antes": cod(antes), "depois": cod(depois), "espera": espera, **({"porque": porque} if porque else {})}

def python(enunciado, arquivo, inicial, casos, solucao, explica, pistas, fixo=None, contexto=None, pacotes=None):
    """A pessoa escreve Python de verdade. fixo = (arquivo, código) só para ler; se o caso precisar dele, vai em `antes`."""
    return _base("codigo", enunciado, explica, pistas, contexto, arquivo=cod(arquivo), inicial=cod(inicial), casos=casos, solucao=cod(solucao),
                 fixo={"arquivo": cod(fixo[0]), "codigo": cod(fixo[1])} if fixo else None, pacotes=pacotes or (["numpy"] if "import numpy" in solucao else None))

def termo(t, d): return {"t": t, "d": d}

def missao(id, titulo, quem, abertura, ideia, termos, etapas, transf, regra, revisao, desafio=False, mostra=None):
    """mostra = quem aparece no pôster da abertura, no lugar da capa do mundo: vera, juca, banda ou magpie"""
    assert quem in ("magpie", "vera", "juca", "banda")
    assert len(etapas) == 2 and all(r["tipo"] == "escolha" for r in revisao) and revisao, id
    d = {"id": id, "mundo": int(id[1:3]), "titulo": titulo, "quem": quem, "abertura": abertura, "ideia": ideia, "termos": termos,
         "etapas": etapas, "transf": transf, "regra": regra, "revisao": revisao}
    if desafio: d["desafio"] = True
    if mostra: assert mostra != quem; d["mostra"] = mostra
    return d

# ---------- mapa ----------
ATOS = [
    {"nome": L("Lado A", "Side A"), "frase": L("Conhecer o freguês e a loja", "Getting to know the customer and the store")},
    {"nome": L("Faixa", "Track"), "frase": L("Aprender com muitos ouvintes", "Learning from many listeners")},
    {"nome": L("Lado B", "Side B"), "frase": L("Servir bem, com cuidado", "Serving well, with care")},
    {"nome": L("Bis", "Encore"), "frase": L("Explicar, pedir licença e entregar", "Explain, ask permission and deliver")},
]
MUNDOS = [
    (1, "Counter", L("Item, pessoa, contexto e sinal: o que a loja sabe de verdade", "Item, person, context and signal: what the store really knows")),
    (2, "Pairs", L("O que sai junto no caixa: Apriori, suporte, confiança e lift", "What goes together at the register: Apriori, support, confidence and lift")),
    (3, "Liner Notes", L("Recomendar pela descrição: atributos, TF-IDF e perfil", "Recommending by description: attributes, TF-IDF and profiles")),
    (4, "Neighbours", L("Gente de gosto parecido: filtragem colaborativa e KNN", "People with similar taste: collaborative filtering and KNN")),
    (5, "Hidden Grooves", L("Fatoração de matrizes: SVD, ALS e fatores latentes", "Matrix factorization: SVD, ALS and latent factors")),
    (6, "Order", L("A ordem da vitrine: BPR, NDCG e corte no tempo", "The order of the window: BPR, NDCG and time split")),
    (7, "First Visit", L("Início frio (cold start): gente nova e disco novo", "Cold start: new people and new records")),
    (8, "Two Towers", L("Milhares de discos num piscar: duas torres e SASRec", "Thousands of records in a blink: two towers and SASRec")),
    (9, "Echo Chamber", L("Popularidade, bolha, diversidade e quem nunca aparece", "Popularity, bubbles, diversity and who never shows up")),
    (10, "Test Press", L("Testar na loja: teste A/B, bandits e Thompson Sampling", "Testing in the store: A/B tests, bandits and Thompson Sampling")),
    (11, "Consent", L("Privacidade, motivo verdadeiro e o botão de sair", "Privacy, true reasons and the way out")),
    (12, "Encore", L("Montar o recomendador inteiro e defender os limites", "Build the whole recommender and defend its limits")),
]
