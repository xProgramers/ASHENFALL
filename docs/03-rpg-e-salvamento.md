# RPG e salvamento (Etapa 4)

Números em `src/data/balance/{attributes,items}.ts`, `src/data/items` e `src/data/loot`. Efeito medido em [progressao.md](progressao.md), refeito por `npm run balance`.

## Atributos

Três pontos por nível, gastos na tela **C**. A classe só muda os valores iniciais.

| Atributo | Serve para |
|---|---|
| Força | Dano da espada, um pouco do arco, defesa |
| Destreza | Dano do arco, um pouco da espada, crítico, velocidade de ataque |
| Inteligência | Dano do cajado, mana e sua regeneração |
| Vitalidade | Vida e defesa |
| Agilidade | Velocidade de movimento e recarga da esquiva |
| Sorte | Crítico, qualidade do saque, um pouco do cajado |

- Acima de 18 + 1,2 por nível, cada ponto vale metade, para que um atributo só não resolva tudo.
- Tetos: crítico 50%, velocidade de movimento +25%, velocidade de ataque +30%, recarga das habilidades −30%.
- Redistribuir é gratuito e a qualquer hora.

## Equipamento

- Onze lugares: espada, arco, cajado, cabeça, peito, mãos, pernas, pés, pescoço e dois anéis. Cada tipo de arma tem o próprio lugar, e 1, 2 e 3 sacam o que está nele. Só a arma na mão conta.
- Adagas ocupam o lugar da espada até ganharem golpes próprios, na Etapa 6.
- Qualquer classe veste qualquer peça. A única exigência é o nível do item.
- Raridades: comum, incomum, raro, épico, lendário (0, 1, 2, 3 e 3 propriedades). Um conjunto lendário completo vale perto de 26% a mais que um comum do mesmo nível. Todo lendário tem um efeito próprio.
- Cada nível de item vale 2,5% a mais que o anterior.
- Depois de 30 equipamentos sem um épico, a chance cresce a cada novo item.
- Vestir, tirar e desmontar são operações inteiras: ou acontecem por completo, ou nada muda.

## Saque

- Itens caem no chão com nome na cor da raridade e são recolhidos ao passar perto. Com a mochila cheia (40 peças), a peça fica no chão por três minutos. Moedas, poções e materiais não ocupam espaço.
- Ainda não há lojas (Etapa 5). Desmontar rende moedas, para que nada recolhido seja inútil.
- Poções: teclas 4 e 5, com efeito aos poucos e recarga.

## Inimigos

Cada área tem uma faixa de níveis, e os inimigos acompanham o jogador dentro dela: santuário 1–3, bosque 1–6, acampamento 3–10. Morrer não tira nada.

## Salvamento

- Grava sozinho: segundos depois de algo importante, a cada minuto, na pausa, ao voltar ao título e ao fechar.
- No aplicativo, um arquivo por personagem, em `personagens` dentro da pasta de dados do usuário. A gravação vai para um arquivo temporário, é relida e só então troca de lugar com o atual. Ficam as quatro versões anteriores.
- No navegador (desenvolvimento), usa IndexedDB com o mesmo formato.
- Ao abrir, o arquivo é validado por inteiro: itens desconhecidos, repetidos ou no lugar errado são recusados. Se o último não servir, a lista oferece a versão anterior e avisa.
- O formato é numerado. Ao mudá-lo, some 1 a `FORMAT` em `src/services/save/format.ts` e acrescente a conversão do anterior. Arquivos de versões mais novas são recusados sem alteração.
- Itens guardam o sorteio, não o valor final: mudar o balanceamento corrige também os itens já obtidos.
