# Fundação e protótipo: plano de execução

**Objetivo:** entregar os critérios do §9 do [plano técnico](../../01-plano-tecnico.md) em um aplicativo jogável offline.

**Contratos:** `src/shared/types.ts` (mapa, animação) e `src/ui/store.ts` (jogo ↔ interface). Só o integrador os altera.

| # | Tarefa | Dono | Pastas | Pronto quando |
|---|---|---|---|---|
| 1 | Base, contratos, lint de fronteiras | Integrador | raiz, `src/shared` | build, lint e testes rodam |
| 2 | Simulação: estados, golpes, esquiva, bloqueio, projéteis, IA, spawns | Integrador | `src/sim`, `src/data` | testes sem tela passam |
| 3 | Herói M/F, goblin e espada | Agente de arte | `tools/art`, `public/assets/characters` | atlas seguem `CharacterManifest` |
| 4 | Greenfall: arte, mapa Tiled, leitor e desenho | Agente de mundo | `tools/world`, `public/assets/world`, `src/game/world` | mapa carrega e colisões batem com a imagem |
| 5 | Telas e HUD | Agente de interface | `src/ui`, `public/assets/ui` | fluxo completo com dados de exemplo |
| 6 | Integração, efeitos, som, painel de ajuste | Integrador | `src/game` | jogo de ponta a ponta |
| 7 | Aplicativo Windows | Integrador | `electron` | pacote gerado |
| 8 | Revisão independente e testes no navegador | Revisor | `tests/e2e` | critérios do §9 conferidos |

## Decisões
- TypeScript 6.0, não 7.1: o typescript-eslint ainda exige `<6.1`.
- Tiles de 32 px exibidos em 2× (64 unidades). Personagem ~128 px, em quadro de 256 px.
- Arma em **camada pré-recortada** pela oclusão do corpo, em vez de ponto de encaixe: mesma independência do corpo, sem erro de profundidade.
- Golpes e olhar seguem o alvo marcado, mesmo recuando ou andando de lado (pedido do usuário após testar a 0.1.1); sem inimigo por perto, os golpes vão para o cursor e o corpo olha para o movimento.
- Contra-ataque: bloqueio nos primeiros 150 ms atordoa o inimigo e fortalece o próximo golpe.

## Casos que o PRD não cita e serão testados
1. Janela perde o foco com tecla pressionada: o personagem não pode continuar andando.
2. Aba em segundo plano: ao voltar, a simulação não pode dar um salto.
3. Esquiva contra parede: não atravessa.
4. Ataque segurado, esquiva e bloqueio no mesmo instante: sempre um único estado.
5. Morrer com projéteis ativos e renascer: sem dano fantasma.
