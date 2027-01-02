# Ficha da base do Magpie.rec

A loja Lado B, os discos, as bandas, os 600 ouvintes e os recibos **não existem**. Tudo sai de `ferramentas/dados/`, com semente fixa: rodar de novo dá os mesmos números.

## O que tem

| Parte | Tamanho | Onde |
| --- | --- | --- |
| Discos | 96, em 8 gêneros, com etiquetas e uma frase de encarte em português e inglês | `ferramentas/dados/discos.txt` |
| Visitas à vitrine | 600 ouvintes, 26 semanas, 10 lugares por vitrine | `loja.py`, `eventos()` |
| Escutas (o que foi ouvido até o fim) | 12.236, das quais 3.822 têm nota de 1 a 5 | `cadernos/escutas.csv` |
| Recibos do caixa | 1.158, com 16 itens | `loja.py`, `recibos()` |

## Como a loja nasce

1. Cada ouvinte ganha um gosto por gênero, sorteado, e uma parte que etiqueta nenhuma descreve. Cerca de um terço muda de gosto entre as semanas 12 e 18.
2. A vitrine mostra quase sempre os discos mais conhecidos. Quem é curioso folheia a caixa do gênero de que gosta.
3. O lugar pesa: o primeiro disco é sempre visto, e o décimo, em 29% das vezes (`1 / log2(posição + 1)`).
4. Visto o disco, a chance de ouvir até o fim depende da afinidade. Ouvir e comprar deixam o disco mais conhecido, e a vitrine seguinte muda por causa disso.
5. Dar nota é raro e não é por acaso: quem compra dá nota mais vezes. Há gente que só dá nota alta e gente que nunca dá 5.
6. "Sapo na Chuva", da Banda da Garagem, chegou agora e nunca foi mostrado.
7. Nos recibos há pares plantados, como agulha e escova. A sacola está em quase todos e serve de armadilha para a confiança.

## Como se mede

O treino usa as semanas 1 a 21, e a prova, as semanas 22 a 26. Os métodos em NumPy estão em `ferramentas/dados/metodos.py`, e as bancadas, em `ferramentas/gerar_medidas.py`. As duas torres e o SASRec foram treinados uma vez em PyTorch, com três sementes, e a média está em `ferramentas/dados/modelos.json`.

A coluna "a pessoa gostaria" usa a afinidade verdadeira, que só existe porque a loja é inventada. Numa loja de verdade ninguém tem esse dado.

## O que não dá para concluir

- Que o método vencedor aqui vence em outro lugar. A base é pequena, e nós escolhemos as regras dela.
- Que pessoas reais se comportam assim. Gosto, curiosidade e mudança são sorteios simples.
- Que uma diferença pequena entre duas configurações importa. Em muitos casos ela cabe no acaso.
- Que os métodos de nota são muito diferentes entre si. A prova tem só 372 notas, e as distâncias entre vizinhos, SVD e a média da pessoa cabem no acaso (`duvidas`, em `conteudo/medidas.json`).
- Que as perguntas de entrada renderiam tanto com gente de verdade. Aqui os 2 gêneros saem do gosto verdadeiro, sem erro.
- Qual método aproveita melhor os cliques. A base guarda escutas, compras e notas, mas não cliques.
- Como seria um catálogo de 20 mil discos. O laboratório das etapas (mundo 8) usa vetores sorteados, e não discos.
- O resultado exato das configurações escolhidas. Elas foram vistas na mesma prova que dá o número final, e isso costuma favorecer um pouco quem venceu.
- Qualquer coisa sobre idade, gênero ou renda: a base não tem esses dados, de propósito.

## Licença

CC BY-NC-SA 4.0, como o resto do conteúdo.
