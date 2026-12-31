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

**Faltam os arquivos.** As faixas foram geradas no Suno, mas a conta gratuita não tem downloads. Enquanto `musicas.json` estiver vazio, o jogo segue sem música.

| Faixa | Escolhida | Reserva | Trecho sugerido |
|---|---|---|---|
| ambiente | 61b9f70b-a3ab-462a-b0b6-7d867ce62bbc | bc32c94d-6350-402d-919c-7e563bed164e | 6,5 a 133,5 s |
| combate | be731374-dc3a-4c09-a476-e93451263e61 | 0030c255-0725-4281-9d38-bcd4da655d74 | 0 a 99,8 s |
| chefe | e0568114-c50a-47fc-b953-02ef6c981a5c | d9bbec93-af3d-488d-adb0-17599c96efd1 | 0 a 119,9 s |

Endereço de cada uma: `https://suno.com/song/<código>`. Com o arquivo em mãos: `python tools/audio/musica.py arquivo.mp3 ambiente 6.5 133.5`.

Faixas feitas no plano gratuito do Suno não têm uso comercial, mesmo que a conta passe a ser paga depois.
