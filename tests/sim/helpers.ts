import { createGameData, type GameData } from '../../src/data';
import type { MapDef, Obstacle } from '../../src/shared/types';
import { NO_COMMAND, type PlayerCommand, type SimEvent } from '../../src/sim/types';
import { STEP_MS, World } from '../../src/sim/world/World';

export function arena(obstacles: Obstacle[] = [], over: Partial<MapDef> = {}): MapDef {
  return { id: 'teste', name: 'Teste', width: 3000, height: 3000, playerSpawn: { x: 1000, y: 1000 }, obstacles, spawnAreas: [], ...over };
}

export class Rig {
  readonly world: World;
  events: SimEvent[] = [];
  constructor(map = arena(), seed = 1, data: GameData = createGameData()) {
    // Sem crítico nem variação, para números exatos.
    data.player.critChance = 0; data.player.damageVariance = 0;
    this.world = new World({ map, data, seed });
    this.events.push(...this.world.drainEvents());
  }
  get p() { return this.world.player; }
  step(cmd: Partial<PlayerCommand> = {}): SimEvent[] {
    this.world.step({ ...NO_COMMAND, aim: { x: this.p.pos.x + 100, y: this.p.pos.y }, ...cmd });
    const e = this.world.drainEvents();
    this.events.push(...e);
    return e;
  }
  run(ms: number, cmd: Partial<PlayerCommand> = {}): void { for (let t = 0; t < ms; t += STEP_MS) this.step(cmd); }
  goblin(dx: number, dy = 0) {
    const def = this.world.data.enemies.goblin;
    if (!def) throw new Error('sem goblin');
    return this.world.spawnEnemy(def, { x: this.p.pos.x + dx, y: this.p.pos.y + dy });
  }
  count(type: SimEvent['type']): number { return this.events.filter((e) => e.type === type).length; }
}
