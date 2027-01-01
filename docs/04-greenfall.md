# Greenfall completo (Etapa 5)

Dados em `src/data/world` (mapas, moradores, missões, papéis) e `src/data/enemies`. Lutas medidas em [lutas-greenfall.md](lutas-greenfall.md), refeito por `npm run balance`.

## Mapas

| Mapa | Níveis | O que tem |
|---|---|---|
| Vale de Greenfall | 1 a 10 | Vila com ferreiro e boticária, santuário, pomar, moinho, nascente, acampamento goblin, pedreira, torre caída |
| Campos e Mata do Norte | 7 a 16 | Lavouras, toca dos lobos, covil dos bandidos, posto da estrada |
| Gruta da Nascente | 10 a 18 | Caverna escura, lago, mineração abandonada |
| Forte da Ordem da Brasa | 14 a 22 | Acampamento do cerco, pátio, alas, antessala e salão do chefe |

Na 0.7.0 estes mapas foram refeitos muito maiores. Passagens, marcos de viagem, retorno depois da queda e elites escondidos: [07-mundo-grande.md](07-mundo-grande.md).

- **M** mostra os mapas visitados, com moradores, passagens, missões e lugares descobertos.
- Elites voltam em alguns minutos e o chefe em dez, contados em tempo de jogo, mesmo que se saia do mapa.

## Inimigos

| Tipo | Quem | Como luta |
|---|---|---|
| Comum | Geleia, goblin, javali | Um golpe avisado. O javali investe em linha reta; se bater numa parede, fica tonto |
| Agressivo | Lobo, bandido | Percebe de mais longe, salta ou estoca |
| À distância | Geleia da gruta, arqueiro | Recua para manter distância; o visco deixa lento |
| Defensivo | Escudeiro | De frente, o escudo corta metade do dano. Contorne, atordoe ou espere o golpe dele |
| Elite | Grukk, Presa-Cinza, Corvo, Mãe Musgo | Golpes próprios e chamado de reforço; golpes leves não o interrompem |
| Chefe | Sir Aldric | Três fases: duelo, companheiros e brasas que caem, fúria com fogo em leque |

- Todo golpe perigoso é desenhado no chão antes de sair. O aviso nunca encurta, nem na última fase.
- Até dois inimigos corpo a corpo e três atiradores atacam ao mesmo tempo; os outros cercam. Elites e chefe não esperam a vez.
- Quem é chamado não dá experiência nem saque e some com quem chamou.
- Se o jogador cai ou foge, o chefe volta ao lugar e se refaz.
- Metas de duração: comum 3 a 5 s, elite 15 a 25 s, chefe 2 a 4 min. O simulador joga com poucos erros; uma pessoa tende a levar mais.

## Moradores, missões e papéis

- **G** fala e lê. "!" é missão nova; "?" amarelo, recompensa a receber.
- Quatorze missões contam a história até Sir Aldric: oito no vale e seis nos três mapas seguintes. Cinco contratos podem ser repetidos.
- A história do vale, a ordem das missões e a conta da experiência: [12-historia-do-vale.md](12-historia-do-vale.md).
- Um papel lido antes de aceitar a missão já conta. Se a recompensa é uma peça e a mochila está cheia, a missão espera.
- Arma de recompensa é sempre do tipo que está na mão.
- A história aparece só em falas curtas, missões e treze papéis. Nada interrompe a caça.
- **J** abre o diário.

## Lojas

- Bram vende oito peças do nível do personagem, sempre com as três armas, e renova a vitrine de tempos em tempos. Compra materiais.
- Ilda vende poções e compra gelatina e orelhas de goblin.
- Peças se desmontam na mochila (**I**), que já paga o valor delas. Comprar e desmontar nunca dá lucro.

## Salvamento

Ver [07-mundo-grande.md](07-mundo-grande.md).
