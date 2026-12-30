# Etapa 3: três armas

Espada, arco e cajado, cada um com ataque básico, animações, dez habilidades e proficiência próprios. Os números ficam em `src/data/weapons`.

## Decisões

- **Troca de arma:** teclas 1, 2 e 3. Provisório: quando houver inventário (etapa 4), a arma virá do equipamento.
- **Classe:** define só a arma inicial. O Ladino usa a espada até as adagas existirem (etapa 6).
- **Proficiência:** vai de 1 a 20 por arma. A XP do inimigo é dividida conforme o dano que cada arma causou, e não por quem deu o golpe final. Cada nível soma 1% de dano.
- **Liberação:** as dez habilidades abrem nos níveis 1, 1, 2, 3, 5, 7, 9, 12, 15 e 18. Uma recém-liberada ocupa sozinha uma tecla vazia.
- **Recarga:** pertence à habilidade. Trocar de arma ou de tecla não a zera.
- **Mana:** só o ataque básico devolve.
- **Áreas no chão:** são ovais, como o chão é visto, e atingem exatamente o que o desenho mostra.
- **Nada é salvo** até a etapa 4.

## Garantias automáticas

- Nenhuma habilidade é outra com números diferentes (`tests/sim/armas.test.ts`).
- O melhor dano possível de cada arma num alvo único fica a até 15% da média (`npm run balance`; resultado em [balanceamento.md](balanceamento.md)).
- As 30 habilidades são usadas em sequência por dez minutos simulados, sem acumular objetos nem memória (`npm run test:e2e`).
