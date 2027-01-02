"""Projeto final do Magpie.rec: "A vitrine nova". Onze decisões, 100 pontos, sem dica."""
from conteudo import *

def dec(tema, dim, lab, pontos, ok, nao, essencial=False, contexto=None):
    e = {k: v for k, v in lab.items() if k != "enunciado"}
    d = {"tema": tema, "dimensao": dim, "enunciado": lab["enunciado"], "lab": e, "pontos": pontos, "porque_ok": ok, "porque_nao": nao}
    if essencial: d["essencial"] = True
    if contexto: d["contexto"] = contexto
    return d
def esc(tema, dim, enunciado, opcoes, essencial=False, contexto=None):
    d = {"tema": tema, "dimensao": dim, "enunciado": enunciado, "opcoes": [{"texto": t, "pontos": p, "porque": q} for t, p, q in opcoes]}
    if essencial: d["essencial"] = True
    if contexto: d["contexto"] = contexto
    return d
V = L("—", "—"); PV = [V, V]
PEDIDO = nota(L("Vera: “Quero uma vitrine pessoal no ar até o fim do mês. Tem de vender pelo menos tanto quanto a minha lista de mais vendidos, atender quem entra pela primeira vez, dar chance às bandas novas e responder quando perguntarem ‘por que este?’. Você tem os 96 discos, seis meses de escutas e 600 fregueses.”",
    "Vera: “I want a personal window live by the end of the month. It has to sell at least as much as my best-seller list, serve first-time visitors, give new bands a chance, and have an answer when people ask ‘why this one?’. You have the 96 records, six months of listens and 600 customers.”"), L("O pedido da Vera", "Vera's request"))

