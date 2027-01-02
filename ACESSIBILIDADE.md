# Acessibilidade · Magpie.rec

Meta: WCAG 2.2 nível AA no jogo, na ementa, nas aulas e na página 404. Este documento conta o que foi conferido e o que falta. **Não é uma declaração de conformidade.**

## Conferido em 02/01/2027

- **Teste automático** (`testes/acessibilidade.mjs`, em todo pull request): axe-core com as regras WCAG 2.0 a 2.2, A e AA, mais boas práticas, em computador (1280 × 900), iPhone 13 emulado e 320 px, em português (com movimento reduzido) e inglês. Passa por início, mundo, caderno, selos, oficina livre, a ave, fontes, certificado, revisão, projeto, cada tipo de pergunta (vitrine, tabelas, bandit, bancada e Python incluídos), antes de responder, com aviso e com acerto. Resultado: zero problemas.
- O mesmo teste reprova rolagem lateral e alvo de toque menor que 24 × 24 px.
- **Jogo inteiro** (`testes/jogo.mjs`): as 36 missões, o projeto, a oficina livre e as falhas de rede com "Tentar de novo".

## O que o jogo faz

- Tudo funciona por teclado; nada exige arrastar. A ordem se muda com botões Subir e Descer.
- Pôr um disco na vitrine, contar, podar e perguntar são botões comuns, com nome e estado para leitor de tela. As capas são enfeite: o título do disco está sempre escrito.
- Nas tabelas de contas, cada campo tem o nome da linha e da coluna. No celular, tabela larga rola dentro da própria moldura, com a primeira coluna parada.
- Nas bancadas, todo resultado é texto ou tabela; as barras só repetem o número escrito ao lado.
- O editor de Python é um campo de texto comum: Tab sai do campo, e o recuo tem botão próprio.
- Acerto, erro e meta cumprida têm símbolo e texto, além da cor.
- Texto maior, mais contraste, animações e sons nos ajustes. "Reduzir movimento" do sistema é respeitado.
- Sem tempo, ranking ou perda por ficar dias sem jogar.
- As aulas funcionam sem JavaScript.

## Falta

- Testar com leitores de tela de verdade (NVDA, VoiceOver e TalkBack).
- Testar com pessoas do público e em celulares reais, com zoom de 200%.

Encontrou uma barreira? Abra uma issue contando o aparelho, o navegador e a tela.
