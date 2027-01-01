# Som e música

## Golpes

`public/assets/audio/golpes.ogg` guarda todas as variações em fila; `golpes.json` diz onde cada uma começa. Os dois saem de `python tools/audio/golpes.py`.

- Cada arma tem balanço e acerto próprios. Arco e besta dividem o mesmo acerto.
- Armadura e osso entram como camada por cima do golpe. A lista está em `src/game/effects/hitSounds.ts`.
- Para não cansar: a mesma variação nunca toca duas vezes seguidas, o tom varia 5%, golpes seguidos baixam até 35%, no máximo 3 acertos tocam juntos e o agudo é cortado.
- As fontes de `tools/audio/fontes` foram geradas no ElevenLabs (elevenlabs.io), em conta gratuita. **Antes de vender o jogo, conferir a licença ou gerar de novo em um plano pago.**

## Ataques básicos

Gravações mandadas pelo usuário (antes de vender o jogo, confirmar a licença da ferramenta que as gerou), em `tools/audio/fontes/basicos`. Só o ataque básico as usa; as habilidades seguem com os sons de antes. A ligação está em `BASIC`, em `src/game/effects/hitSounds.ts`.

| Arma | Gravação | Quando toca |
|---|---|---|
| Espada, adagas, martelo | espada, adaga, martelo | ao acertar |
| Lança | lanca | ao estocar; o acerto mantém a batida anterior |
| Arco e besta | arco | ao disparar |
| Cajado e livro | magia (no livro, dois semitons acima) | ao lançar |

- O `golpes.py` corta cada uma no instante do golpe e para com erro se sobrar mais de 12 ms de silêncio antes ou 250 ms de cauda fraca depois.
- De cada gravação saem 6 variações, com o tom mudando até 0,7 semitom.
- Golpe no vazio toca só o balanço.

## Peças no chão

Sinos sintetizados na hora (`treasure`, em `Sfx.ts`), do incomum ao lendário: mais notas quanto mais rara a peça. Comum cai em silêncio.

## Inimigos

Sintetizados na hora (`warn` e `fall`, em `Sfx.ts`); nada foi gravado nem comprado. A ligação está em `src/game/effects/foeSounds.ts`.

- **Aviso:** toca quando o golpe começa a ser preparado, com um som por tipo: geleia, javali, lobo, goblin, gente, aranha, sapo e osso. Golpes marcados no chão, de elites e chefes, têm um só deles, mais grave.
- **Morte:** geleia, bicho, osso e gente soam diferente.
- Há um limite de avisos ao mesmo tempo, para um grupo não virar barulho.
- Baú, barril e bigorna também têm som próprio.

## Magias

