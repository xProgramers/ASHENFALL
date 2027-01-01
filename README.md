# Ashenfall

RPG de ação medieval, 2D top-down, offline, para rodar no computador do jogador.

**Estado:** jogável (Etapas 1 a 6 do plano e a primeira parte da 7): duas regiões completas, do nível 1 ao 40, com oito mapas, missões, lojas e dois chefes; oito armas com dez habilidades cada, ascensão, atributos, equipamento e personagens salvos no computador.

## Jogar

Baixe e abra `Ashenfall-Portatil-<versão>.exe` (Windows, 64 bits). Não precisa de internet. O Windows pode avisar que o aplicativo não é reconhecido, porque ele ainda não tem assinatura digital: clique em **Mais informações** e **Executar assim mesmo**.

| Tecla | Ação |
|---|---|
| WASD | Andar |
| Botão esquerdo | Atacar o alvo marcado ou, sem alvo, a direção do mouse |
| Botão direito ou Espaço | Bloquear; no momento exato do golpe, contra-atacar |
| Shift | Esquivar (parado, recua do alvo). Segurar a tecla emenda a esquiva na corrida |
| X | Correr: liga e desliga |
| Tab | Trocar de alvo; atacar com o cursor sobre um inimigo também o escolhe |
| 1 / 2 / 3 | As três armas escolhidas na mochila |
| Q / E / R / F | As quatro habilidades equipadas da arma |
| 4 / 5 | Beber poção de vida / de mana |
| I | Mochila e equipamento |
| C | Atributos e ascensão |
| K | Escolher as habilidades |
| G | Falar com moradores, ler papéis |
| J | Missões e papéis lidos |
| M | Mapa |
| Esc | Pausa |
| F1 | Painel de ajuste do combate, com botões que liberam todas as habilidades e trazem 20 goblins para medir o FPS |
| F3 | Contador de FPS |
| F11 | Tela cheia (no aplicativo) |

O jogo para enquanto qualquer uma dessas telas está aberta.

## Personagens salvos

O jogo salva sozinho a cada poucos segundos de mudança, ao abrir a pausa, ao voltar ao título e ao fechar. No Windows, os arquivos ficam em `%APPDATA%\Ashenfall\personagens`, com as quatro versões anteriores de cada personagem; se a última estiver danificada, a lista oferece a anterior. **Personagens → Exportar** cria um arquivo para levar a outro computador.

Apertar Shift cinco vezes seguidas abre no Windows o aviso das Teclas de Aderência. Para desligar: **Configurações → Acessibilidade → Teclado → Teclas de Aderência** e desative o atalho de teclado.

## Desenvolver

Requer Node 22 ou mais novo. `npm install` e depois:

| Comando | Para quê |
|---|---|
| `npm run dev` | Abre no navegador, com recarga automática |
| `npm run app` | Abre como aplicativo |
| `npm run check` | Lint, tipos, build e testes de regras |
| `npm run test:e2e` | Joga de verdade em um navegador automático (rode `npm run build` antes) |
| `npm run balance` | Simulador de lutas e de dano das armas; reescreve `docs/balanceamento.md`, `docs/progressao.md` e as lutas de cada região |
| `npm run dist:win` | Gera instalador e versão portátil em `release/` (no Windows; no Linux o instalador exige Wine) |

## Onde fica cada coisa

- `src/sim`: regras do jogo, sem gráficos. `src/data`: números de armas, inimigos e jogador.
- `src/game`: desenho, efeitos, som e controles. `src/ui`: telas e HUD.
- `tools/art` e `tools/world`: geram personagens, efeitos e cenário.
- `docs`: [requisitos](docs/00-prd.md), [plano técnico](docs/01-plano-tecnico.md), [armas](docs/02-armas.md), [dano medido](docs/balanceamento.md), [itens, atributos e salvamento](docs/03-rpg-e-salvamento.md), [progressão medida](docs/progressao.md), [Greenfall](docs/04-greenfall.md) e suas [lutas](docs/lutas-greenfall.md), [ascensão](docs/05-ascensao.md), [Mourning](docs/06-mourning.md) e suas [lutas](docs/lutas-mourning.md), [afazeres](docs/afazeres.md) e [execução do protótipo](docs/superpowers/plans/2026-12-30-fundacao-e-prototipo.md).
