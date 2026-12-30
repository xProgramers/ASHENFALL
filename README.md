# Ashenfall

RPG de ação medieval, 2D top-down, offline, para rodar no computador do jogador.

**Estado:** protótipo jogável (Etapas 1 e 2 do plano). Ainda não salva progresso.

## Jogar

Baixe e abra `Ashenfall-Portatil-<versão>.exe` (Windows, 64 bits). Não precisa de internet. O Windows pode avisar que o aplicativo não é reconhecido, porque ele ainda não tem assinatura digital: clique em **Mais informações** e **Executar assim mesmo**.

| Tecla | Ação |
|---|---|
| WASD | Andar |
| Botão esquerdo | Atacar na direção do mouse |
| Botão direito ou Espaço | Bloquear; no momento exato do golpe, contra-atacar |
| Shift | Esquivar (parado, recua do alvo) |
| Tab | Trocar de alvo; atacar com o cursor sobre um inimigo também o escolhe |
| Q / E | Estocada / Dardo de Brasa (projétil de demonstração) |
| Esc | Pausa |
| F1 | Painel de ajuste do combate, com um botão que traz 20 goblins para medir o FPS |
| F3 | Contador de FPS |
| F11 | Tela cheia (no aplicativo) |

Apertar Shift cinco vezes seguidas abre no Windows o aviso das Teclas de Aderência. Para desligar: **Configurações → Acessibilidade → Teclado → Teclas de Aderência** e desative o atalho de teclado.

## Desenvolver

Requer Node 22 ou mais novo. `npm install` e depois:

| Comando | Para quê |
|---|---|
| `npm run dev` | Abre no navegador, com recarga automática |
| `npm run app` | Abre como aplicativo |
| `npm run check` | Lint, tipos, build e testes de regras |
| `npm run test:e2e` | Joga de verdade em um navegador automático (rode `npm run build` antes) |
| `npm run balance` | Simulador de lutas |
| `npm run dist:win` | Gera instalador e versão portátil em `release/` (no Windows; no Linux o instalador exige Wine) |

## Onde fica cada coisa

- `src/sim`: regras do jogo, sem gráficos. `src/data`: números de armas, inimigos e jogador.
- `src/game`: desenho, efeitos, som e controles. `src/ui`: telas e HUD.
- `tools/art` e `tools/world`: geram personagens e cenário.
- `docs`: [requisitos](docs/00-prd.md), [plano técnico](docs/01-plano-tecnico.md) e [execução do protótipo](docs/superpowers/plans/2026-12-30-fundacao-e-prototipo.md).