Fogo, gelo e raio são gravações de uso livre (CC0: jogo grátis ou pago, sem obrigação de crédito). Vieram do acervo do [OpenGameArt](https://opengameart.org) guardado no GitHub por [zuujis-cc0](https://github.com/zuujis-cc0). Estão já recortadas em `tools/audio/fontes/magias`.

- Cada elemento tem opções numeradas, com um som ao lançar (`a`) e outro ao acertar. A opção em uso está em `ESCOLHA`, no `golpes.py`; para trocar, mude o número e rode o script.
- O script tira o grave e varia o tom a cada uso. Ele para com erro se uma magia passar de 35% de grave (80% nos sopros aprovados de ouvido), porque grave repetido soa como tambor.
- Qual magia usa qual elemento está em `src/game/effects/spellSounds.ts`. As que ferem em série (Tempestade, Círculo de Chamas, Vórtice) tocam o acerto bem baixo.
- Duas tentativas foram reprovadas: os sons sintetizados da 0.7.1 e uma segunda versão sintetizada, que não chegou a sair.

### Magias do Mixkit

Escolhidas pelo usuário em vídeos gravados dentro de lutas do jogo.

| Som | Original no Mixkit | Onde toca |
|---|---|---|
| centelha | 1345, Short fire whoosh | ataque básico do cajado |
| arcano | 1348, Fire woosh, mais agudo e curto | ataque básico do livro e magias arcanas |
| sombra | 1346, Soft woosh fire | magias de sombra |
| vento | 2343, Cinematic whoosh magic gust | Vendaval |
| meteoro-queda, meteoro | 1344, Catapult fire whoosh; 1327, Big fire magic swoosh | queda e impacto do Meteoro |

- Só o lançamento toca; o acerto é mudo, como nos vídeos aprovados. Explosão que vem bem depois do lançamento repete o som do elemento.
- Os sons crescem e somem, sem pancada no começo (menos o impacto do Meteoro). O volume segue o equilíbrio com a música dos vídeos.
- **Licença:** a [Mixkit Sound Effects Free License](https://mixkit.co/license/) permite uso em jogos, sem crédito obrigatório, mas não permite redistribuir o arquivo solto nem junto de arquivos-fonte. Os originais ficam em `tools/audio/fontes/mixkit`, fora do Git; o `golpes.py` baixa o que faltar. O `golpes.ogg` e o `golpes.json` também ficam fora do Git, porque o repositório é público (decisão do usuário): num clone novo, rode `npm run audio` antes dos testes e do pacote (precisa de Python com numpy e scipy, ffmpeg e internet).
- Reprovados pelo usuário: estalos ("tiro"), sons tonais ("trecho de música") e golpes fortes ("potente demais"). O alvo é um sopro suave.

### Gravações CC0

Em uso: fogo, gelo e raio, opção 2. As outras da tabela são candidatas que não ficaram.

| Pacote | Autor | Usado em |
|---|---|---|
| [150 Combat Sound Effects](https://opengameart.org/content/150-combat-sound-effects) | untamedpixels | fogo-2b, gelo-1a, gelo-1b, meteoro-1b, meteoro-2b, raio-1a, raio-1b, vento-2a |
| [3 dark magic spells](https://opengameart.org/content/3-dark-magic-spells) | qubodup | sombra-1a, sombra-1b |
| [80 CC0 RPG SFX](https://opengameart.org/content/80-cc0-rpg-sfx) | rubberduck | basico-2a, fogo-3a, fogo-3b |
| [Air whoosh](https://opengameart.org/content/air-whoosh) | pyranostudios | vento-3a |
| [Cure Magic](https://opengameart.org/content/cure-magic) | Someoneman | arcano-3a, arcano-3b |
| [Fire Staff Sound Effects](https://opengameart.org/content/fire-staff-sound-effects) | LEGIT Audio | basico-1a, basico-1b, basico-1c, basico-1d, fogo-1a, fogo-1b, meteoro-1a |
| [Fireball](https://opengameart.org/content/fireball-1) | diligentcircle | meteoro-2a |
| [Freeze Spell](https://opengameart.org/content/freeze-spell-0) | artisticdude | gelo-3a |
| [Ice breaking/shattering](https://opengameart.org/content/ice-breakingshattering) | IgnasD | gelo-3b |
| [Ice spells](https://opengameart.org/content/ice-spells) | bart | gelo-2a, gelo-2b |
| [Magic Spell SFX](https://opengameart.org/content/magic-spell-sfx) | JaggedStone | arcano-1a, arcano-1b, arcano-2a, arcano-2b, basico-2b |
| [Misc SFX Pack](https://opengameart.org/content/misc-sfx-pack) | Timopy | raio-2a, raio-2b, sombra-2a, sombra-2b |
| [RPG Sound Pack](https://opengameart.org/content/rpg-sound-pack) | artisticdude | basico-3b |
| [Sand spell](https://opengameart.org/content/sand-spell) | qubodup | sombra-3a |
| [Sound Effects from Monster RPG 2](https://opengameart.org/content/sound-effects-from-monster-rpg-2) | troutsneeze | basico-3a, fogo-4a, fogo-4b, sombra-3b |
| [Spell sounds](https://opengameart.org/content/spell-sounds) | HaelDB | raio-3a, raio-3b |
| [Synthesized Fire Sound Effect](https://opengameart.org/content/synthesized-fire-sound-effect) | Spring Spring | fogo-2a |
| [Wind, hit, time morph](https://opengameart.org/content/wind-hit-time-morph) | qubodup | vento-1a, vento-1b |

## Música

Três faixas: ambiente, combate e chefe. As regras estão em `src/game/effects/musicMix.ts`.

- Inimigos comuns não mudam a música: com vários grupos no mapa, ela trocaria o tempo todo. Só o ambiente e os sons dos golpes.
- Mini bosses (categoria elite, os que têm nome próprio) chamam a de combate; chefes, a de chefe. Vale enquanto perseguem o jogador a menos de 950 px.
- A luta entra em 0,6 s. Vencido o inimigo, espera 1,2 s, a música some em 2,8 s e o ambiente volta em 3,5 s, de onde tinha parado.
- Despistar o inimigo ou morrer também encerra a música da luta.
- Volume próprio em Configurações; pausado, cai para 40%.

As faixas foram geradas no Suno e preparadas por `tools/audio/musica.py`, que corta, emenda no compasso e acerta o volume em -20 LUFS.

| Faixa | Código no Suno | Situação | Comando |
|---|---|---|---|
| ambiente | 61b9f70b-a3ab-462a-b0b6-7d867ce62bbc | no jogo | `musica.py arquivo.wav ambiente 1.63 129.45` |
| combate | be731374-dc3a-4c09-a476-e93451263e61 | no jogo | `musica.py arquivo.wav combate 10.5 83.75` |
| chefe | e0568114-c50a-47fc-b953-02ef6c981a5c | falta baixar | |

Enquanto falta a faixa do chefe, a de combate toca no lugar. Basta preparar o arquivo com o nome `chefe` para ela entrar.

Endereço de cada uma: `https://suno.com/song/<código>`. **Feitas no plano gratuito do Suno: sem uso comercial, mesmo que a conta passe a ser paga depois.** Para vender o jogo, é preciso gerar de novo em um plano pago.
