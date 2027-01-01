# Moradores do vale

Os quatro do primeiro mapa (`greenfall-01`). A história está em [12-historia-do-vale.md](12-historia-do-vale.md). Falas em `src/data/world/npcs.ts`; a escolha, em `src/sim/quests/SmallTalk.ts`. O que está em "esconde" é guia de escrita: o jogo sugere, não confirma.

## Como as falas funcionam

- `after`: vale depois de a missão ser entregue. Conta a última etapa alcançada na ordem da lista.
- `during`: vale entre aceitar e entregar. Soma-se à etapa e é dita antes dela.
- `text` pode ser uma fala ou uma lista. A cada conversa sai uma ainda não ouvida; ouvidas todas, a mais antiga. Ao fechar o jogo, recomeça.
- A conversa abre no texto da missão quando há uma pronta para entregar, ou quando a única do morador ainda não foi aceita. Em andamento, aparece a fala, e a missão abre ao ser escolhida.
- No vale, toda etapa `after` tem ao menos duas falas, de até 160 caracteres, sem exclamação e sem marcar o gênero do jogador.

## Maeve, anciã

- **Quer** que todos voltem. Conta as pessoas, não os dias.
- **Esconde** que conheceu um dos doze nomes do marco. Antes de `q-shields`, ninguém diz qual; ela só nota que um está mais gasto.
- **Voz:**
  1. Começa pelo costume ou pela lembrança e termina com uma virada seca.
  2. Corrige a palavra dos outros: "não quer a estrada, quer que ninguém passe por ela".
  3. Não dá ordens de combate e não pede pena.

## Bram, ferreiro

- **Quer** o ferro da pedreira e não precisar agradecer.
- **Esconde** que se importa. Conserta de graça e cobra em resmungo.
- **Voz:**
  1. Tudo vira negócio: preço, oferta, estoque, cobrança.
  2. Nega primeiro ("Pressa? Nenhuma.") e se entrega na frase seguinte.
  3. Frases curtas, de balcão. Elogio só para o trabalho, nunca para a pessoa.

## Ilda, boticária

- **Quer** saber de onde vem a água doente, mais do que curá-la.
- **Esconde** que espera Nuno voltar, quanto a doença a fascina, e que os remédios dela começam na mesma gelatina que todos temem.
- **Voz:**
  1. Fala como receita: dose, ordem, contagem, "anote".
  2. Trata o horrível como dado de caderno.
  3. Diz a verdade incômoda por último, sem suavizar.

## Tobin, caçador

- **Quer** a mata como era e o pomar em paz.
- **Esconde** o medo. Diz que é costume, vento ou sono.
- **Voz:**
  1. Frases de duas a oito palavras, muitas sem sujeito.
  2. Só afirma o que viu: rastro, pisada, barulho. Gente ele explica por bicho.
  3. Não comenta sentimento; conta um gesto pequeno e para.

## Entre eles

| | |
|---|---|
| Maeve e Tobin | Ela sabe que ele não pede ajuda. Ele leva maçã azeda; ela faz careta e come. |
| Maeve e Bram | Ela vê o que ele não diz e deixa passar. |
| Maeve e Ilda | Depois da torre, Maeve sabe de Nuno e não conta. Ilda percebe e não pergunta. |
| Bram e Ilda | Ela reclama do barulho da forja; para ele, é sinal de que tudo voltou ao normal. |
| Bram e Tobin | Bram ri dele pelas costas e compra as presas. Tobin diz que Bram cantando espanta a caça. |
| Ilda e Tobin | Ele esconde os machucados. Ela sempre descobre. |

## Pistas, na ordem

1. Geleias pela água, goblins da serra: tudo desce.
2. Um nome do marco continua inteiro, e alguém passa a mão nele.
3. Os goblins vieram fugindo; quem paga quer a estrada vazia.
4. Bicho não se acorrenta sozinho, e a corrente é do ferro de Bram.
5. Estrada, água e torre juntas não são azar: alguém quer o vale fechado.
6. Só depois de `q-aldric` os moradores dizem o nome.
