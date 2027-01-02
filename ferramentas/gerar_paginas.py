"""Gera as páginas do Magpie.rec a partir do conteúdo: index.html (a casca do jogo), ementa/, aulas/ e 404.html.
As páginas estáticas trazem português e inglês (data-l); js/pagina.js mostra o idioma escolhido. Sem JavaScript, fica o português.
Uso: python3 ferramentas/gerar_paginas.py [--conferir]"""
import html, json, re, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
C = json.loads((RAIZ / "conteudo/jogo.json").read_text(encoding="utf-8"))
S = json.loads((RAIZ / "conteudo/site.json").read_text(encoding="utf-8"))["mundos"]
V = 1  # versão do CSS: suba ao mudar css/
URL = "https://yucavalcante.com/magpie-rec/"
HORAS = 16
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https://*.goatcounter.com; font-src 'self'; "
       "connect-src 'self' https://mssudkzjvzbbdnlwnxso.supabase.co https://*.goatcounter.com; worker-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'")
e = lambda s: html.escape(str(s), quote=False)
def neg(s): return re.sub(r"`(.+?)`", r"<code>\1</code>", re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e(s))).replace("R$ ", "R$\u00a0")
def rico(s):
    sai, lista = [], []
    for l in s.split("\n") + [""]:
        if l.startswith("- "): lista.append(f"<li>{neg(l[2:])}</li>"); continue
        if lista: sai.append("<ul>" + "".join(lista) + "</ul>"); lista = []
        if l.strip(): sai.append(f"<p>{neg(l)}</p>")
    return "".join(sai)
def duas(tag, pt, en, cls="", f=neg):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-l="pt">{f(pt)}</{tag}><{tag}{c} data-l="en" lang="en" hidden>{f(en)}</{tag}>'
def d(tag, o, cls="", f=neg):
    if isinstance(o, str): return f"<{tag}>{f(o)}</{tag}>"
    return duas(tag, o["pt"], o["en"], cls, f)
vai = lambda pt, en: f'<span data-l="pt">{neg(pt)}</span><span data-l="en" lang="en" hidden>{neg(en)}</span>'
QUEM = {"magpie": ("Magpie", "Magpie"), "vera": ("Vera Vinil", "Vera Vinyl"), "juca": ("Juca", "Juca"), "banda": ("Banda da Garagem", "Banda da Garagem")}
ATO = [(a["nome"]["pt"], a["nome"]["en"], a["frase"]["pt"], a["frase"]["en"]) for a in C["atos"]]
img = lambda r, nome, w, h, cls="", extra=' loading="lazy"': f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{r}img/{nome}" alt="" width="{w}" height="{h}"{extra}>'
PROV = {"@type": "Organization", "name": "Code Fauna", "url": "https://yucavalcante.com/code-fauna/"}

