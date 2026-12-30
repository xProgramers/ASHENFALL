> Documento original do autor do projeto. Só foram retiradas as imagens de referência (links externos temporários).
>
> **Alterado depois pelo autor:** o jogo será offline e local, sem Supabase, Cloudflare ou contas. Ver o [plano técnico](01-plano-tecnico.md).

# **Projeto RPG — Documento de visão e requisitos (PRD)**

Documento inicial

Single-player / Web

# **Medieval Fantasy Action RPG**

Nome provisório: ASHEN REALMS

[steamapp.net](https://steamapp.net/app/625960)

**Direção do projeto**

- RPG medieval de fantasia, 2D top-down.
- Personagens em HD, com animações detalhadas.
- Cenários em soft pixel art.
- Combate em tempo real, responsivo e baseado em armas.
- Progressão de longo prazo inspirada em Ragnarok Online.
- Farm de monstros, equipamentos, experiência e ascensão.
- Jogo acessível pelo navegador, com dados salvos na nuvem.

## **1. Visão geral do jogo**

O projeto consiste em desenvolver um RPG medieval de fantasia em visão superior (top-down), com foco principal em exploração, combate em tempo real, farm de monstros, obtenção de equipamentos e evolução contínua do personagem.

A experiência deve combinar:

- A satisfação de progressão e farm de MMORPGs clássicos, especialmente Ragnarok Online.
- A fluidez de combate de um action RPG moderno.
- A liberdade de montar builds sem restrições rígidas de classe.
- Um mundo medieval de fantasia com regiões, cidades, masmorras, criaturas e chefes próprios.

O jogo deve ser desenvolvido inicialmente como uma experiência single-player. Não implementar multiplayer, PvP ou economia entre jogadores nesta primeira versão. Entretanto, a arquitetura deve evitar decisões que dificultem uma futura expansão multiplayer.

**Princípio fundamental:** o jogador deve sentir que sempre existe algo a conquistar. Uma nova arma, uma habilidade, um equipamento, um nível ou uma região mais perigosa deve representar um objetivo de progressão.

## **2. Plataforma e arquitetura técnica**

O jogo será executado no navegador, sem exigir instalação convencional.

O desenvolvimento também deverá ocorrer em ambiente de nuvem, permitindo acessar o código, trabalhar com Claude Code, modificar arquivos e testar o projeto de diferentes computadores.

### **Stack tecnológica recomendada**

**Phaser 4**

Motor principal do jogo, renderização 2D, animações, câmera, input e física.

[Documentação e versões](https://phaser.io/download/phaser4)

**TypeScript**

Linguagem principal, com tipagem e organização de sistemas complexos.

**React**

Interfaces externas ao jogo: inventário, menus, login, configurações e HUD quando apropriado.

**Supabase**

Autenticação, banco PostgreSQL e armazenamento de progresso.

[Documentação de autenticação](https://supabase.com/docs/guides/auth)

**Cloudflare Pages**

Hospedagem e publicação automática do jogo através do GitHub.

[Integração com GitHub](https://developers.cloudflare.com/pages/get-started/git-integration/)

**GitHub**

Repositório central do projeto, versionamento e sincronização entre ambientes.

### **Como funcionará o ambiente de desenvolvimento**

1. O código ficará em um repositório GitHub.
2. Claude Code será utilizado para desenvolver e modificar o projeto.
3. O ambiente de desenvolvimento deverá ser acessível pela nuvem, preferencialmente por GitHub Codespaces ou ambiente equivalente.
4. O jogo será publicado automaticamente após alterações aprovadas na branch principal.
5. Branches de desenvolvimento deverão permitir testar alterações sem afetar a versão publicada.

A hospedagem do jogo e o armazenamento dos dados dos jogadores serão serviços separados.

**Importante:** o jogo não deve depender de uma máquina local para funcionar ou guardar progresso. A conta do jogador deverá recuperar seus dados de qualquer computador.

## **3. História e universo do jogo**

Antes de criar os mapas, precisamos estabelecer um universo que justifique a existência das regiões, dos monstros, das cidades e da progressão.

Minha proposta é construir uma fantasia medieval com atmosfera de mistério, ruínas antigas, civilizações desaparecidas e criaturas corrompidas.

### **Nome provisório: Ashen Realms — Os Reinos das Cinzas**

14

### **Premissa narrativa**

Há séculos, o continente de Eldoria prosperava sob a proteção de cinco antigos Santuários, fontes de energia que mantinham o equilíbrio entre a natureza, a magia e o mundo dos vivos.

Uma antiga ordem de magos tentou reunir o poder dos cinco Santuários para alcançar a imortalidade. O ritual fracassou e provocou um fenômeno conhecido como A Ruptura.

A energia liberada corrompeu criaturas, transformou florestas, despertou mortos e abriu passagens para regiões que não deveriam existir.

Os reinos entraram em colapso.

Séculos depois, pequenos assentamentos humanos sobrevivem entre ruínas, enquanto monstros dominam grande parte do continente.

O personagem começa como um aventureiro desconhecido, chegando a uma região relativamente segura. Ao longo de sua jornada, descobrirá a origem da Ruptura e encontrará vestígios dos cinco Santuários.

A história deve funcionar como pano de fundo para o farm. Não quero que o jogador seja constantemente interrompido por diálogos e cenas cinematográficas. A narrativa deve ser descoberta através de NPCs, documentos, missões, exploração e chefes.

### **3.1 Estrutura inicial dos mapas**

Proponho cinco grandes regiões, cada uma com identidade visual, fauna, inimigos e equipamentos próprios.

**Região 1 — Vale de Greenfall**

Níveis 1–20

- Vila inicial e primeiro centro comercial.
- Florestas, campos, cavernas e ruínas.
- Slimes, lobos, javalis, goblins e bandidos.
- Primeiro chefe regional.

**Região 2 — Pântanos de Mourning**

Níveis 21–40

- Pântanos, árvores mortas e vilarejos abandonados.
- Aranhas, mortos-vivos, criaturas venenosas e bruxas.
- Primeiras masmorras de maior dificuldade.
- Equipamentos com efeitos elementais.

**Região 3 — Terras de Ashkar**

Níveis 41–60

- Desertos, cânions e templos soterrados.
- Escorpiões, guerreiros antigos, elementais e golems.
- Masmorras com mecanismos e salas secretas.
- Equipamentos raros de antigas civilizações.

**Região 4 — Montanhas de Vhaldor**

Níveis 61–80

- Montanhas congeladas e fortalezas destruídas.
- Gigantes, cavaleiros corrompidos, dragões jovens e espectros.
- Masmorras de elite.
- Equipamentos de alta raridade.

**Região 5 — Abismo de Nox**

Níveis 81–100

- Terras corrompidas, fortalezas demoníacas e regiões vulcânicas.
- Demônios, criaturas ancestrais e guardiões.
- Chefes lendários.
- Equipamentos de final de jogo.

Cada região deverá conter vários mapas menores, com áreas específicas para diferentes faixas de nível. Não basta aumentar a vida dos monstros: cada área precisa ter sua própria identidade e composição de inimigos.

A história dos cinco Santuários também permitirá adicionar novas regiões no futuro sem precisar alterar a estrutura principal do jogo.

## **4. Criação do personagem**

A criação do personagem deve ser simples, bonita e apresentar imediatamente a identidade visual do jogo.

### **4.1 Escolha de gênero**

O jogador deverá escolher entre:

- Personagem masculino.
- Personagem feminino.

Os dois modelos deverão ter o mesmo conjunto de atributos, hitboxes, velocidade e possibilidades de combate.

As diferenças serão exclusivamente visuais: modelo, rosto, cabelo e animações adaptadas.

### **4.2 Escolha da classe inicial**

Após escolher o gênero, o jogador escolherá uma classe inicial.

**Guerreiro**

**Ladino**

**Arqueiro**

**Mago**

A classe inicial não deverá representar uma restrição permanente.

Ela servirá apenas para determinar:

- Equipamento inicial.
- Arma inicial.
- Habilidades iniciais.
- Distribuição inicial de atributos, caso aplicável.

**Não existirão requisitos de classe para equipar armas ou armaduras.**

Um personagem que começou como guerreiro poderá futuramente utilizar um cajado, arco ou livro mágico sem precisar criar outro personagem.

## **5. Sistema de armas e combate**

Esta será uma das principais características do jogo.

A progressão de combate será baseada na arma equipada, e não em uma classe fixa.

### **5.1 Armas disponíveis**

O jogo terá oito categorias iniciais de armas:

**Espada**

Equilíbrio

**Adagas**

Velocidade

**Martelo**

Impacto

**Arco**

Precisão

**Besta**

Disparo potente

**Lança**

Alcance

**Cajado**

Magia elemental

**Livro mágico**

Magia arcana

Cada categoria deverá ter identidade própria de combate.

| Arma         | Característica principal           |
| ------------ | ---------------------------------- |
| Espada       | Versatilidade e equilíbrio         |
| Adagas       | Velocidade, combos e crítico       |
| Martelo      | Alto impacto e atordoamento        |
| Arco         | Ataques à distância e mobilidade   |
| Besta        | Disparos pesados e perfuração      |
| Lança        | Alcance, estocadas e controle      |
| Cajado       | Magias elementais e dano em área   |
| Livro mágico | Magias arcanas, efeitos e controle |

Não quero oito armas que apenas mudam a aparência do ataque. Cada uma precisa oferecer uma experiência diferente.

### **5.2 Proficiência e experiência com armas**

Cada arma terá sua própria progressão de experiência.

Exemplo:

- O jogador equipa uma espada.
- Ao derrotar inimigos utilizando a espada, recebe experiência de proficiência.
- Ao alcançar determinados marcos, desbloqueia habilidades.
- Quando trocar para um arco, começa a desenvolver a proficiência com arco.
- A experiência de cada arma é independente e permanente.

A progressão não deve depender exclusivamente do golpe final. Participar efetivamente do combate com a arma equipada deverá contar para a proficiência.

### **5.3 Dez habilidades por categoria**

Cada categoria terá exatamente dez habilidades desbloqueáveis na primeira versão.

**Exemplo: Espada**

Árvore ilustrativa de progressão. Os níveis definitivos serão definidos durante o balanceamento.

1. **Corte Rápido**

   Ataque frontal de execução rápida.
2. **Golpe Cruzado**

   Dois cortes consecutivos.
3. **Estocada**

   Avanço curto com dano concentrado.
4. **Corte Circular**

   Ataque em área ao redor do personagem.
5. **Investida do Guerreiro**

   Avanço ofensivo contra o inimigo.
6. **Lâmina Perfurante**

   Golpe que ignora parte da defesa.
7. **Contra-ataque**

   Reação ofensiva após um bloqueio bem-sucedido.
8. **Dança das Lâminas**

   Sequência de ataques rápidos.
9. **Ruptura**

   Golpe pesado com alto dano e atordoamento.
10. **Execução Final**

    Poderoso ataque especial com tempo de recarga elevado.

As habilidades devem ser distribuídas por níveis de proficiência, com progressão gradual.

O jogador poderá desbloquear as dez habilidades, mas só poderá equipar quatro simultaneamente.

### **5.4 Seleção das habilidades**

As quatro habilidades ativas serão associadas às seguintes teclas:

# **Q**

Habilidade

# **E**

Habilidade

# **R**

Habilidade

# **F**

Habilidade

O jogador poderá abrir a interface de habilidades e substituir livremente as quatro habilidades equipadas, respeitando os desbloqueios.

A troca de habilidades não deverá exigir pagamento ou perda de experiência.

### **5.5 Controles**

O esquema inicial será:

| Tecla           | Função                   |
| --------------- | ------------------------ |
| W               | Movimentar para cima     |
| A               | Movimentar para esquerda |
| S               | Movimentar para baixo    |
| D               | Movimentar para direita  |
| Q               | Habilidade 1             |
| E               | Habilidade 2             |
| R               | Habilidade 3             |
| F               | Habilidade 4             |
| Espaço          | Esquiva (Dodge)          |
| Shift           | Bloqueio (Block)         |
| Clique esquerdo | Ataque básico            |
| I               | Inventário               |
| C               | Personagem e atributos   |
| K               | Habilidades              |
| M               | Mapa                     |
| Esc             | Menu                     |

Os controles deverão ser remapeáveis futuramente.

### **5.6 Qualidade do combate e animações**

18

Este requisito é extremamente importante.

O combate deve ser responsivo, fluido e visualmente satisfatório. Não quero personagens que parecem deslizar pelo chão, ataques sem impacto ou animações que atrasam a resposta aos comandos.

Requisitos obrigatórios:

- Movimentação em oito direções.
- Animações independentes de idle, walk, run, attack, dodge, block, hit e death.
- Animações específicas para cada família de armas.
- Transições suaves entre estados.
- Ataques com antecipação, momento de impacto e recuperação.
- Efeitos visuais de impacto nos inimigos.
- Pequenos efeitos de partículas, faíscas e rastros de armas.
- Feedback visual de dano e acerto crítico.
- Reação dos inimigos aos golpes.
- Animações de esquiva com invulnerabilidade temporária controlada.
- Bloqueio com redução de dano e possibilidade de contra-ataque em situações específicas.

**Particularmente para armas de distância:**

Flechas, virotes e magias deverão ser entidades visuais independentes, com velocidade, trajetória, colisão e efeitos próprios.

Não quero ataques instantâneos que simplesmente retiram vida do inimigo sem mostrar o projétil.

O disparo deve apresentar:

1. Animação de preparação.
2. Animação de disparo.
3. Projétil percorrendo o cenário.
4. Colisão com o inimigo.
5. Efeito visual de impacto.
6. Reação do inimigo.

Cada arma deverá ter sua própria sensação de disparo.

O arco deverá ser rápido e fluido. A besta deverá ter um disparo mais pesado, com preparação e impacto diferenciados. Cajado e livro mágico deverão possuir efeitos visuais próprios para cada escola de magia.

### **5.7 Regras técnicas de combate**

O Claude Code deverá implementar uma máquina de estados para o personagem, evitando conflitos entre animações e ações.

Exemplo de estados:

- Idle
- Moving
- Attacking
- Casting
- Dodging
- Blocking
- Hit
- Dead

As ações deverão respeitar regras de interrupção. Por exemplo, a esquiva poderá cancelar determinadas animações ofensivas, mas não deverá cancelar arbitrariamente todas as ações.

A lógica de combate deverá ser independente da lógica visual, permitindo ajustar tempos, dano e efeitos sem reescrever animações.

## **6. Sistema de atributos e equipamentos**

O personagem deverá possuir atributos tradicionais de RPG.

Sugestão inicial:

| Atributo     | Efeito                                        |
| ------------ | --------------------------------------------- |
| Força        | Dano físico e contribuição para armas pesadas |
| Destreza     | Precisão, velocidade e crítico                |
| Inteligência | Poder mágico                                  |
| Vitalidade   | Vida máxima e resistência                     |
| Agilidade    | Velocidade de movimento e esquiva             |
| Sorte        | Chance de crítico e propriedades de saque     |

Os atributos deverão ter sinergia com as armas, mas sem criar restrições artificiais.

Uma arma mágica poderá ser utilizada por um personagem com muita força, por exemplo, mas seus resultados serão diferentes dos de uma build especializada em inteligência.

### **6.1 Equipamentos**

Slots iniciais:

- Arma principal.
- Capacete.
- Peitoral.
- Luvas.
- Calças.
- Botas.
- Anel 1.
- Anel 2.
- Amuleto.

O visual do personagem deverá permanecer consistente.

**A roupa não mudará visualmente conforme os equipamentos.** A aparência será controlada por skins cosméticas, planejadas para uma atualização futura.

A arma equipada deverá aparecer na mão do personagem, respeitando seu tipo e suas animações.

### **6.2 Raridade dos itens**

Sugiro cinco categorias:

**Comum**

Atributos básicos.

**Incomum**

Pequeno bônus adicional.

**Raro**

Atributos melhores e propriedades adicionais.

**Épico**

Combinações especiais de atributos e efeitos.

**Lendário**

Propriedades únicas e identidade própria.

Os itens deverão ter atributos gerados ou definidos de forma controlada, respeitando sua categoria, nível e origem.

Equipamentos lendários poderão ter efeitos exclusivos, mas não devem tornar as outras raridades completamente inúteis.

## **7. Sistema de loot e farm**

O farm será o coração do jogo.

Os monstros deverão possuir tabelas de drop próprias, contendo:

- Equipamentos.
- Armas.
- Materiais de fabricação.
- Consumíveis.
- Itens especiais.
- Moedas.

Cada monstro deverá ter sua identidade de loot.

Por exemplo, um esqueleto guerreiro poderá dropar espadas antigas e fragmentos ósseos, enquanto uma aranha venenosa poderá dropar materiais utilizados na criação de equipamentos de resistência a veneno.

### **7.1 Regras de loot**

O sistema deverá ser orientado por tabelas de dados, não por valores espalhados pelo código.

Cada drop deverá possuir:

- Identificador.
- Chance de obtenção.
- Quantidade mínima e máxima.
- Categoria de raridade.
- Nível mínimo e máximo, quando aplicável.
- Regras específicas de obtenção.

As chances deverão ser configuráveis individualmente.

Um cuidado fundamental: o sistema de loot precisa permitir que um jogador passe algum tempo farmando um item raro sem que isso seja necessariamente frustrante, mas sem transformar itens raros em recompensas comuns.

Podemos implementar futuramente um sistema de proteção contra azar (*pity system*) para determinados drops raríssimos, desde que seja configurável e não comprometa a economia do jogo.

## **8. Progressão de nível**

O nível máximo normal será 100.

O jogador ganhará experiência ao derrotar monstros e completar atividades.

A progressão deverá ser cuidadosamente balanceada.

Não utilizar uma quantidade linear de XP por nível. O requisito deverá aumentar gradualmente, fazendo com que os últimos níveis sejam mais demorados.

A curva deverá ser configurável e testável por simulações.

O jogador deverá conseguir sentir uma evolução constante sem precisar ficar repetindo eternamente o mesmo monstro.

### **8.1 Sistema de atributos por nível**

Ao subir de nível, o personagem receberá pontos para investir em atributos.

O crescimento deverá ser controlado para evitar builds que se tornem excessivamente fortes apenas pela concentração de pontos em um único atributo.

A contribuição dos atributos para dano, defesa, velocidade e crítico deverá seguir fórmulas com limites e retornos decrescentes quando necessário.

## **9. Sistema de Ascensão**

Mecânica central de endgame

Quando alcançar o nível 100, o jogador poderá realizar uma ascensão.

A ascensão reinicia o personagem no nível 1, mas concede um bônus permanente de progressão.

O limite será de cinco ascensões.

**Exemplo visual da progressão**

## **0**

**Nível 1**

Personagem inicial

## **1**

**Ascensão 1**

Retorna ao nível 1 com bônus permanente

## **2**

**Ascensão 2**

Novo ciclo de progressão

## **3**

**Ascensão 3**

Atributos iniciais superiores

## **4**

**Ascensão 4**

Preparação para o último ciclo

## **5**

**Ascensão 5**

Ascensão máxima

### **9.1 Regras da ascensão**

Ao ascender:

- O nível retorna para 1.
- A experiência de personagem é reiniciada.
- Os pontos de atributos distribuídos são resetados.
- O jogador recebe os bônus permanentes da ascensão.
- A progressão de proficiência das armas é preservada.
- As habilidades de armas já desbloqueadas são preservadas.
- Os equipamentos, materiais e inventário são preservados.
- A ascensão atual é registrada na conta.

A intenção é permitir que o jogador experimente novas builds sem perder tudo aquilo que conquistou durante a jornada.

**Minha recomendação:** a ascensão não deve simplesmente multiplicar todo o dano. Ela deverá oferecer bônus controlados, principalmente nos atributos iniciais e na progressão, para que o sistema não destrua o balanceamento dos mapas de nível baixo.

O balanceamento precisará considerar personagens com diferentes níveis de ascensão.

## **10. Inimigos e inteligência artificial**

Os inimigos não deverão ser apenas obstáculos com barras de vida.

Cada criatura precisa possuir um comportamento característico.

### **Categorias de inimigos**

| Categoria   | Comportamento                                       |
| ----------- | --------------------------------------------------- |
| Comum       | Patrulha, aproximação e ataque básico               |
| Agressivo   | Persegue o jogador por distâncias maiores           |
| À distância | Mantém distância e dispara projéteis                |
| Defensivo   | Bloqueia e possui resistência elevada               |
| Elite       | Possui atributos superiores e habilidades especiais |
| Chefe       | Possui múltiplos padrões de ataque e fases          |

### **Comportamentos obrigatórios**

- Patrulhamento dentro de uma área.
- Detecção do jogador por distância e, quando apropriado, linha de visão.
- Perseguição.
- Ataque com intervalo definido.
- Retorno à área original quando perder o alvo.
- Reação a ataques.
- Estados de atordoamento, lentidão e outros efeitos.
- Morte e desaparecimento controlado.
- Respawn configurável.

Os chefes deverão possuir padrões reconhecíveis, com avisos visuais antes dos ataques mais perigosos.

Isso permitirá que o jogador aprenda os padrões e melhore sua execução, em vez de depender apenas de possuir atributos elevados.

## **11. Balanceamento — prioridade máxima**

Quero que o balanceamento seja tratado como um sistema central do projeto, não como uma etapa de acabamento.

O Claude Code deverá desenvolver uma estrutura de dados e ferramentas que permitam ajustar números sem precisar modificar a lógica principal.

### **11.1 Balanceamento dos monstros**

Cada monstro deverá ter:

- Nível.
- Vida.
- Dano físico.
- Dano mágico, quando aplicável.
- Defesa.
- Resistências.
- Velocidade.
- Alcance de detecção.
- Velocidade de ataque.
- Experiência concedida.
- Tabela de drops.
- Tempo de respawn.

### **11.2 Balanceamento dos equipamentos**

Cada item deverá ter atributos compatíveis com seu nível e raridade.

Não poderá existir um item de nível baixo que, por uma combinação aleatória de atributos, supere facilmente todos os equipamentos de níveis muito superiores.

Efeitos especiais deverão possuir limites e regras de acúmulo.

### **11.3 Balanceamento das armas**

As oito armas precisam ser competitivas dentro de suas especialidades.

Uma arma de alto dano por segundo não deve ser automaticamente superior a uma arma mais lenta.

Devem ser considerados:

- Dano por segundo (DPS).
- Alcance.
- Velocidade de ataque.
- Tempo de recuperação.
- Mobilidade.
- Dano em área.
- Capacidade de controle.
- Consumo de recursos, se aplicável.
- Facilidade de execução.

### **11.4 Ferramentas de simulação**

Solicito a criação de testes automatizados ou simuladores para avaliar:

1. Tempo médio para derrotar cada categoria de inimigo.
2. Tempo estimado para subir de nível.
3. DPS médio das armas.
4. Eficiência das diferentes combinações de habilidades.
5. Tempo médio necessário para obter equipamentos.
6. Diferença de poder entre raridades.
7. Evolução do poder de personagens de diferentes níveis de ascensão.

Os resultados deverão permitir identificar armas muito fortes, builds inviáveis e monstros excessivamente difíceis.

**Não balancear o jogo apenas por sensação.** Utilizar métricas, testes e simulações, com validação através de testes reais de gameplay.

## **12. Interface e HUD**

A interface deverá ter identidade medieval, mas sem exagerar nos elementos decorativos.

Quero uma interface elegante, legível e moderna, sem parecer um painel genérico de jogo feito automaticamente.

17

### **HUD principal**

Deverá exibir:

- Barra de vida.
- Barra de mana ou recurso equivalente.
- Nível atual.
- Experiência atual.
- Indicador de ascensão.
- Ícone da arma equipada.
- Quatro habilidades ativas com teclas Q, E, R e F.
- Indicadores de cooldown.
- Quantidade de moedas.
- Indicadores de buffs e debuffs.

A interface não deverá ocupar espaço excessivo do cenário.

### **Menus**

- Inventário.
- Equipamentos.
- Atributos.
- Habilidades.
- Proficiência das armas.
- Mapa.
- Missões.
- Configurações.
- Informações de monstros, quando disponíveis.

O inventário deverá possuir filtros, ordenação e comparação de equipamentos.

Ao passar o mouse sobre um equipamento, o jogador deverá conseguir visualizar rapidamente os atributos e comparar com o item atualmente equipado.

## **13. Mapas, exploração e respawn**

O mundo deverá ser dividido em mapas menores, conectados por passagens, estradas, portais ou outros pontos de transição.

Cada mapa deverá possuir:

- Identidade visual própria.
- Distribuição de monstros.
- Áreas de farm.
- Pontos de interesse.
- Obstáculos e colisões.
- Elementos decorativos.
- Pontos de entrada e saída.
- Locais de respawn.

A câmera deverá acompanhar o personagem suavemente.

A movimentação deverá respeitar colisões com árvores, pedras, construções e demais elementos do cenário.

O personagem deverá ser renderizado de acordo com sua posição no cenário, respeitando a profundidade dos objetos (*Y-sorting*).

Isso é especialmente importante para a qualidade visual da visão top-down.

## **14. Direção artística**

Este projeto terá uma identidade visual híbrida.

[ipic.ai](https://www.ipic.ai/images/zlA8pO/view)

**Personagens: HD e acabamento polido**

- Personagens detalhados.
- Silhuetas claras.
- Animações fluidas.
- Equipamentos visualmente reconhecíveis.
- Efeitos de combate de alta qualidade.

    [generatorjiko.amebaownd.com](https://generatorjiko.amebaownd.com/posts/52109143/)

  **Ambientes: soft pixel art**
- Cenários em pixel art suave.
- Paleta de cores harmoniosa.
- Vegetação e construções detalhadas.
- Iluminação ambiental.
- Texturas com aparência artesanal.
- Tiles e objetos com escala consistente.

Um cuidado importante: personagens HD sobre um cenário pixelado podem parecer pertencer a jogos diferentes.

Será necessário estabelecer uma direção de arte que harmonize os dois estilos, através de paleta, iluminação, contornos, sombras e escala.

Não utilizar personagens 3D genéricos ou sprites de baixa qualidade como solução definitiva.

### **Animações necessárias**

Cada personagem deverá possuir animações direcionais adequadas:

- Idle.
- Walk.
- Run, se implementado.
- Ataques específicos por arma.
- Esquiva.
- Bloqueio.
- Recebimento de dano.
- Morte.
- Conjuração de magia.

A estrutura de animação deverá permitir adicionar novas armas sem precisar reconstruir todo o sistema de personagens.

## **15. Desempenho e estabilidade**

A qualidade visual não pode comprometer a fluidez.

Metas de desenvolvimento:

- Alvo de 60 FPS em computadores comuns compatíveis.
- Atualização da simulação independente da taxa de renderização.
- Uso de atlas de texturas.
- Pooling de projéteis e efeitos repetitivos.
- Descarte ou suspensão de entidades fora da área relevante.
- Controle de partículas simultâneas.
- Carregamento organizado de mapas e recursos.
- Prevenção de vazamentos de memória.
- Otimização de colisões.
- Recuperação adequada de erros e reconexões.

O projeto deverá utilizar WebGL quando disponível, com fallback apropriado para navegadores compatíveis.

A interface deverá ser responsiva, priorizando inicialmente computadores e navegadores desktop. Compatibilidade móvel poderá ser desenvolvida posteriormente.

## **16. Salvamento e persistência em nuvem**

O jogo deverá possuir contas de usuário.

O jogador deverá poder acessar sua conta de outro computador e continuar exatamente de onde parou.

Informações persistidas:

- Personagem.
- Gênero.
- Classe inicial.
- Nível.
- Experiência.
- Ascensão.
- Atributos.
- Proficiência de cada arma.
- Habilidades desbloqueadas.
- Habilidades equipadas.
- Equipamentos.
- Inventário.
- Moedas.
- Progresso de missões.
- Localização e estado do personagem.

O salvamento deverá ocorrer automaticamente em momentos importantes, como:

- Alteração de equipamento.
- Subida de nível.
- Conclusão de missão.
- Aquisição de itens.
- Ascensão.
- Encerramento da sessão.

Também deverá existir um mecanismo periódico de salvamento.

**Não depender exclusivamente de LocalStorage para guardar o progresso.** O navegador poderá manter cache ou configurações locais, mas o estado oficial deverá ser persistido na nuvem.

As operações de inventário, recompensas e progressão deverão ser protegidas contra duplicações e alterações indevidas. O cliente não deverá poder simplesmente enviar um valor arbitrário de experiência, moedas ou itens para o banco.

Utilizar políticas de segurança no banco, validações e operações transacionais quando necessário.

## **17. Organização do código**

Solicito que o projeto seja construído com arquitetura modular.

Não concentrar todos os sistemas em um único arquivo ou em cenas gigantescas.

Estrutura sugerida:

```plaintext
src/
├── game/
│   ├── scenes/
│   ├── entities/
│   │   ├── player/
│   │   ├── enemies/
│   │   └── bosses/
│   ├── combat/
│   ├── weapons/
│   ├── skills/
│   ├── progression/
│   ├── inventory/
│   ├── items/
│   ├── loot/
│   ├── maps/
│   ├── ai/
│   └── effects/
│
├── ui/
│   ├── hud/
│   ├── inventory/
│   ├── character/
│   ├── skills/
│   ├── map/
│   └── menus/
│
├── data/
│   ├── weapons/
│   ├── skills/
│   ├── items/
│   ├── enemies/
│   ├── loot-tables/
│   ├── maps/
│   └── balance/
│
├── services/
│   ├── auth/
│   ├── database/
│   └── cloud-save/
│
└── shared/
    ├── types/
    ├── constants/
    └── utils/
```

A estrutura poderá ser adaptada durante o desenvolvimento, mas deverá preservar separação de responsabilidades.

### **Requisitos de qualidade do código**

- TypeScript com tipagem rigorosa.
- Componentes e sistemas reutilizáveis.
- Configurações de balanceamento externas à lógica de combate.
- Identificadores únicos para itens, armas, habilidades e inimigos.
- Testes unitários para fórmulas de progressão e balanceamento.
- Testes de integração para inventário e salvamento.
- Documentação dos sistemas principais.
- Ausência de duplicação desnecessária de código.

## **18. Escopo de desenvolvimento e etapas**

Não quero que o Claude Code tente desenvolver tudo de uma vez.

O projeto deverá ser construído em etapas funcionais, com validação antes de avançar.

1. **Etapa 1 — Fundação técnica**
   - Criar o projeto e configurar Phaser.
   - Configurar TypeScript e estrutura modular.
   - Preparar ambiente de nuvem e GitHub.
   - Criar o primeiro mapa de testes.
   - Implementar movimentação WASD e câmera.
   - Implementar colisões.
   - Criar personagem provisório.
2. **Etapa 2 — Combate**
   - Ataque básico.
   - Sistema de estados e animações.
   - Dodge e Block.
   - Projéteis.
   - Inimigos e IA básica.
   - Sistema de dano e vida.
   - Testar responsividade e desempenho.
3. **Etapa 3 — Sistema de armas**
   - Implementar as oito categorias.
   - Criar proficiência individual.
   - Criar as dez habilidades por arma.
   - Sistema de desbloqueio.
   - Seleção das quatro habilidades ativas.
4. **Etapa 4 — RPG e progressão**
   - Criação do personagem.
   - Sistema de atributos.
   - Experiência e níveis.
   - Equipamentos.
   - Inventário.
   - Drops e raridades.
   - Sistema de ascensão.
5. **Etapa 5 — Mundo e conteúdo**
   - Criar Greenfall.
   - Implementar monstros e chefes.
   - Criar NPCs.
   - Implementar missões.
   - Criar áreas de farm.
   - Expandir para as demais regiões.
6. **Etapa 6 — Backend e persistência**
   - Criar autenticação.
   - Banco de dados.
   - Salvamento na nuvem.
   - Recuperação de sessão.
   - Proteção contra duplicação de recompensas.
7. **Etapa 7 — Balanceamento e polimento**
   - Simulações.
   - Ajustes de progressão.
   - Ajustes de loot.
   - Ajustes de inimigos.
   - Otimização.
   - Animações finais.
   - Testes de gameplay.
8. **Etapa 8 — Publicação**
   - Publicação na hospedagem.
   - Testes em diferentes computadores.
   - Verificação de persistência.
   - Correção de problemas.
   - Primeira versão jogável.

### **18.1 Critério para avançar de etapa**

Cada etapa deverá terminar com uma versão funcional e testável.

O Claude Code deverá:

1. Informar o que foi implementado.
2. Apresentar os arquivos e sistemas criados.
3. Executar testes e corrigir erros.
4. Verificar se as funcionalidades anteriores continuam funcionando.
5. Documentar decisões técnicas importantes.
6. Só então iniciar a próxima etapa.

Não considerar uma funcionalidade concluída apenas porque o código foi escrito. Ela precisa ser executada e testada.

## **19. Decisões adicionais que recomendo**

Além dos requisitos originais, existem algumas decisões que considero importantes para o sucesso do projeto.

### **19.1 Não criar todas as armas simultaneamente**

Embora o objetivo final sejam oito armas, recomendo começar com três armas completamente funcionais:

- Espada.
- Arco.
- Cajado.

Essas três categorias permitem validar combate corpo a corpo, projéteis físicos e magia.

Depois que os sistemas estiverem sólidos, as demais armas poderão ser desenvolvidas utilizando a mesma arquitetura.

### **19.2 Criar um sistema de dados independente**

Armas, habilidades, monstros, equipamentos, experiência e drops deverão ser definidos em arquivos de dados.

Assim, futuramente poderemos adicionar 50 monstros ou 100 equipamentos sem precisar reconstruir os sistemas principais.

### **19.3 Criar um painel administrativo**

Recomendo planejar um painel administrativo, mesmo que sua implementação fique para uma etapa posterior.

Imagine poder acessar uma página e alterar:

- Vida dos monstros.
- Dano dos monstros.
- Experiência concedida.
- Chances de drop.
- Atributos de equipamentos.
- XP necessária por nível.
- Tempos de respawn.
- Dano das habilidades.

Sem precisar editar código ou solicitar ao Claude Code que altere arquivos manualmente.

Isso será extremamente útil para balancear o jogo.

### **19.4 Criar um sistema de spawn inteligente**

Os monstros deverão reaparecer de maneira organizada, evitando que o mapa fique vazio ou que dezenas de inimigos apareçam simultaneamente.

Cada região deverá ter limites de população, pontos de spawn e tempos de respawn configuráveis.

### **19.5 Não transformar a ascensão em uma obrigação frustrante**

A ascensão deve ser desejável, mas não pode obrigar o jogador a repetir exatamente a mesma experiência cinco vezes.

Recomendo que cada ascensão ofereça algum benefício perceptível, sem invalidar o conteúdo de níveis anteriores ou tornar o personagem excessivamente poderoso.

## **20. Diretrizes obrigatórias para o Claude Code**

Esta seção deverá orientar o comportamento do agente durante todo o desenvolvimento.

1. Não desenvolver o projeto inteiro em uma única execução.
2. Não criar sistemas provisórios que precisem ser completamente descartados posteriormente, quando uma solução modular for viável desde o início.
3. Não utilizar números aleatórios de balanceamento sem documentar suas premissas.
4. Não criar armas com habilidades repetidas apenas mudando os efeitos visuais.
5. Não comprometer a fluidez das animações em favor de uma implementação mais simples.
6. Não utilizar assets genéricos como solução final para personagens.
7. Não armazenar dados oficiais de progressão exclusivamente no navegador.
8. Não implementar funcionalidades sem testar sua integração com os sistemas existentes.
9. Não deixar erros silenciosos no console.
10. Manter documentação atualizada.
11. Priorizar código sustentável e expansível.
12. Antes de introduzir uma dependência técnica, avaliar se ela realmente é necessária.
13. Não substituir sistemas funcionais sem avaliar possíveis regressões.
14. Não avançar para grandes quantidades de conteúdo antes de validar a qualidade do núcleo do jogo.

**O objetivo não é produzir rapidamente uma demonstração visual. É construir a fundação de um RPG que possa receber atualizações e novos conteúdos durante muito tempo.**

## **21. Primeira entrega esperada**

A primeira entrega não deverá ser o jogo completo.

Quero um protótipo jogável contendo:

- Tela inicial.
- Criação de personagem masculino ou feminino.
- Escolha de classe inicial.
- Personagem provisório com animações.
- Primeiro mapa de Greenfall.
- Movimentação WASD.
- Câmera seguindo o personagem.
- Colisões com cenário.
- Um inimigo funcional.
- Ataque básico.
- Esquiva.
- Bloqueio.
- Uma habilidade de espada.
- Sistema básico de vida e dano.
- Um projétil funcional para demonstrar combate à distância, mesmo que o arco ainda não esteja completo.

Esse protótipo deverá permitir avaliar principalmente a qualidade visual, a movimentação e a sensação do combate.

**Não avançar para a produção de dezenas de monstros, itens e mapas antes de validar esse protótipo.**

# **22. Instrução inicial para o Claude Code**

Além do documento acima, eu enviaria esta instrução junto com ele:

Você será o principal desenvolvedor e arquiteto de software deste projeto.

Leia integralmente o documento de requisitos antes de começar a desenvolver.

Sua responsabilidade não é apenas escrever código, mas ajudar a transformar esta visão em um RPG funcional, com arquitetura sólida, boa experiência de jogo e possibilidade de expansão futura.

Antes de implementar qualquer funcionalidade:

1. Analise os requisitos e identifique possíveis problemas técnicos.
2. Pesquise a documentação oficial das tecnologias escolhidas quando necessário.
3. Apresente uma proposta de arquitetura inicial.
4. Identifique dependências, riscos e decisões que precisam ser tomadas.
5. Divida o desenvolvimento em etapas pequenas e verificáveis.

Não comece implementando todos os sistemas simultaneamente.

Primeiro, prepare a fundação técnica e desenvolva o protótipo jogável descrito na seção 21.

Durante todo o projeto, mantenha como prioridades:

- Qualidade e fluidez do combate.
- Animações naturais e responsivas.
- Identidade visual consistente.
- Arquitetura modular.
- Balanceamento baseado em dados e testes.
- Salvamento seguro na nuvem.
- Facilidade para adicionar novos conteúdos.

Quando encontrar uma decisão não especificada, proponha a melhor solução técnica, explique brevemente o motivo e registre a decisão na documentação.

Não invente funcionalidades complexas sem necessidade e não simplifique requisitos importantes sem comunicar.

Você tem liberdade para sugerir melhorias, desde que preserve a identidade central do jogo.

**Sua primeira tarefa é apresentar o plano técnico e a arquitetura proposta. Aguarde minha validação antes de iniciar a implementação.**

# **23. Referências técnicas consultadas**

Algumas decisões do documento foram fundamentadas na documentação atual das tecnologias:

- [Phaser 4](https://phaser.io/download/phaser4) — versão 4.3.0, com renderizador WebGL modernizado.
- [Phaser — visão geral oficial](https://www.phaser.io/oss/docs/phaser/getting-started/what-is-phaser) — framework 2D para jogos executados no navegador.
- [Supabase Auth](https://supabase.com/docs/guides/auth) — autenticação e gerenciamento de usuários.
- [Supabase Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security?campaign=authjs\&medium=referral) — proteção de dados por usuário.
- [Cloudflare Git Integration](https://developers.cloudflare.com/pages/configuration/git-integration/) — publicação integrada ao repositório.

# **Minha recomendação para começarmos**

Quero destacar três decisões estratégicas.

**1. O combate vem antes do conteúdo**

Se movimentar, atacar, esquivar e acertar um inimigo precisa ser prazeroso mesmo quando o personagem está no nível 1. É isso que fará o jogador querer passar horas farmando.

**2. Progressão precisa ser sustentável**

O sistema de armas, equipamentos, raridades, drops e ascensão deve nascer com regras bem definidas. Corrigir uma economia quebrada depois de centenas de itens implementados é muito mais difícil.

**3. O projeto deve nascer na nuvem**

Não deixaria a migração para a nuvem para o final. GitHub, ambiente de desenvolvimento remoto, banco de dados e publicação devem fazer parte da fundação.

**Uma última decisão que quero sugerir:** não começaria produzindo os cinco mapas. Começaria criando um único mapa de Greenfall muito bem feito, com um pequeno conjunto de monstros, três armas e combate excelente. Depois disso, expandir o mundo será muito mais seguro.

O próximo passo que recomendo é definir a identidade visual definitiva dos personagens e cenários, porque essa diferença entre personagens HD e ambiente soft pixel art será uma das características mais marcantes do projeto.
