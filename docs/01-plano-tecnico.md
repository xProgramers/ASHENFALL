# Plano técnico e arquitetura

Status: **aguardando validação do autor**. Nenhum código de jogo foi escrito.
Base: [PRD](00-prd.md). Data: 2026-12-30.

## 1. Resumo

O jogo é dividido em três partes que não se misturam:

1. **Simulação**: TypeScript puro. Decide movimento, combate, IA e dano. Não conhece Phaser, React nem rede.
2. **Apresentação**: Phaser desenha o que a simulação decidiu; React cuida de HUD e menus.
3. **Servidor**: Supabase guarda o progresso e é o único que concede XP, moedas e itens.

O mesmo código que roda o combate no navegador roda, sem tela, nos simuladores de balanceamento. Assim, os números do simulador valem para o jogo real, e a simulação poderá ir para um servidor se houver multiplayer.

```text
 teclado/mouse ─► comandos ─► SIMULAÇÃO (60 passos/s) ─► eventos ─┬─► Phaser (sprites, efeitos, som)
                                   ▲                              ├─► React (HUD, menus)
                          dados validados (src/data)              └─► fila de recompensas ─► Supabase
                                   ▲
                          simuladores de balanceamento (sem tela)
```

## 2. Problemas encontrados no PRD

| # | Problema | Solução proposta |
|---|---|---|
| 1 | **Backend na etapa 6, inventário e loot na 4.** Construir loot no cliente e depois mover para o servidor é refazer o sistema, o que a diretriz 20.2 proíbe. | Contas, banco e salvamento vão para antes do loot. A publicação automática entra já na fundação. |
| 2 | **Combate no navegador não é confiável** (§16). O servidor não viu a luta, então não consegue provar que um monstro morreu. | O servidor sorteia as recompensas e limita o ritmo ao que é possível no jogo (§6). Isso impede inventar itens ou XP, mas um bot ainda pode farmar dentro do limite. Eliminar isso exigiria combate rodando em servidor. |
| 3 | **Volume de animação.** 2 gêneros × 8 armas × ~8 animações × 5 direções × ~10 quadros ≈ 6.400 quadros. A 192×192 px, são cerca de 940 MB de memória de vídeo sem compactação. | Pré-renderização a partir de modelo próprio e carregamento só da arma equipada (~59 MB antes de recortar as bordas). Ver §5. |
| 4 | **Oito armas de uma vez** (etapa 3) contradiz a §19.1. | Espada, arco e cajado primeiro. As outras cinco só depois de validadas. |
| 5 | **Shift como bloqueio.** No Windows, apertar Shift cinco vezes seguidas abre o aviso das Teclas de Aderência e tira o foco do jogo. | Shift continua, com o **botão direito do mouse** como alternativa padrão. O remapeamento é previsto desde o início. |
| 6 | **Salvar ao encerrar a sessão** não é garantido: o navegador pode fechar sem avisar. | Tudo que tem valor é gravado quando acontece. Fechar a aba perde, no máximo, a posição recente e recompensas ainda não confirmadas. |
| 7 | **Fallback sem WebGL.** No Phaser 4 o Canvas está obsoleto e não tem os recursos visuais novos. | Canvas roda sem iluminação e filtros, com aviso de qualidade reduzida. Não é alvo de 60 FPS. |
| 8 | **Personagem HD + cenário em pixel** podem parecer jogos diferentes. | Regras de harmonização (§5) e um teste visual **antes** de produzir arte em volume. |

## 3. Tecnologias

Versões conferidas no npm em 2026-12-30. Serão fixadas no projeto.

| Uso | Escolha | Observação |
|---|---|---|
| Motor | Phaser 4.3.0 | ~411 KB compactado. Permite filtro de pixel art por textura, o que viabiliza misturar cenário em pixel e personagem HD. |
| Linguagem | TypeScript 7.1 (`strict`) | Se alguma ferramenta de lint não acompanhar a 7, volta-se à última 6.x. |
| Interface | React 19.3 | HUD e menus em DOM, por cima do canvas. |
| Build | Vite 8 | |
| Estado da interface | Zustand 5 | Leve; evita redesenhar o React a cada quadro. |
| Validação de dados | Zod 4 | Um monstro ou item mal configurado quebra o build, não o jogo. |
| Testes | Vitest 5 e Playwright | Fórmulas e simulação; jogo real no navegador. |
| Conta e banco | Supabase | Região São Paulo. |
| Hospedagem | **Cloudflare Workers com arquivos estáticos** | Substitui o Pages. O Pages segue funcionando, mas a Cloudflare vem direcionando projetos novos para Workers. Mesma integração com GitHub. |

**Física própria em vez do Arcade Physics:** o Arcade depende do Phaser, e isso impediria rodar o combate sem tela. O jogo só precisa de círculos contra paredes e áreas de golpe, com grade espacial. É pouco código e totalmente testável.

