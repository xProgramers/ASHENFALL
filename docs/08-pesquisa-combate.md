# Pesquisa: combate de jogos parecidos

Notas de 31/12/2026. **Nada aqui foi implementado nem decidido.** É material para conversar depois do teste geral.

**Limite da pesquisa:** a rede desta sessão não abre os sites. Tudo o que é dito de outros jogos vem dos resumos da busca, e não da leitura das páginas. Muitas são guias e críticas, não falas dos criadores. Conferir na fonte antes de copiar um número. O que é dito do Ashenfall vem do código e das tabelas de luta.

## O que cada jogo faz de interessante

| Jogo | Ideia | Fonte |
|---|---|---|
| Hades e Hades 2 | Atacar durante a esquiva vira um golpe próprio (dash-strike), diferente em cada arma. Atacar no meio da esquiva encerra a invulnerabilidade: é uma troca | [Maxroll](https://maxroll.gg/hades-2/guides/hades-2-beginners-guide), [Hades Wiki](https://hades.fandom.com/wiki/Unblockable) |
| Hades 2 | Segurar o botão de ataque carrega uma versão mais forte, que gasta magia | [Game8](https://game8.co/games/Hades-2/archives/453563) |
| Path of Exile 2 | Cada golpe enche uma barra de atordoamento. Cheia, o inimigo fica parado e aberto | [Conquest Capped](https://conquestcapped.com/guides/path-of-exile-2/crowd-control/), [Sportskeeda](https://sportskeeda.com/esports/path-exile-2-poe2-stun-enemies-how-stun-threshold) |
| Diablo 4 | O chefe não é controlado direto: lentidão, empurrão e atordoamento enchem uma barra. Cheia, ele cai por alguns segundos e sofre mais dano | [Icy Veins](https://www.icy-veins.com/d4/guides/crowd-control-status-effects), [Dot Esports](https://dotesports.com/diablo/news/what-counts-as-crowd-control-in-diablo-4) |
| Diablo 3 e 4 | Elites aparecem em qualquer lugar com poderes sorteados: cercar com muro, teleportar, congelar, veneno ao morrer. No Diablo 3, limitar as combinações deixou os encontros previsíveis | [Maxroll](https://maxroll.gg/d4/resources/elites-affixes), [Blizzard Watch](https://blizzardwatch.com/2015/07/11/combat-elite-monster-affixes-diablo-3/), [Diablo Wiki](https://di.diablowiki.net/Boss_mods) |
| No Rest for the Wicked | Atacar e esquivar gastam fôlego. Aparar na hora certa vale muito mais que bloquear | [GameSpot](https://gamespot.com/articles/no-rest-for-the-wicked-is-brutal-and-ambitious-but-a-little-confused/1100-6523135/), [Digital Trends](https://digitaltrends.com/gaming/no-rest-for-the-wicked-preview) |
| Hyper Light Drifter | A espada recarrega a pistola: quem atira precisa voltar a lutar de perto. Inimigo comum é simples sozinho e fica perigoso em grupo | [PC Gamer](https://www.pcgamer.com/hyper-light-drifter-hands-on-distilling-design-down-to-the-good-meth), [Game Developer](https://gamedeveloper.com/design/how-i-hyper-light-drifter-i-balances-difficulty-with-fairness) |
| V Rising | WASD com mira no mouse e habilidades que dependem de acertar a mira | [Stunlock](https://blog.stunlock.com/interview-with-the-vampire/) |
| Death's Door, Moonlighter | O primeiro é elogiado pela precisão e por inimigos justos; o segundo, criticado por poucas técnicas | [NME](https://nme.com/reviews/game-reviews/deaths-door-review-2998793), [GameSpot](https://gamespot.com/reviews/moonlighter-review-open-for-business/1900-6416930/) |

**Sensação de impacto.** Um estudo de 2022 comparou jogos de ação bem e mal avaliados. As três coisas que mais pesaram foram a pausa no acerto, o som casado com o golpe e a câmera ([arXiv 2208.06155](https://arxiv.org/abs/2208.06155)).

**O alerta.** O Path of Exile 2 quis um combate mais lento e pensado e foi mal recebido numa grande atualização de 2025: monstros rápidos alcançando o jogador sem parar, e vida demais. Um dos consertos foi cortar 25% da vida deles ([PC Gamer](https://www.pcgamer.com/games/rpg/path-of-exile-2s-disastrous-new-update-reveals-the-core-tension-at-the-heart-of-its-design-how-do-you-make-a-game-with-meaningful-combat-when-everyone-just-wants-to-blast-monsters), [AOL](https://www.aol.com/path-exile-2-dev-announces-105937362.html)). Num jogo de grind, inimigo comum tem de cair rápido; o combate pensado fica para elites e chefes.

## O nosso hoje

| Tema | Ashenfall 0.7.0 | Diante dos outros |
|---|---|---|
| Mover e atacar | Ataca andando, sem perder o alvo; o comando apertado cedo é lembrado por 120 ms | **Forte** |
| Variedade de armas | 8 armas, 80 habilidades diferentes, dano equilibrado | **Forte** |
| Aviso dos golpes | Todo golpe inimigo tem preparação, de 360 a 1150 ms | **Forte** |
| Grupos | Só 2 inimigos comuns de perto e 3 de longe atacam ao mesmo tempo; os outros cercam | **Forte**, técnica usada em outros jogos ([Tuts+](https://code.tutsplus.com/battle-circle-ai-let-your-player-feel-like-theyre-fighting-lots-of-enemies--gamedev-13535t)) |
| Pausa no acerto | De 25 ms (adaga) a 130 ms (martelo), mais tremor e clarão | **Bom**; o som é provisório, e o estudo o põe entre os três que mais pesam |
| Bloqueio | Tira 70% do dano, sem custo, mas prende no lugar. Na janela de 150 ms, atordoa e fortalece a resposta. Na 0.8.0 a espada ganhou escudo | **Bom** |
| Esquiva | 320 ms, invulnerável em 200 deles. Não dá para atacar durante ela | **Falta** a ligação com o ataque |
| Quebrar a guarda de chefes | Não há barra. Golpes comuns não interrompem elites e chefes, e o atordoamento dura menos neles | **Falta** |
| Elites | Fixos e com nome, sempre com os mesmos golpes. Os Ecos (inimigos comuns mais fortes) só surgem depois da primeira ascensão e não têm poderes novos | **Falta** surpresa para o grind |
| Combinar efeitos | Fogo, gelo, veneno e sangue existem, mas quase nunca reagem entre si | **Falta** |
| Segurar para carregar | Não existe | **Falta**, menos urgente |

### Longe contra perto

Média da vida perdida nas nossas tabelas de luta, com o jogador automático:

| Inimigos | Espada, adagas, martelo e lança | Arco, besta, cajado e livro |
|---|---|---|
| Comuns de Greenfall | 16% a 31% | 5% a 8% |
| Comuns de Mourning | 24% a 35% | 17% a 21% |
| Elites e chefes de Greenfall | 51% a 74% | 47% a 62% |
| Elites e chefes de Mourning | 56% a 68% | 56% a 61% |

No começo do jogo, quem luta de longe corre bem menos risco e mata no mesmo tempo. Depois a diferença diminui. É um robô jogando: o teste de uma pessoa decide se incomoda.

## Rascunho de plano

Em ordem de quanto muda a luta pelo trabalho que dá. Cada item é independente.

1. **Golpe de esquiva.** Atacar durante a esquiva sai como um golpe próprio de cada arma e encerra a invulnerabilidade.
2. **Barra de quebra em elites e chefes.** Todo golpe enche um pouco; martelo, bloqueio na hora certa e atordoamentos enchem muito. Cheia, o inimigo cai por alguns segundos e sofre mais dano. Exige refazer o equilíbrio dos chefes.
3. **Elites sorteados.** Um inimigo comum surge às vezes mais forte, com um ou dois poderes visíveis (muro, teleporte, rastro de fogo, escudo para os aliados) e prêmio melhor. Aproveita o que já existe nos Ecos, desde o começo do jogo. É o que mais combina com mapas grandes e grind.
4. **Sons de impacto.** Já está na lista de afazeres; a pesquisa sugere adiantar.
5. **Reações entre efeitos.** Poucas e claras: gelo e depois martelo estilhaça; fogo no veneno explode.
6. **Risco para quem luta de longe,** em Greenfall. Mais inimigos que avancem ou cerquem, em vez de tirar dano do arco.
7. **Ataque carregado,** segurando o botão. Hoje segurar repete o golpe, então mudaria um controle já aprovado.

**O que não copiar:** fôlego que limite ataque e esquiva. Trava o movimento, e o pedido foi por fluidez.