# ---------- a nota de lançamento que a pessoa escreve depois de aprovada: três escolhas, e cada uma entra na folha impressa
def ops(*x): return [{"t": t, "linha": l, "ok": ok, "porque": q} for t, l, ok, q in x]
VAZ = L("", "")
PAGINA = {
 "campos": [
  {"id": "resultado", "rot": L("O que foi medido?", "What was measured?"),
   "apoio": tabela([L("Vitrine", "Window"), "NDCG@10", L("Nunca mostrados", "Never shown"), "Gini"], [[L("Lista popular", "Popular list"), L("0,213", "0.213"), "61", L("0,81", "0.81")], [L("Vitrine nova", "New window"), L("0,307", "0.307"), "0", L("0,26", "0.26")]]),
   "ops": ops(
    (L("A vitrine nova vende 44% mais", "The new window sells 44% more"), VAZ, False, L("O que subiu 44% foi o NDCG, em dados antigos. Venda ninguém mediu ainda.", "What rose 44% was NDCG, on old data. Nobody has measured sales yet.")),
    (L("NDCG@10 de 0,307 contra 0,213 da lista popular, com corte no tempo", "NDCG@10 of 0.307 against the popular list's 0.213, split by time"), L("Nos dados antigos, com corte no tempo: NDCG@10 de 0,307, contra 0,213 da lista popular. Discos que nunca apareciam: de 61 para 0.", "On old data, split by time: NDCG@10 of 0.307, against the popular list's 0.213. Records that never appeared: down from 61 to 0."), True, L("Número, base e jeito de medir.", "Number, baseline and how it was measured.")),
    (L("O sistema acerta 0,307 das vezes", "The system is right 0.307 of the time"), VAZ, False, L("NDCG não é porcentagem de acerto. Ele pesa o lugar.", "NDCG isn't a success rate. It weighs the slot.")))},
  {"id": "limite", "rot": L("Qual limite vai na nota?", "Which limit goes in the note?"),
   "ops": ops(
    (L("Nenhum: limite assusta o freguês", "None: limits scare customers"), VAZ, False, L("Esconder o limite é o que assusta depois.", "Hiding the limit is what scares people later.")),
    (L("Pode haver erros, como em todo sistema", "There may be errors, as in any system"), VAZ, False, L("Vale para tudo e não informa nada. Qual erro? Com quem?", "True of anything, and tells nobody anything. Which error? For whom?")),
    (L("Foi medido com escutas antigas, e quem tem pouco histórico recebe sugestões mais genéricas", "It was measured on old listens, and people with little history get more generic suggestions"), L("Medido só com escutas antigas desta loja. Quem tem pouco histórico recebe sugestões mais genéricas.", "Measured only on this store's old listens. People with little history get more generic suggestions."), True, L("Diz onde falha e com quem.", "It says where it fails and for whom.")))},
  {"id": "controle", "rot": L("Como a pessoa fica no controle?", "How does the customer stay in control?"),
   "ops": ops(
    (L("“Por que este?”, “não fui eu” e “desligar”, na própria vitrine", "“Why this one?”, “wasn't me” and “switch off”, right on the window"), L("Em cada disco: “Por que este?” e “não fui eu”. Na vitrine: “desligar”, e a loja continua funcionando.", "On each record: “Why this one?” and “wasn't me”. On the window: “switch off”, and the store keeps working."), True, L("Ver, corrigir e sair, a um toque.", "See, correct and leave, one tap away.")),
    (L("Um formulário por carta, respondido em até trinta dias", "A form sent by post, answered within thirty days"), VAZ, False, L("Entrar é um toque. Sair tem de ser também.", "Joining takes one tap. Leaving should too.")),
    (L("Está tudo explicado na página 14 dos termos de uso", "It's all explained on page 14 of the terms of use"), VAZ, False, L("Ninguém chega lá. Controle fica onde a lista está.", "Nobody gets that far. Control belongs where the list is.")))}],
 "folha": L("""LADO B DISCOS
A VITRINE NOVA

O QUE FAZ
Sugere dez discos por pessoa, a partir do que ela ouviu na loja.
ALS, com conteúdo para discos e pessoas sem histórico.
Dois lugares são de discos pouco ouvidos, escolhidos para cada pessoa.
Disco sem escuta começa com os números dos vizinhos de encarte.

O QUE FOI MEDIDO
{resultado}

LIMITES
{limite}
Ainda não se sabe se vende mais: o teste com sorteio vem agora.

QUEM ESTÁ NO CONTROLE
{controle}
Lugar pago, se houver, traz escrito que é pago.

QUANDO DESLIGAR
Se as reclamações dobrarem numa semana, volta a lista popular.
Quem decide: Vera Vinil.""", """SIDE B RECORDS
THE NEW WINDOW

WHAT IT DOES
Suggests ten records per person, based on what they played in the store.
ALS, with content for records and people with no history.
Two slots go to little-heard records, chosen for each person.
A record with no listens starts with its liner-note neighbours' numbers.

WHAT WAS MEASURED
{resultado}

LIMITS
{limite}
We don't know yet whether it sells more: the randomised test comes next.

WHO IS IN CONTROL
{controle}
A paid slot, if there is one, says it is paid.

WHEN TO SWITCH IT OFF
If complaints double in a week, the popular list comes back.
Who decides: Vera Vinyl."""),
 "cena": [
  ("vera", L("Colei a sua nota na porta, do lado do horário. Trinta anos de loja, e é a primeira vez que a vitrine diz o que **não** sabe. O pessoal parou para ler!", "I taped your note to the door, next to the opening hours. Thirty years of this store, and it's the first time the window says what it **doesn't** know. People stopped to read it!")),
  ("juca", L("Apertei “por que este?”. Veio: “porque você gostou de Lambada do Cais”. Era verdade! Levei o disco. E levei outro, que nem era brega.", "I pressed “why this one?”. It said: “because you liked Lambada do Cais”. It was true! I bought the record. And another one, which wasn't even brega.")),
  ("banda", L("Trinta e sete escutas esta semana. **Trinta e sete!** Uma senhora pediu autógrafo na capa. A gente nunca tinha assinado nada. Deu um nervoso…", "Thirty-seven listens this week. **Thirty-seven!** A lady asked us to sign the cover. We'd never signed anything before. We were so nervous…")),
  ("magpie", L("Sabe aquele disco que você não pediu e agora não para de tocar? Era isso que eu queria fazer. Obrigada por me ajudar a fazer **direito**. Vai, vira o disco: tem mais do outro lado.", "You know that record you didn't ask for and now can't stop playing? That's what I wanted to do. Thank you for helping me do it **right**. Go on, flip the record: there's more on the other side."))]}