### Dependências externas

- **Supabase:** a conta tem um projeto ativo e um pausado. O plano gratuito permite por padrão 2 projetos ativos por pessoa; se for o seu caso, cabe **mais um**. Nada nos projetos existentes será tocado. Projetos gratuitos são pausados após cerca de 7 dias de pouca atividade, e os backups não podem ser baixados: serve para desenvolver, mas recomendo plano pago ao abrir para jogadores.
- **Cloudflare:** precisa ser conectada por você ao repositório.
- **E-mail de cadastro:** o envio embutido do Supabase é limitado. Será preciso um serviço SMTP antes do lançamento.

## 4. Organização do código

Adaptação da estrutura da §17. A diferença principal é `sim/` separado de `game/`.

```text
src/
├── sim/            regras puras: combat/ weapons/ skills/ ai/ progression/ items/ world/
├── game/           Phaser: scenes/ views/ effects/ camera/ input/ assets/
├── ui/             React: hud/ inventory/ character/ skills/ map/ menus/
├── data/           weapons/ skills/ enemies/ items/ loot-tables/ maps/ balance/
├── services/       auth/ rewards/ cloud-save/
└── shared/         types/ constants/ utils/
tools/
├── balance/        simuladores e relatórios
└── art/            geração dos atlas de sprites
supabase/migrations/
tests/
```

Regras verificadas automaticamente:

- `sim/` não importa `phaser`, `react` nem `services/`.
- `ui/` não altera a simulação: envia comandos.
- `Math.random` e relógio do sistema são proibidos em `sim/`. O sorteio usa semente, para que toda luta possa ser reproduzida.

### 4.1 Combate

- **Passo fixo de 60/s**, com interpolação no desenho. Um monitor de 144 Hz não muda a dificuldade.
- **Máquina de estados**: Idle, Moving, Attacking, Casting, Dodging, Blocking, Hit, Dead. As transições ficam em uma tabela, não espalhadas em condicionais.
- **Ataques por fases**: antecipação → ativo → recuperação. As durações vêm dos dados, e a animação se ajusta a elas.
- **Memória de comandos** de ~120 ms: apertar um pouco antes do fim da ação não perde o comando.
- **Janelas de cancelamento** por ação: a esquiva cancela a recuperação e, em golpes leves, a antecipação; nunca a fase ativa de golpes pesados.
- **Impacto**: pausa curta nos envolvidos, empurrão, tremor leve de câmera, clarão e partículas. São reações a eventos e podem ser ajustadas sem tocar nas regras.
- **Projéteis** são entidades da simulação, com posição, velocidade, raio, perfuração e alcance. A colisão é calculada pelo trajeto, para que tiros rápidos não atravessem alvos.

Valores iniciais para o protótipo, a ajustar no teste:

| Ação | Valor de partida | Motivo |
|---|---|---|
| Corte básico (antecipação / ativo / recuperação) | 100 / 80 / 180 ms | Resposta rápida, ainda com leitura do golpe |
| Esquiva | 320 ms, invulnerável de 40 a 240 ms | Exige escolher o momento |
| Bloqueio | −70% de dano frontal; janela de contra-ataque de 150 ms | Útil sem substituir a esquiva |
| Golpe do inimigo comum | ≥ 450 ms de aviso | Acima do tempo típico de reação |

### 4.2 Conteúdo como dados

Armas, habilidades, monstros, itens, drops e mapas têm identificador único e formato validado. Uma habilidade combina **efeitos reutilizáveis** (golpe em arco, avanço, projétil, área, atordoamento). Mecânicas inéditas ganham um efeito novo em código. Um teste recusa habilidades com composição idêntica, atendendo à diretriz 20.4.

Mapas serão feitos no editor Tiled, com camadas de chão, colisão, objetos, spawns e transições. Cada área de spawn tem população máxima, tempo de respawn e distância mínima do jogador.

## 5. Arte: a decisão de maior risco

| Caminho | A favor | Contra |
|---|---|---|
| **A. Modelo 3D próprio pré-renderizado em sprites 2D** (recomendado) | Consistência nas 8 direções; arma nova reaproveita o corpo; o jogo continua 2D | Exige boa estilização para não parecer "3D genérico", que o PRD proíbe |
| B. Recortes 2D com ossos | Arquivos leves, movimento suave | Um conjunto por direção; giros e golpes ficam com aparência de boneco de papel |
| C. Quadros desenhados ou gerados por IA um a um | Melhor resultado artístico possível se feito por artista | Milhares de quadros; com IA, rosto e roupa variam entre quadros |

**Como o caminho A atende ao PRD:** modelo exclusivo, luz pintada, contorno e retoque nas poses principais. O jogador vê sprites 2D.

