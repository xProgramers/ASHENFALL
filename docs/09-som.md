# Som e música

## Golpes

`public/assets/audio/golpes.ogg` guarda todas as variações em fila; `golpes.json` diz onde cada uma começa. Os dois saem de `python tools/audio/golpes.py`.

- Cada arma tem balanço e acerto próprios. Arco e besta dividem o mesmo acerto; cajado e livro também.
- Armadura e osso entram como camada por cima do golpe. A lista está em `src/game/effects/hitSounds.ts`.
- Para não cansar: a mesma variação nunca toca duas vezes seguidas, o tom varia 5%, golpes seguidos baixam até 35%, no máximo 3 acertos tocam juntos e o agudo é cortado.
- As fontes de `tools/audio/fontes` foram geradas no ElevenLabs (elevenlabs.io), em conta gratuita. **Antes de vender o jogo, conferir a licença ou gerar de novo em um plano pago.**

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
