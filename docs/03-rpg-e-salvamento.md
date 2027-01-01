# RPG e salvamento

Números em `src/data/balance/{attributes,items}.ts`, `src/data/items` e `src/data/loot`. Efeito medido em [progressao.md](progressao.md), refeito por `npm run balance`.

## Atributos

Três pontos por nível, gastos na tela **C**. A classe só muda os valores iniciais.

| Atributo | Serve para |
|---|---|
| Força | Dano de espada e martelo, metade da lança, um pouco de besta e arco, defesa |
| Destreza | Dano de arco e besta, metade de adagas e lança, crítico, velocidade de ataque |
| Inteligência | Dano de cajado e livro, mana e sua regeneração |
| Vitalidade | Vida, defesa, um pouco de martelo e livro |
| Agilidade | Metade das adagas, velocidade de movimento e recarga da esquiva |
| Sorte | Crítico, qualidade do saque, um pouco do cajado |

- Acima de 18 + 1,2 por nível, cada ponto vale metade, para que um atributo só não resolva tudo.
- Tetos: crítico 50%, velocidade de movimento +25%, velocidade de ataque +30%, recarga das habilidades −30%.
- Redistribuir é gratuito e a qualquer hora.

## Equipamento

- Dezesseis lugares: um para cada um dos oito tipos de arma, cabeça, peito, mãos, pernas, pés, pescoço e dois anéis. As teclas 1, 2 e 3 sacam as três armas escolhidas na mochila. Só a arma na mão conta.
- Qualquer classe veste qualquer peça. A única exigência é o nível do item, que deixa de valer depois da primeira [ascensão](05-ascensao.md).
- Raridades: comum, incomum, raro, épico, lendário (0, 1, 2, 3 e 3 propriedades). Um conjunto lendário completo vale perto de 26% a mais que um comum do mesmo nível. Todo lendário tem um efeito próprio.
- Cada nível de item vale 2,5% a mais que o anterior.
- Depois de 30 equipamentos sem um épico, a chance cresce a cada novo item.
- Vestir, tirar e desmontar são operações inteiras: ou acontecem por completo, ou nada muda.

### Roupa de mago

Chapéu e túnica, cinco modelos cada, nos mesmos níveis das outras peças (1, 6, 16, 24 e 34). Números em `CLOTH` (`src/data/balance/items.ts`).

- Têm 60% da defesa do elmo ou do peitoral do mesmo nível e dão mana: 5 no chapéu e 8 na túnica, no nível 1, crescendo 2,5% por nível como o resto.
- As propriedades são outras: Inteligência, Vitalidade, Agilidade, Sorte, vida, mana e regeneração de mana; recarga só no chapéu e resistência a veneno e fogo só na túnica. Nada de Força, Destreza ou defesa.
- Qualquer classe pode vestir. Quando sai uma peça de cabeça ou de peito, ela é de pano em 60% das vezes para quem leva cajado ou livro nas teclas 1, 2 e 3, e em 15% para os outros. Vale para saque, loja e recompensa de missão.
- O mago já começa vestido com o Chapéu e a Túnica de Aprendiz.
- Lendários continuam sendo só das peças comuns.

## Saque

- Itens caem no chão com nome na cor da raridade e são recolhidos ao passar perto. Com a mochila cheia (40 peças), a peça fica no chão por três minutos. Moedas, poções e materiais não ocupam espaço.
- Lojas: veja [Greenfall](04-greenfall.md). Desmontar rende moedas, para que nada recolhido seja inútil.
- Poções: teclas 4 e 5, com efeito aos poucos e recarga.

- **Armas mais suas** (0.14.0): quando cai uma arma, metade das vezes ela é sorteada só entre as três escolhidas; na outra metade, entre as oito. O número é `OWN_ARM_CHANCE`.

## Inimigos

Cada área tem uma faixa de níveis, e os inimigos acompanham o jogador dentro dela. Morrer não tira nada.

## Salvamento

- Grava sozinho: segundos depois de algo importante, a cada minuto, na pausa, ao voltar ao título e ao fechar.
- No aplicativo, um arquivo por personagem, em `personagens` dentro da pasta de dados do usuário. A gravação vai para um arquivo temporário, é relida e só então troca de lugar com o atual. Ficam as quatro versões anteriores.
- No navegador (desenvolvimento), usa IndexedDB com o mesmo formato.
- Ao abrir, o arquivo é validado por inteiro: itens desconhecidos, repetidos ou no lugar errado são recusados. Se o último não servir, a lista oferece a versão anterior e avisa.
- O formato é numerado. Ao mudá-lo, some 1 a `FORMAT` em `src/services/save/format.ts` e acrescente a conversão do anterior. Arquivos de versões mais novas são recusados sem alteração.
- Itens guardam o sorteio, não o valor final: mudar o balanceamento corrige também os itens já obtidos.