- 8 direções na tela a partir de 5 renderizadas; 3 são espelhadas. O espelho troca a mão da arma, concessão comum no gênero.
- **Arma em camada separada**, com ponto de encaixe na mão por quadro. Novas armas da mesma família não exigem refazer o corpo.
- A pré-renderização acontece fora do jogo e gera atlas prontos.

**Harmonização:** paleta-mestre única; luz sempre do alto à esquerda; contorno escuro colorido, nunca preto puro; sombra de contato em tudo; mesma luz ambiente sobre personagem e cenário. Tiles de 32 px exibidos em 2×; personagem com ~128 px de altura na tela.

**No protótipo**, o personagem será provisório, porém próprio e feito nesse mesmo processo. Serve para testar o caminho antes de investir na arte final. Se a qualidade não convencer, trocamos de caminho sem mexer no combate, porque o contrato é apenas "atlas + pontos de encaixe".

## 6. Contas, salvamento e segurança

O cliente **nunca** envia "tenho 5.000 moedas". Ele envia "derrotei o monstro X deste spawn", e o servidor decide o que isso vale.

1. Ao entrar no mapa, o servidor abre uma sessão de farm.
2. O cliente envia abates em pequenos lotes, cada um com identificador único.
3. Uma função no banco confere sessão, população, respawn e ritmo máximo de abates; sorteia o loot; grava XP, itens e moedas **na mesma transação**.
4. Repetir o mesmo identificador devolve o mesmo resultado, sem duplicar.
5. O loot aparece ao chegar a resposta; a animação de queda cobre a espera.

**Alternativas descartadas:** salvar o estado vindo do cliente com checagens é mais simples, mas um jogador editaria seu inventário. Simular todo o combate no servidor é o mais seguro, mas adiciona custo e latência a um jogo single-player.

- Tabelas principais: `characters`, `weapon_proficiency`, `skill_loadouts`, `item_instances`, `currency_ledger`, `quest_progress`, `farm_sessions`, `reward_claims`, além das tabelas de balanceamento.
- **Leitura** limitada ao dono por RLS. **Escrita** em progresso somente por funções; o cliente não tem permissão direta.
- As tabelas de balanceamento no banco são geradas de `src/data`, com teste de paridade. É também a base do futuro painel administrativo.
- **Queda de conexão:** o jogador continua por um curto período com recompensas "pendentes"; a fila é reenviada. Se demorar, o jogo pausa.
- **Duas máquinas ao mesmo tempo:** a sessão mais nova assume; a antiga é encerrada com aviso.
- `localStorage` guarda só configurações e a fila pendente.

## 7. Balanceamento: hipóteses iniciais

São pontos de partida documentados, não valores finais.

**Tempo por nível:** `minutos(L) = 2 + 0,0557 × L^1,5`. O XP necessário é derivado disso: tempo desejado × XP por minuto medido no simulador.

| Faixa | 1–20 | 21–40 | 41–60 | 61–80 | 81–99 | Total |
|---|---|---|---|---|---|---|
| Horas | 1,4 | 3,8 | 7,4 | 11,7 | 15,7 | **~40 h** |

**Ascensão:** +10% de XP por ascensão e pequeno bônus fixo de atributos iniciais, sem multiplicar dano. As seis jornadas até o 100 somariam ~196 h. Para variar os ciclos, cada ascensão também libera algo novo, a definir na etapa 7.

**Dano:** `poder da arma × multiplicador da habilidade × K/(K + defesa)`, com K crescendo com o nível do atacante. A defesa nunca chega a 100%.

**Atributos:** ganho cheio até um limite por nível, reduzido depois. Tetos: crítico 50%, velocidade de movimento +25%.

**Itens:** cada item tem um orçamento de poder que cresce 2,5% por nível.

| Comum | Incomum | Raro | Épico | Lendário |
|---|---|---|---|---|
| 1,00 | 1,08 | 1,16 | 1,24 | 1,30 |

Com variação de ±5%, um lendário equivale a um comum cerca de 11 níveis acima, e no caso extremo cerca de 15. Isso garante por construção a regra da §11.2, e um teste verificará.

**Metas de duração de luta** (mesmo nível, equipamento incomum): comum 3–5 s; elite 15–25 s; chefe 2–4 min.

**Armas:** com habilidade perfeita, DPS em alvo único dentro de ±15% entre si. Alcance, área e controle descontam desse orçamento. O simulador publica um relatório e o build falha quando uma arma sai da faixa.

## 8. Etapas

Cada etapa termina com versão publicada, testes passando, decisões registradas em `docs/` e **sua validação**.

