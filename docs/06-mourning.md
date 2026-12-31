# Pântanos de Mourning (Etapa 7, região 2)

Níveis 20 a 40. Dados nos mesmos lugares de Greenfall: `src/data/world` e `src/data/enemies`. Lutas medidas em [lutas-mourning.md](lutas-mourning.md), refeito por `npm run balance`. As regras gerais (passagens, avisos, elites, chefe) são as de [Greenfall](04-greenfall.md).

A Etapa 7 foi dividida por região: cada uma sai com versão própria. Faltam Ashkar (41 a 60), Vhaldor (61 a 80), Nox (81 a 100) e o instalador final.

## Como se chega

Pela fenda atrás do obelisco, no salão do forte. Ela fica aberta desde o início; o que a guarda é Sir Aldric. A primeira missão da região, "A fenda no salão", vem de Maeve depois que ele cai.

## Mapas

| Mapa | Níveis | O que tem |
|---|---|---|
| Cais do Pranto | 20 a 30 | O último posto habitado, com curandeiro e ferreira; brejo dos sapos, mata dos fios |
| Vila Submersa | 25 a 35 | Praça alagada, cemitério aberto, casa do barqueiro, entrada da cripta |
| Ninho da Viúva | 28 a 38 | Mata fechada de teias, cabana da bruxa, covil da Viúva |
| Cripta do Segundo Santuário | 34 a 40 | Masmorra: degraus, nave, ossário, antecâmara e altar |

Na 0.7.0 estes mapas foram refeitos muito maiores: [07-mundo-grande.md](07-mundo-grande.md).

A névoa passa pelos quatro mapas no lugar da sombra das nuvens. A mata e a cripta são mais escuras.

## Inimigos

| Tipo | Quem | Como luta |
|---|---|---|
| Comum | Sapo bexiguento | A língua puxa quem ficou na linha; cospe veneno; cai de barriga |
| Comum | Afogado | Lento e pesado: golpes leves quase não o interrompem. O abraço deixa lento |
| Agressivo | Aranha do charco | Ferroada e bote venenosos |
| Agressivo | Ossada | Dois cortes, giro e estocada. Resiste a lâmina, teme magia |
| À distância | Tecelã pálida | A teia prende os pés para as outras chegarem |
| À distância | Ossada arqueira | Flecha reta, ou ossos que caem onde você está |
| À distância | Bruxa do charco | Praga que persegue devagar; poça de veneno que ferve depois do aviso |
| Elite | Papo-Velho, Barqueiro Afogado, Anciã Urda, Viúva de Mourning, Capitão sem Nome | Golpes próprios; quatro dos cinco chamam reforço |
| Chefe | Morvana, a Mãe do Pranto | Três fases: cajado e pragas; chama os filhos e lágrimas caem do teto; maré em leque e poças |

## Veneno

- Cada golpe venenoso soma uma dose; cabem cinco. Cada dose fere uma vez por segundo e acaba sozinha.
- Enquanto há veneno, a vida não se recupera sozinha. **Poção de vida corta o veneno na hora.**
- Poça fere quem fica dentro, sem interromper golpes.
- "Resistência a veneno e fogo" aparece em peitoral, botas e amuleto, com limite de 60%.

## Equipamento elementar

A partir do nível de item 21, armas podem vir com um elemento, no máximo um por peça. Ele age só nos ataques básicos, para não multiplicar habilidades que acertam muitos inimigos.

| Elemento | Efeito | Valor médio |
|---|---|---|
| Fogo | Incendeia por 2 s | 16% do poder |
| Gelo | Deixa lento por 1,5 s; elites e chefes sentem menos | 20% |
| Veneno | Uma dose de 4 s por golpe, até cinco | 7% do poder por dose |
| Raio | 15% de chance de faísca | 30% do poder |

Premissa: cada elemento vale de 3% a 5% do dano de quem ataca sem parar, o mesmo que as outras propriedades. A tabela de força das raridades em [progressao.md](progressao.md) já os conta.

- Cada tipo de peça ganhou dois modelos novos, nos níveis 24 e 34.
- Quatro lendários novos, a partir do nível de item 24: Presa da Viúva (adagas), Lágrima de Morvana (cajado), Manto da Carpideira (peitoral) e Aliança do Afogado (anel). O tipo de peça que já tinha um lendário passa a sortear entre os dois.

## Moradores, missões e papéis

- **Nessa**, barqueira. **Osmar**, curandeiro, vende poções e compra glândula de sapo e erva de velório. **Dalva**, ferreira, vende equipamento e compra seda, ossos e moedas de afogado.
- Onze missões levam até Morvana, e quatro contratos podem ser repetidos.
- Oito papéis contam quem ela era, o que foi a Ruptura e apontam para o leste, a próxima região.

## Salvamento

Personagens salvos na 0.6.0 com peças de Mourning não abrem em versões anteriores.