def cabeca(r, cam, titulo, desc, ld, tipo="website", jogo=False):
    assert len(titulo) <= 60 and len(desc) <= 155, (titulo, len(titulo), len(desc))
    u = URL + cam
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>{e(titulo)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#17151a">
<link rel="canonical" href="{u}">
<link rel="alternate" hreflang="pt-BR" href="{u}">
<link rel="icon" href="{r}img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{r}img/apple-touch-icon.png">
<link rel="manifest" href="{r}manifest.webmanifest">
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="Code Fauna">
<meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{URL}img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="pt_BR">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preload" href="{r}fontes/unbounded.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{r}fontes/archivo.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{r}img/encarte.webp" as="image">
<link rel="stylesheet" href="{r}css/base.css?v={V}">
<link rel="stylesheet" href="{r}css/{"jogo" if jogo else "paginas"}.css?v={V}">
{"".join(f'<link rel="preload" href="img/{i}.webp" as="image">' for i in ("logo", "magpie")) if jogo else ""}{f'<link rel="modulepreload" href="{r}js/jogo/app.js">' if jogo else f'<script src="{r}js/pagina.js" type="module"></script>'}
<script src="/code-fauna/js/medicao.js" defer></script>
</head>
'''
def topo(r):
    return f'''<body>
<a class="pular" href="#conteudo">{vai("Pular para o conteúdo", "Skip to content")}</a>
<header class="topo"><div class="topo-in">
  <a class="voltar-cf" href="/code-fauna/" aria-label="Code Fauna"><span aria-hidden="true">‹</span><span class="vt">Code Fauna</span></a>
  <a class="marca" href="{r}">Magpie.rec</a>
  <div class="lang" role="group" aria-label="Idioma / Language"><button type="button" data-lang="pt" aria-pressed="true" aria-label="PT, português">PT</button><button type="button" data-lang="en" aria-pressed="false" aria-label="EN, English">EN</button></div>
</div></header>
<main id="conteudo" tabindex="-1">
'''
def pe(r):
    return f'''</main>
<footer class="rodape">
  <p>{vai("Magpie.rec faz parte da Code Fauna. Gratuito e de código aberto. Artistas, discos e fregueses são inventados; os métodos e as contas são de verdade.", "Magpie.rec is part of Code Fauna. Free and open source. Artists, records and customers are made up; the methods and the sums are real.")}</p>
  <p class="links"><a href="{r}">{vai("Jogar", "Play")}</a><a href="{r}ementa/">{vai("Ementa", "Syllabus")}</a><a href="{r}aulas/">{vai("Aulas para ler", "Lessons to read")}</a><a href="/code-fauna/">{vai("Todos os jogos da Code Fauna", "All Code Fauna games")}</a><a href="https://github.com/YUCAVALCANTE/magpie-rec">{vai("Código no GitHub", "Code on GitHub")}</a><a href="/code-fauna/privacidade/">{vai("Privacidade", "Privacy")}</a><a href="/code-fauna/termos/">{vai("Termos de uso", "Terms of use")}</a></p>
</footer>
</body>
</html>
'''
def curso(u):
    return {"@context": "https://schema.org", "@type": "Course", "name": "Magpie.rec · Curso de sistemas de recomendação", "url": u, "image": URL + "img/og.jpg",
      "description": "Sistemas de recomendação com Python: regras de associação e Apriori, filtragem por conteúdo, filtragem colaborativa, KNN, SVD, ALS, BPR, início frio, duas torres, diversidade, teste A/B, Thompson Sampling e privacidade, com medida e limites.",
      "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True, "educationalLevel": "Intermediário", "coursePrerequisites": "Python básico, médias e tabelas.",
      "teaches": ["sistemas de recomendação", "regras de associação e Apriori", "filtragem por conteúdo", "filtragem colaborativa", "KNN", "fatoração de matrizes", "SVD", "ALS", "BPR", "NDCG, precision@k e recall@k", "início frio (cold start)", "modelo de duas torres (two-tower)", "SASRec", "teste A/B", "Thompson Sampling"],
      "provider": PROV, "author": {"@type": "Person", "name": "Yury Cavalcante", "url": "https://yucavalcante.com/"},
      "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online", "courseWorkload": f"PT{HORAS}H"},
      "offers": {"@type": "Offer", "price": 0, "priceCurrency": "BRL", "category": "Free"},
      "syllabusSections": [{"@type": "Syllabus", "name": f"Mundo {m['numero']} · {S[m['numero'] - 1]['nome_pt']}", "description": m["tema"]["pt"]} for m in C["mundos"]]}
NM, NQ = len(C["mundos"]), len(C["ordem"])
saida = {}
# ---------- o jogo
lista = "\n".join(f'      <li><a href="aulas/{m["numero"]:02d}/">{e(S[m["numero"] - 1]["nome_pt"])}: {e(m["tema"]["pt"])}</a> ' + "; ".join(e(C["missoes"][i]["titulo"]["pt"]) for i in m["missoes"]) + "</li>" for m in C["mundos"])
saida["index.html"] = cabeca("", "", "Sistemas de recomendação: curso grátis · Magpie.rec", "Aprenda a recomendar com Python: Apriori, filtragem colaborativa, SVD, ALS, BPR, duas torres e bandits. Jogo gratuito, em português e inglês.", curso(URL), jogo=True) + f'''<body>
<a class="pular" href="#app">Pular para o conteúdo / Skip to content</a>
<header id="topo" class="topo"></header>
<div id="anuncio" class="visualmente-oculto" aria-live="polite"></div>
<main id="app" tabindex="-1">
  <div class="carregando">
    <h1>Magpie.rec: curso gratuito de sistemas de recomendação</h1>
    <p>Um sistema de recomendação escolhe o próximo vídeo, a próxima música e a vitrine de uma loja. Na loja de discos Lado B, você constrói um com Python de verdade: mede cada método, compara com a lista dos mais populares e descobre quem nunca aparece. São {NM} mundos, {NQ} missões, um projeto final e certificado gratuito, em português e inglês, sem instalar nada.</p>
    <p>Limpando a agulha…</p>
    <ol>
{lista}
    </ol>
    <p><a href="ementa/">Ver a ementa completa</a></p>
  </div>
</main>
<noscript><p class="carregando">O jogo precisa de JavaScript. As <a href="aulas/">aulas para ler</a> funcionam sem ele.</p></noscript>
<script type="module" src="js/jogo/app.js"></script>
</body>
</html>
'''
# ---------- a ementa: os doze discos
def trecho(m):
    n = m["numero"]; w = S[n - 1]
    itens = "".join(f"<li>{d('span', C['missoes'][i]['titulo'])}</li>" for i in m["missoes"])
    return f'''<li class="trecho-em" id="mundo-{n}">
  <div class="te-arte">{img("../", f"cena-{n:02d}-pronto.webp", 931, 806)}</div>
  <article><h3>{vai(f"{n:02d}. " + w["nome_pt"], f"{n:02d}. " + w["nome"])}</h3>
    {duas("p", m["tema"]["pt"], m["tema"]["en"], "te-tema")}
    <ul class="te-missoes">{itens}</ul>
    <p class="te-sabe"><b>{vai("Você sai sabendo", "You'll be able to")}</b> {d("span", m["sabe"])}</p>
    <a class="te-aula" href="../aulas/{n:02d}/">{vai(f"Ler a aula de {w['nome_pt']}", f"Read the {w['nome']} lesson")}</a>
  </article></li>'''
partes = ""
for a in range(1, len(ATO) + 1):
    ms = [m for m in C["mundos"] if m["ato"] == a]; x = ATO[a - 1]
    partes += f'<section class="parte" aria-labelledby="parte-{a}"><h2 id="parte-{a}">{vai(f"{a}ª\u00a0caixa\u00a0· {x[0].replace(" ", chr(160))}", f"Crate\u00a0{a}\u00a0· {x[1].replace(" ", chr(160))}")}</h2>{duas("p", x[2], x[3], "parte-frase")}<ol start="{ms[0]["numero"]}">{"".join(trecho(m) for m in ms)}</ol></section>'
gente = [("magpie", 840, 456, "Magpie", "Magpie", "A pega da loja. Desconfia de tudo o que é novo e de todo número bonito. Pergunta sempre: “ela gostou, ou só estava na vitrine?”", "The store's magpie. Suspicious of everything new and of every pretty number. Always asks: “did they like it, or was it just in the window?”"),
 ("vera", 420, 470, "Vera Vinil", "Vera Vinyl", "A texugo dona da Lado B. Recomenda de memória há trinta anos e acerta muito com quem conhece.", "The badger who owns Side B. She has been recommending from memory for thirty years, and gets it right with people she knows."),
 ("juca", 400, 400, "Juca", "Juca", "O camundongo que só ouvia brega, até ouvir outra coisa. Um gosto que muda é o teste de todo método.", "The mouse who only listened to brega, until he heard something else. A taste that changes is the test for every method."),
 ("banda", 560, 440, "Banda da Garagem", "Banda da Garagem", "Três sapos, uma guitarra e um disco que nunca aparece na lista. O lado de quem é recomendado.", "Three frogs, one guitar and a record that never makes the list. The side of those who get recommended.")]
cast = "".join(f'<li>{img("../", f"{g[0]}.webp", g[1], g[2])}<div><h3>{vai(g[3], g[4])}</h3>{duas("p", g[5], g[6])}</div></li>' for g in gente)
perg = [("Preciso saber programar?", "Do I need to know how to program?", "Um pouco de Python: variáveis, listas e funções. Se ainda não tem, comece pelo Coral.py, também gratuito.", "A little Python: variables, lists and functions. If you're not there yet, start with Coral.py, also free."),
 ("Preciso de matemática?", "Do I need maths?", "Média, porcentagem e tabela. Cosseno, fatoração de matrizes e NDCG são explicados do zero, primeiro com números pequenos, na mão.", "Averages, percentages and tables. Cosine, matrix factorization and NDCG are explained from scratch, first with small numbers, by hand."),
 ("O que dá para fazer com isso no trabalho?", "What can I do with this at work?", "Montar o “você também pode gostar” de uma loja, medir se ele vence a lista dos mais vendidos, testar sem prejudicar as vendas e explicar a sugestão a quem recebe.", "Build a store's “you may also like”, measure whether it beats the best-seller list, test it without hurting sales and explain the suggestion to whoever gets it."),
 ("Os discos e as bandas existem?", "Do the records and bands exist?", "Não. São 96 discos e 600 ouvintes inventados, com regras de geração publicadas. Por isso dá para comparar a sugestão com o gosto de verdade de cada um, o que nenhuma loja consegue fazer.", "No. There are 96 records and 600 listeners, all made up, with published generation rules. That's why you can compare a suggestion with each person's true taste, which no real store can do."),
 ("Preciso instalar ou pagar alguma coisa?", "Do I have to install or pay for anything?", "Não. O Python roda no navegador. As compras que você colar na oficina livre ficam no aparelho.", "No. Python runs in your browser. Purchases you paste into the open workshop stay on your device."),
 ("Tem certificado?", "Is there a certificate?", f"Tem, gratuito, de {HORAS} horas, depois das {NQ} missões e do projeto final. Com a sua conta, ele ganha um código de verificação.", f"Yes, a free {HORAS}-hour one, after the {NQ} missions and the final project. With your account it gets a verification code.")]
bruto = lambda s: s
LINHAS = [("a", "Pão, porque 82% é mais do que 48%", "Bread, because 82% beats 48%", "É o que quase todo mundo escolhe. Mas 800 das 1.000 compras já levam pão, com café ou sem. Os 82% são quase a mesma coisa que 80%: o café não muda nada.", "It's what almost everyone picks. But 800 of the 1,000 purchases already include bread, coffee or not. That 82% is nearly the same as 80%: coffee changes nothing."),
 ("b", "Filtro de papel, mesmo com 48%", "Paper filters, even at 48%", "Isso! Só 6% das compras levam filtro. Entre quem leva café, são 48%: oito vezes mais. Esse “quantas vezes mais” se chama **lift**, e é o assunto do mundo 2.", "That's it! Only 6% of purchases include filters. Among coffee buyers it's 48%: eight times more. That “how many times more” is called **lift**, and it's what world 2 is about."),
 ("c", "Tanto faz: os dois saem com café", "Either one: both sell with coffee", "Os dois saem com café, mas por motivos diferentes. Um sai com tudo. O outro sai muito mais quando há café no carrinho.", "Both sell with coffee, but for different reasons. One sells with everything. The other sells far more when there's coffee in the basket.")]
linhas = "".join(f'<label><input type="radio" name="linha" value="{v}">{vai(p, i)}</label>' for v, p, i, _, _ in LINHAS)
porques = "".join(f'<p data-porque="{v}" data-l="pt" hidden>{neg(p)}</p><p data-porque="{v}" data-l="en" lang="en" hidden>{neg(i)}</p>' for v, _, _, p, i in LINHAS)
saida["ementa/index.html"] = cabeca("../", "ementa/", "Ementa: sistemas de recomendação · Magpie.rec", "Os 12 mundos do Magpie.rec: Apriori, filtragem colaborativa, SVD, ALS, BPR, início frio, duas torres, diversidade e bandits, com Python de verdade.", curso(URL + "ementa/")) + topo("../") + f'''<section class="capa">
  <div class="capa-tx">
    <h1>{img("../", "logo.webp", 1017, 190, "capa-logo", "")}<span class="visualmente-oculto">Magpie.rec: </span><span class="capa-h1">{vai("Sistemas de recomendação, disco por disco", "Recommender systems, record by record")}</span></h1>
    {duas("p", "Escute. Sugira. Abra espaço.", "Listen. Suggest. Leave room.", "slogan")}
    {duas("p", "A loja Lado B sugere sempre os mesmos sucessos. Em 12 mundos, você constrói o “você também pode gostar”, do Apriori às duas torres, mede se ele serve para alguém e abre espaço para quem nunca aparece.", "The Side B store always suggests the same hits. Across 12 worlds, you build the “you may also like”, from Apriori to two towers, measure whether it helps anyone and leave room for those who never show up.", "lead")}
    <p class="acoes"><a class="btn tinta grande" href="../">{vai("Começar a jogar", "Start playing")}</a><a class="btn" href="#rolo">{vai("Ver os 12 mundos", "See the 12 worlds")}</a></p>
    <ul class="fatos"><li><b>{NQ}</b> {vai("missões", "missions")}</li><li><b>{HORAS} h</b> {vai("de curso", "of course")}</li><li><b>PT · EN</b> {vai("nos dois idiomas", "in both languages")}</li><li><b>R$ 0</b> {vai("com certificado", "certificate included")}</li></ul>
  </div>
  <div class="capa-pega">{img("../", "magpie-feliz.webp", 840, 456, "", "")}</div>
</section>
<section class="papel prova" aria-labelledby="prova-t">
  <h2 id="prova-t">{vai("Experimente: o que você sugere a quem leva café?", "Try it: what do you suggest to a coffee buyer?")}</h2>
  {duas("p", "O armazém ao lado da loja anotou 1.000 compras. De 100 que levaram café, 82 levaram pão e 48 levaram filtro de papel. Pão aparece em 800 compras; filtro, em 60.", "The grocery next door wrote down 1,000 purchases. Of 100 with coffee, 82 had bread and 48 had paper filters. Bread appears in 800 purchases; filters, in 60.")}
  <div data-prova><fieldset class="linhas"><legend class="visualmente-oculto">{vai("Escolha a sugestão", "Choose the suggestion")}</legend>{linhas}</fieldset><div class="porques" aria-live="polite">{duas("p", "Toque em uma resposta para ver a conta.", "Tap an answer to see the sum.", "toque")}{porques}</div></div>
</section>
<div id="rolo" class="rolo">{partes}</div>
<section class="papel projeto-em"><div>
  <p class="kicker">{vai("Projeto final", "Final project")}</p><h2>{d("span", C["projeto"]["titulo"])}</h2>
  {duas("p", "A vitrine da Lado B, do começo ao fim e sem nenhuma dica: escolher o sinal, comparar dois métodos com a lista popular, atender quem acabou de chegar, medir a variedade, responder a um pedido difícil do sócio e escrever o motivo de cada sugestão.", "The Side B window from start to end, with no hints: choose the signal, compare two methods with the popular list, serve someone who just arrived, measure variety, answer a tricky request from the business partner and write the reason for each suggestion.")}
  {duas("p", "Com **75 pontos** e os quatro passos essenciais certos, o certificado é seu.", "With **75 points** and the four essential steps right, the certificate is yours.")}</div>
  {img("../", "selos/projeto.webp", 240, 240)}
</section>
<section class="turma" aria-labelledby="turma-t"><h2 id="turma-t">{vai("Quem está na loja", "Who is at the store")}</h2><ul>{cast}</ul></section>
<section class="papel perguntas"><h2>{vai("Perguntas antes de começar", "Questions before you start")}</h2>{"".join(f"<details><summary>{vai(q[0], q[1])}</summary>{duas('p', q[2], q[3], f=bruto)}</details>" for q in perg)}
  <p class="acoes"><a class="btn tinta grande" href="../">{vai("Começar pelo mundo 1", "Start with world 1")}</a></p></section>
''' + pe("../")

# ---------- aulas para ler
def pergunta(x):
    """A pergunta de revisão da missão, com as três respostas e a explicação fechada."""
    q = x["revisao"][0]
    return f'''<div class="aula-pergunta"><p class="ap-q">{d("span", q["enunciado"])}</p><ol type="A">{"".join(f"<li>{d('span', o['texto'])}</li>" for o in q["opcoes"])}</ol><details><summary>{vai("Pense antes de abrir a resposta", "Think before opening the answer")}</summary>{"".join(f"<p><strong>{'ABC'[k]}.</strong> {d('span', o['texto'])}</p>" for k, o in enumerate(q["opcoes"]) if o.get("certa"))}{d("div", q["explica"], "", rico)}</details></div>'''
def aula(m):
    n = m["numero"]; w = S[n - 1]; nome = w["nome_pt"]; corpo = ""
    for k, i in enumerate(m["missoes"], 1):
        x = C["missoes"][i]; q = x["quem"]
        termos = "".join(f'<dt>{d("span", t["t"])}</dt><dd>{d("span", t["d"])}</dd>' for t in x["termos"])
        corpo += f'''<section class="papel aula-parte" id="{i}">
  <p class="kicker">{vai(f"Parte {k} de {len(m['missoes'])}", f"Part {k} of {len(m['missoes'])}")}</p><h2>{d("span", x["titulo"])}</h2>
  <div class="fala"><img class="fala-ret" src="../../img/retrato-{q}.webp" alt="" width="200" height="200" loading="lazy"><div class="fala-papel"><p class="fala-quem">{vai(*QUEM[q])}</p>{d("div", x["abertura"], "", rico)}</div></div>
  {d("div", x["ideia"], "aula-ideia", rico)}
  {pergunta(x)}
  <div class="aula-termos"><h3>{vai("Palavras novas", "New words")}</h3><dl>{termos}</dl></div>
  <p class="aula-regra"><b>{vai("Para o caderno", "For the notebook")}</b> {d("span", x["regra"])}</p>
  <p><a class="btn vazado mini" href="../../#/missao/{i}">{vai("Praticar no jogo", "Practise in the game")}</a></p>
</section>'''
    ant = f'<a class="btn vazado" href="../{n-1:02d}/">{vai("‹ " + S[n-2]["nome_pt"], "‹ " + S[n-2]["nome"])}</a>' if n > 1 else ""
    prox = f'<a class="btn tinta" href="../{n+1:02d}/">{vai(S[n]["nome_pt"] + " ›", S[n]["nome"] + " ›")}</a>' if n < NM else f'<a class="btn tinta" href="../../">{vai("Começar a jogar", "Start playing")}</a>'
    cad = next((f.stem for f in (RAIZ / "cadernos").glob(f"{n:02d}-*.ipynb")), None)
    colab = f'<section class="papel"><h2>{vai("Fora do jogo", "Outside the game")}</h2><p><a href="https://colab.research.google.com/github/YUCAVALCANTE/magpie-rec/blob/main/cadernos/{cad}.ipynb">{vai("Abrir o caderno deste mundo no Google Colab", "Open the notebook for this world in Google Colab")}</a></p></section>' if cad else ""
    u = f"aulas/{n:02d}/"
    ld = {"@context": "https://schema.org", "@type": "LearningResource", "name": f"{nome}: {m['tema']['pt']}", "url": URL + u, "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True, "learningResourceType": "Aula", "teaches": m["tema"]["pt"], "image": URL + "img/og.jpg",
          "isPartOf": {"@type": "Course", "name": "Magpie.rec · Curso de sistemas de recomendação", "url": URL, "description": "Curso gratuito de sistemas de recomendação.", "provider": PROV}, "provider": PROV}
    tit = f"{nome}: {m['tema']['pt'].rstrip('.')} · Magpie.rec"
    if len(tit) > 60: tit = f"{nome} · recomendação · Magpie.rec"
    desc = f"Aula grátis, {n} de 12: recomendação com Python. " + w["missao"]["pt"].replace("**", "")
    saida[u + "index.html"] = cabeca("../../", u, tit, desc[:155], ld, "article") + topo("../../") + f'''<div class="pagina larga">
  <a class="voltar" href="../">{vai("‹ Todas as aulas", "‹ All lessons")}</a>
  <header class="aula-capa papel"><div><p class="kicker">{vai(f"Aula {n} de {NM}", f"Lesson {n} of {NM}")}</p><h1>{vai(nome, w["nome"])}</h1>{duas("p", m["tema"]["pt"], m["tema"]["en"], "lead")}{d("p", w["missao"])}</div>{img("../../", f"cena-{n:02d}-pronto.webp", 931, 806, "", "")}</header>
{corpo}
  {colab}<p class="acoes aula-nav">{ant}{prox}</p>
</div>''' + pe("../../")
for m in C["mundos"]: aula(m)
indice = "".join(f'<li><a href="{m["numero"]:02d}/">{img("../", f"cena-{m['numero']:02d}-pronto.webp", 931, 806)}<b>{m["numero"]}. {vai(S[m["numero"]-1]["nome_pt"], S[m["numero"]-1]["nome"])}</b>{duas("small", m["tema"]["pt"], m["tema"]["en"])}</a></li>' for m in C["mundos"])
saida["aulas/index.html"] = cabeca("../", "aulas/", "Aulas para ler: recomendação · Magpie.rec", "As 12 aulas do Magpie.rec em texto: Apriori, filtragem colaborativa, SVD, ALS, BPR, início frio, duas torres, diversidade e bandits.",
    {"@context": "https://schema.org", "@type": "ItemList", "name": "Aulas do Magpie.rec", "itemListElement": [{"@type": "ListItem", "position": m["numero"], "name": S[m["numero"]-1]["nome_pt"], "url": f"{URL}aulas/{m['numero']:02d}/"} for m in C["mundos"]]}) + topo("../") + f'''<div class="pagina larga"><header class="papel"><h1>{vai("O encarte do curso", "The course liner notes")}</h1>{duas("p", "As mesmas lições do jogo, para ler com calma ou imprimir. A prática, com a vitrine, as bancadas e o Python, fica no jogo.", "The same lessons as the game, to read at your own pace or print. The practice, with the window, the benches and Python, is in the game.", "lead")}<p class="acoes"><a class="btn tinta" href="../">{vai("Começar a jogar", "Start playing")}</a><a class="btn vazado" href="../ementa/">{vai("Ver a ementa", "See the syllabus")}</a></p></header>
<ol class="indice">{indice}</ol></div>''' + pe("../")
# ---------- 404 (caminhos absolutos: ela aparece em qualquer endereço)
B = "/magpie-rec/"
saida["404.html"] = cabeca(B, "404.html", "Página não encontrada · Magpie.rec", "Esta página não existe.", {"@context": "https://schema.org", "@type": "WebPage", "name": "404"}).replace('<link rel="canonical" href="' + URL + '404.html">', '<meta name="robots" content="noindex">') + topo(B) + f'''<div class="pagina"><section class="papel perdida">{img(B, "cena-06-tracejado.webp", 931, 806, "", "")}<div><p class="kicker">404</p><h1>{vai("Este disco não está na caixa", "This record isn't in the crate")}</h1>{duas("p", "O endereço pode ter um erro de digitação. Procuramos em todas as caixas.", "There may be a typo in the address. We looked in every crate.")}<p class="acoes"><a class="btn tinta" href="{B}">{vai("Voltar à loja", "Back to the store")}</a><a class="btn vazado" href="{B}aulas/">{vai("Ver as aulas", "See the lessons")}</a></p></div></section></div>''' + pe(B)

errado = []
for cam, txt in saida.items():
    f = RAIZ / cam
    if "--conferir" in sys.argv:
        if not f.exists() or f.read_text(encoding="utf-8") != txt: errado.append(cam)
    else:
        f.parent.mkdir(parents=True, exist_ok=True); f.write_text(txt, encoding="utf-8")
if errado: sys.exit("fora de dia (rode python3 ferramentas/gerar_paginas.py): " + ", ".join(errado))
print(f"{len(saida)} páginas " + ("em dia" if "--conferir" in sys.argv else "geradas"))
