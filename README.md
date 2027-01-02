# Magpie.rec

**Escute. Sugira. Abra espaço.** · *Listen. Suggest. Leave room.*

Jogo gratuito e bilíngue (PT/EN) para aprender **sistemas de recomendação** com Python: Apriori, TF-IDF, filtragem colaborativa com KNN, SVD, ALS, BPR, início frio, duas torres, SASRec, MMR, teste A/B e Thompson Sampling, sempre com linha de base, medida e limites. É o 54º jogo da [Code Fauna](https://yucavalcante.com/code-fauna/).

- Jogar: https://yucavalcante.com/magpie-rec/
- Ementa: https://yucavalcante.com/magpie-rec/ementa/
- Aulas para ler, sem JavaScript: https://yucavalcante.com/magpie-rec/aulas/

## O que tem

- 12 mundos, 36 missões, um caso novo em cada uma e um projeto final com nota. Cerca de 16 horas.
- **Exercícios da loja**: montar a vitrine, contar e podar recibos como o Apriori, preencher as contas, escolher vizinhos, mexer nos números escondidos de uma pessoa, perguntar o mínimo a quem acabou de chegar, passar as semanas de uma vitrine que aprende com ela mesma e repartir visitas como um bandit.
- **Bancada**: preveja, escolha a configuração, rode, leia o caderno e veja a vitrine que saiu.
- **Python de verdade** no navegador (Pyodide), com NumPy.
- **Oficina livre**: regras de associação nas suas compras, sem enviar nada; as bancadas sem objetivo; e uma capa de disco para baixar.
- Três cadernos do Google Colab (`cadernos/`): notas com Surprise, ALS e BPR com implicit, e duas torres em PyTorch.
- Certificado, revisão espaçada, "Já sei um pouco" e conta.

## A loja e as medidas

São 96 discos, 600 ouvintes e 26 semanas, tudo inventado e gerado por código com semente fixa (`ferramentas/dados/`). Nenhuma banda, capa ou pessoa existe. A [ficha da base](conteudo/FICHA-DA-BASE.md) conta como ela nasce e o que não dá para concluir dela. Os resultados das bancadas ficam em `conteudo/medidas.json`, e os de NumPy são refeitos e conferidos em todo pull request. As duas torres e o SASRec foram medidos uma vez com PyTorch (`ferramentas/medir_modelos.py`), e o jogo diz isso na tela.

## Como mexer

Site estático, sem etapa de build. Para abrir: `python3 -m http.server 8765` na raiz.

| Onde | O quê |
| --- | --- |
| `ferramentas/ato1.py` a `ato4.py`, `projeto_final.py` | missões e projeto, nos dois idiomas |
| `ferramentas/gerar_conteudo.py`, `gerar_paginas.py`, `gerar_cadernos.py` | escrevem `conteudo/jogo.json`, as páginas e os cadernos |
| `ferramentas/dados/loja.py`, `metodos.py` | a loja simulada e os métodos em NumPy |
| `ferramentas/gerar_medidas.py`, `medir_modelos.py` | calculam os resultados das bancadas |
| `ferramentas/arte/` | desenha capas, personagens e a loja |
| `js/jogo/tipos.js`, `bancada.js`, `medidas.js` | os exercícios da loja, as bancadas e os quadros de resultado |
| `js/jogo/oficina.js`, `cesta.js` | a oficina livre e as contas de cesta feitas no aparelho |

## Testes

```sh
pip install numpy==2.4.6
for g in conteudo medidas paginas cadernos; do python3 ferramentas/gerar_$g.py --conferir; done
python3 ferramentas/conferir_respostas.py && python3 ferramentas/conferir_codigo.py && node ferramentas/conferir_exercicios.mjs
mkdir -p code-fauna/js && echo "// vazio" > code-fauna/js/medicao.js
npm install --no-save playwright axe-core && python3 -m http.server 8765 &
node testes/jogo.mjs && node testes/conta.mjs && node testes/acessibilidade.mjs
```

## Licenças

Código sob AGPL-3.0 (`LICENSE`); conteúdo educacional e arte sob CC BY-NC-SA 4.0 (`LICENSE-CONTEUDO`). Fontes tipográficas sob SIL OFL (`fontes/`). Nome e logo seguem a política de marca da Code Fauna.