| Etapa | Conteúdo | Diferença em relação ao PRD |
|---|---|---|
| 1. Fundação | Projeto, testes automáticos, publicação, mapa de teste, movimento, câmera, colisão | Publicação antecipada |
| 2. Protótipo da §21 | Ver §9 | |
| 3. Três armas | Espada, arco e cajado, 10 habilidades cada, proficiência, simulador de DPS | Escopo da §19.1 |
| 4. Contas e nuvem | Login, personagem salvo, funções de recompensa | Antecipada da etapa 6 |
| 5. RPG | Atributos, níveis, itens, inventário, drops | |
| 6. Greenfall completo | Mapas, monstros, chefe, NPCs, missões | |
| 7. Expansão | Outras cinco armas, ascensão, balanceamento | |
| 8. Regiões 2 a 5 e lançamento | Uma região por vez; SMTP, painel administrativo | |

## 9. Protótipo: critérios de aceite

- [ ] Tela inicial → gênero → classe → mapa, sem erro no console.
- [ ] As quatro classes podem ser escolhidas. Como só existem espada e um projétil de demonstração, todas usam esse kit no protótipo; a tela informa isso.
- [ ] Movimento em 8 direções sem deslizar, câmera suave, colisões e profundidade corretas.
- [ ] Ataque, esquiva, bloqueio, contra-ataque e a habilidade Estocada funcionando.
- [ ] Um inimigo que patrulha, detecta, persegue, avisa antes de atacar, reage, morre e reaparece.
- [ ] Projétil com preparação, trajeto, colisão, impacto e reação.
- [ ] Vida, dano, crítico e morte com retorno.
- [ ] Comando aparece na tela em até 2 quadros após ser aceito.
- [ ] 60 FPS em computador comum com 20 inimigos. O ambiente de nuvem não tem placa de vídeo representativa, então **essa medida depende do seu computador**.
- [ ] Sem crescimento contínuo de memória em 10 minutos de teste automático.

O protótipo ainda não salva progresso, e isso será informado na tela.

## 10. Divisão entre os quatro agentes

Primeiro eu escrevo sozinho os contratos (tipos, eventos, formato dos dados e dos atlas) e a fundação. Só depois o trabalho é paralelo, com pastas exclusivas para evitar conflitos.

| Agente | Responsabilidade | Pastas |
|---|---|---|
| 1. Combate | Simulação, estados, IA, projéteis, testes | `src/sim`, `src/data` |
| 2. Arte e animação | Personagem, inimigo, atlas, encaixe da arma | `tools/art`, `public/assets/characters` |
| 3. Mundo e efeitos | Greenfall, câmera, profundidade, luz, partículas | `src/game`, `public/assets/world` |
| 4. Interface e qualidade | Telas, HUD, testes no navegador | `src/ui`, `tests` |

Eu integro, reviso e ajusto a sensação do combate, que não deve ser dividida entre várias mãos.

## 11. Riscos

| Risco | Prevenção |
|---|---|
| Arte não atinge a qualidade desejada | Teste visual com um personagem e um trecho de mapa antes de produzir em volume |
| Combate correto, mas sem graça | Painel de ajuste ao vivo no protótipo; sua validação antes de criar conteúdo |
| Escopo de cinco regiões e 80 habilidades | Conteúdo em dados e uma região por vez |
| Phaser 4 é recente | Versão fixada; regras do jogo não dependem dele |
| Regras divergirem entre jogo e banco | Banco só consulta tabelas geradas; teste de paridade |

## 12. Decisões para você confirmar

1. **Arte:** caminho A, 3D próprio pré-renderizado em 2D.
2. **Ritmo:** ~40 h para o primeiro nível 100.
3. **Segurança:** servidor concede recompensas; combate roda no navegador.
4. **Ordem:** contas e nuvem antes de loot e inventário.
5. **Hospedagem:** Cloudflare Workers em vez de Pages.
6. **Nome:** o PRD diz *Ashen Realms* e o repositório *ASHENFALL*. Sugiro **Ashenfall** como título e "Reinos das Cinzas" como nome do mundo.

## Fontes

- [Phaser 4.3.0](https://phaser.io/download/phaser4) e a documentação incluída no pacote npm
- [Cloudflare: migração de Pages para Workers](https://developers.cloudflare.com/workers/static-assets/migrate-from-pages/) e [comparação de recursos](https://developers.cloudflare.com/workers/static-assets/compatibility-matrix); a preferência por Workers em projetos novos vem de [análise de terceiros](https://flaviocopes.com/cloudflare-pages-vs-workers/)
- [Supabase: pausa de projetos](https://supabase.com/docs/guides/platform/free-project-pausing), [limite de projetos gratuitos](https://supabase.com/docs/guides/platform/project-transfer/requirements), [lista de produção](https://supabase.com/docs/guides/deployment/going-into-prod), [RLS](https://supabase.com/docs/guides/database/postgres/row-level-security)