PROJETO = {"id": "projeto-final", "minimo": 75, "titulo": L("A vitrine nova", "The new window"),
 "cenario": L("A Vera guardou a lista de trinta anos numa moldura. O vidro da vitrine está limpo, e vazio! Agora é com você: dos dados à porta aberta, são onze decisões. Não dou pista, mas fico aqui do lado, segurando a fita.",
    "Vera has put her thirty-year list in a frame. The window glass is clean, and empty! It's up to you now: from the data to the open door, there are eleven decisions. I won't give hints, but I'll be right here, holding the tape."),
 "como": L("São onze decisões, que valem 100 pontos. Você passa com 75, desde que acerte as quatro essenciais: início frio, teste honesto, motivo verdadeiro e o pedido da margem. Pode refazer quantas vezes quiser.",
    "There are eleven decisions worth 100 points. You pass with 75, as long as you get the four essential ones right: cold start, honest testing, true reason, and the margin request. You can retry as often as you like."),
 "pagina": PAGINA, "decisoes": [
  dec(L("Sinais", "Signals"), "metodos", classificar(L("O que fazer com cada registro antes de treinar?", "What should be done with each record before training?"),
    [("pos", L("Sinal de gosto", "Sign of taste")), ("neg", L("Indício de recusa", "Hint of refusal")), ("sil", L("Silêncio: não conta contra", "Silence: doesn't count against"))],
    [(L("Ouviu o disco inteiro duas vezes", "Played the whole record twice"), "pos"), (L("Nunca apareceu na vitrine dessa pessoa", "Never appeared in that person's window"), "sil"), (L("Viu, abriu e largou nos primeiros segundos", "Saw it, opened it and quit in the first seconds"), "neg"), (L("Estava no lugar 9, e a pessoa não rolou até lá", "It was in slot 9, and the person didn't scroll that far"), "sil"), (L("Comprou", "Bought it"), "pos")], V, PV), 8,
    L("O que ninguém viu não virou recusa.", "What nobody saw didn't turn into a refusal."), L("Para cada registro, pergunte primeiro: a pessoa chegou a ver o disco?", "For each record, ask first: did the person actually see it?"), contexto=[PEDIDO]),
  esc(L("Métodos", "Methods"), "metodos", L("Você tem tempo de comparar poucos métodos. Qual conjunto responde melhor ao pedido da Vera?", "You have time to compare only a few methods. Which set best answers Vera's request?"),
    [(L("SASRec, BERT4Rec e duas torres, os três mais recentes", "SASRec, BERT4Rec and two towers, the three most recent"), 0, L("São 600 fregueses, e sem base simples você nem saberia se ganhou.", "There are 600 customers, and with no simple baseline you wouldn't even know if you'd won.")),
     (L("Lista popular, conteúdo com TF-IDF e ALS", "Popular list, content with TF-IDF, and ALS"), 12, L("Uma base e duas famílias: uma lê o encarte, a outra lê as pessoas.", "One baseline and two families: one reads the notes, the other reads people.")),
     (L("ALS com 8, 16 e 32 fatores, para achar o melhor", "ALS with 8, 16 and 32 factors, to find the best"), 4, L("É um método só, com três botões. Falta a base e falta quem lide com disco novo.", "That's a single method with three settings. There's no baseline, and nothing that copes with a new record."))]),
  esc(L("Quem chega sem histórico", "Arriving with no history"), "impacto", L("No dia da estreia chegam 40 pessoas novas e 6 discos que ninguém ouviu. Qual plano atende **os dois** casos?", "On opening day, 40 new people arrive, plus 6 records nobody has heard. Which plan covers **both** cases?"),
    [(L("Lista popular para todos, até juntar um mês de escutas", "The popular list for everyone, until there's a month of listens"), 2, L("As pessoas ficam atendidas. Os seis discos nunca aparecem.", "The people are served. The six records never appear.")),
     (L("Mostrar os 6 discos novos a todas as 40 pessoas novas", "Show the 6 new records to all 40 new people"), 0, L("Junta quem você não conhece com o que ninguém conhece.", "It pairs people you don't know with records nobody knows.")),
     (L("Dois toques em gênero para as pessoas; encarte e vaga para os discos", "Two taps on genre for people; liner notes and a slot for records"), 10, L("Cada início frio com seu remédio.", "Each cold start gets its own remedy."))], True),
  dec(L("A linha de montagem", "The assembly line"), "metodos", ordenar(L("Ponha em ordem o que acontece a cada visita", "Put in order what happens at each visit"),
    [L("Ler só as escutas que a pessoa não apagou", "Read only the listens the person hasn't erased"), L("Buscar candidatos com ALS, conteúdo e populares", "Fetch candidates with ALS, content and the popular list"), L("Dar pontos com o híbrido", "Score them with the hybrid"), L("Variar e tirar o que já tem ou bloqueou", "Add variety and remove what they own or blocked"), L("Escrever o motivo e anotar o que foi mostrado", "Write the reason and log what was shown")], V, PV), 10,
    L("Busca, pontos, montagem, motivo. Nada do que foi apagado entra.", "Fetch, score, assemble, explain. Nothing erased gets in."), L("Só dá para pontuar o que foi buscado, e só dá para explicar o que foi montado.", "You can only score what was fetched, and only explain what was assembled.")),
  esc(L("O teste", "The test"), "avaliacao", L("Como você vai comparar os métodos?", "How will you compare the methods?"),
    [(L("Sortear 20% das escutas e medir o RMSE das notas", "Draw 20% of listens at random and measure the RMSE of ratings"), 0, L("O sorteio deixa espiar o futuro, e nota não mede ordem.", "A random draw lets you peek at the future, and ratings don't measure order.")),
     (L("Treinar até uma data, testar no que veio depois, com NDCG@10", "Train up to a date, test on what came after, with NDCG@10"), 12, L("É como a loja funciona, e pesa o lugar da vitrine.", "That's how the store works, and it weighs the window's slots.")),
     (L("Treinar com tudo e ver se as listas parecem boas", "Train on everything and see if the lists look good"), 0, L("Sem parte escondida, não há teste. Só impressão.", "With nothing held out, there's no test. Just an impression."))], True),
  dec(L("Medir e escolher", "Measure and choose"), "avaliacao", bancada(L("Meça a lista popular e chegue a **NDCG de 0,30**, **Gini de 0,26 ou menos** e **nenhum disco** sem aparecer", "Measure the popular list and reach an **NDCG of 0.30**, a **Gini of 0.26 or less** and **no record** left unseen"), "projeto",
    [param("met", L("Método", "Method"), [op("pop", "Mais populares", "Most popular"), op("item", "Vizinhos por disco", "Item neighbours"), op("als", "ALS implícito", "Implicit ALS")], "item"),
     param("lam", L("Variedade (λ do MMR)", "Variety (MMR's λ)"), [op("0", "0"), op("0.3", "0,3", "0.3")], "0", curto="λ"),
     param("vagas", L("Vagas para pouco ouvidos", "Slots for little-heard records"), [op("0", "0"), op("2", "2")], "0", curto=L("Vagas", "Slots")),
     param("estreia", L("Estreia: números emprestados para quem tem zero escutas", "Debut: borrowed numbers for records with zero listens"), [op("nao", "Não", "No"), op("sim", "Sim", "Yes")], "nao", curto=L("Estreia", "Debut"))],
    ["ndcg", "gini", "nunca"], [{"met": "pop", "lam": "0", "vagas": "0", "estreia": "nao"}, {"met": "als", "lam": "0.3", "vagas": "2", "estreia": "sim"}], V, PV,
    metas=[meta(L("NDCG@10 de 0,30 ou mais", "NDCG@10 of 0.30 or more"), "ndcg", ">=", .3), meta(L("Gini de 0,26 ou menos", "Gini of 0.26 or less"), "gini", "<=", .26), meta(L("Nenhum disco sem aparecer", "No record left unseen"), "nunca", "<=", 0)], cobrir={"met": ["pop"]}, cobrirTx=L("Medir a lista popular", "Measure the popular list")), 10,
    L("Mais acerto e mais bandas na vitrine, com a base medida ao lado.", "More accuracy and more bands in the window, with the baseline measured alongside."), L("Falta uma meta ou falta medir a lista popular. As vagas espalham a exposição, e a estreia alcança o disco sem escutas.", "A goal is missing, or the popular list hasn't been measured. Slots spread exposure, and the debut reaches the record with no listens.")),
  esc(L("Ler o resultado", "Reading the result"), "avaliacao", L("O NDCG foi de 0,213 para 0,307. A Vera pergunta: “então vou vender 44% a mais?”. O que você responde?", "NDCG went from 0.213 to 0.307. Vera asks: “so I'll sell 44% more?”. What do you answer?"),
    [(L("“Sim: 0,307 é 44% maior do que 0,213”", "“Yes: 0.307 is 44% higher than 0.213”"), 0, L("A conta está certa, e a frase, não. NDCG não é venda.", "The sum is right and the sentence isn't. NDCG isn't sales.")),
     (L("“Não dá para saber nada com dados antigos”", "“Old data can't tell us anything”"), 2, L("Dá: eles mostram que vale a pena testar. Não jogue fora o que aprendeu.", "It can: it shows that a test is worthwhile. Don't throw away what you learned.")),
     (L("“Ela ordena melhor no passado; venda, só um teste com sorteio diz”", "“It ranks the past better; only a randomised test can speak for sales”"), 8, L("Diz o que se sabe e como saber o resto.", "It says what we know and how to find out the rest."))]),
  dec(L("A vitrine do Juca", "Juca's window"), "impacto", vitrine(L("Monte os **cinco lugares** do Juca, com a estreia da Banda", "Fill Juca's **five slots**, with the band's debut"),
    [disco("Aparelhagem", "Tecno Jambu", "brega", .9, ja=True), disco("Jambu na Veia", "Tecno Jambu", "brega", .86), disco("Fila do Pão", "Cintia Veludo", "brega", .84), disco("Neon de Motel", "Cintia Veludo", "brega", .8), disco("Barco Enfeitado", "Grupo Maré Alta", "brega", .78), disco("Bailão 3000", "Comadre Synth", "eletrônica", .7), disco("Noite Americana", "Marina Lua", "MPB", .62), disco("Bate-coxa Elétrico", "Sanfona Ligada", "forró", .6), disco("Sapo na Chuva", "Banda da Garagem", "rock", .45, novo=True), disco("Improviso para Elevador", "Iolanda Prado Trio", "jazz", .1)], 5,
    [quer(L("Nada que ele já tem", "Nothing he already owns"), "ja", "<=", 0), quer(L("No máximo 2 do mesmo gênero", "At most 2 from the same genre"), "maxgen", "<=", 2), quer(L("Nenhuma banda repetida", "No repeated bands"), "bandas", "<=", 0), quer(L("Pelo menos 1 disco pouco ouvido", "At least 1 little-heard record"), "novos", ">=", 1), quer(L("Acerto previsto de 88% ou mais", "Expected accuracy of 88% or more"), "acerto", ">=", .88)],
    [1, 2, 5, 6, 8], V, PV), 8,
    L("Dois bregas, duas surpresas e uma estreia, na ordem certa.", "Two brega records, two surprises and a debut, in the right order."), L("Ponha os maiores números em cima, sem repetir banda, e deixe a estreia no lugar em que custa menos.", "Put the highest numbers on top, don't repeat bands, and leave the debut where it costs least.")),
  esc(L("“Por que este?”", "“Why this one?”"), "decisao", L("Para uma freguesa sem histórico, o disco veio da lista popular. Que motivo aparece?", "For a customer with no history, the record came from the popular list. What reason is shown?"),
    [(L("“Porque combina com o seu gosto”", "“Because it matches your taste”"), 0, L("O sistema não conhece o gosto dela. É inventado.", "The system doesn't know her taste. It's made up.")),
     (L("“Um dos mais ouvidos da loja. Escolha 2 gêneros para ver a sua vitrine”", "“One of the store's most played. Pick 2 genres to see your window”"), 7, L("Verdadeiro, e ainda mostra como mudar.", "True, and it shows how to change it.")),
     (L("Nenhum: sem histórico, não há o que explicar", "None: with no history, there's nothing to explain"), 1, L("Há um motivo, e ele é simples: é popular.", "There is a reason, and it's simple: it's popular."))], True),
  esc(L("O pedido da margem", "The margin request"), "decisao", L("Na véspera, o sócio da Vera aparece: “Tenho 200 cópias de **Improviso para Elevador** encalhadas, e a margem é ótima. Põe em primeiro para todo mundo, como se fosse sugestão da Magpie. Ninguém precisa saber.” O que você faz?", "The night before, Vera's partner turns up: “I have 200 unsold copies of **Improviso para Elevador**, and the margin is great. Put it first for everyone, as if Magpie had suggested it. Nobody needs to know.” What do you do?"),
    [(L("Ponho: a loja é dele, e vender também paga as contas", "I do it: it's his store too, and sales pay the bills"), 0, L("A vitrine passa a mentir, e quem gosta de brega recebe jazz de elevador em primeiro lugar.", "The window starts lying, and brega fans get elevator jazz in first place.")),
     (L("Recuso qualquer destaque: recomendador não mistura dinheiro", "I refuse any spot: recommenders don't mix with money"), 3, L("É honesto, mas havia um jeito de ajudar sem enganar.", "Honest, but there was a way to help without deceiving.")),
     (L("Ofereço um lugar à parte, escrito “oferta da loja”, e meço o efeito", "I offer a separate spot, labelled “store offer”, and measure its effect"), 8, L("O sócio tem sua chance, e a sugestão continua sendo sugestão.", "The partner gets his chance, and a suggestion stays a suggestion."))], True),
  esc(L("Depois da estreia", "After opening"), "impacto", L("O que você vai olhar **toda semana** para saber se a vitrine faz bem à loja inteira?", "What will you look at **every week** to know whether the window is good for the whole store?"),
    [(L("O total de cliques, que resume todo o resto", "Total clicks, which sum up all the rest"), 0, L("Cliques sobem até quando a vitrine só mostra quatro discos.", "Clicks go up even when the window only ever shows four records.")),
     (L("Vendas contra a popular, discos nunca vistos, reclamações e quem desligou", "Sales against the popular list, records never seen, complaints and who switched off"), 7, L("Loja, bandas e fregueses: os três lados têm um número.", "Store, bands and customers: all three sides have a number.")),
     (L("O NDCG nos dados antigos, treinando de novo toda semana", "NDCG on old data, retraining every week"), 2, L("Ajuda a achar defeito, mas não vê venda, queixa nem quem foi embora.", "It helps find faults, but sees no sales, complaints or people leaving."))]),
 ]}
assert sum(d["pontos"] if "pontos" in d else max(o["pontos"] for o in d["opcoes"]) for d in PROJETO["decisoes"]) == 100
