import { createGameData, type GameData } from '../../src/data';
import type { ActionDef } from '../../src/data/schema';
import type { MapDef, Obstacle, WeaponId } from '../../src/shared/types';
import { NO_COMMAND, type PlayerCommand, type SimEvent } from '../../src/sim/types';
import { STEP_MS, World } from '../../src/sim/world/World';

export function arena(obstacles: Obstacle[] = [], over: Partial<MapDef> = {}): MapDef {
  return { id: 'teste', name: 'Teste', width: 3000, height: 3000, playerSpawn: { x: 1000, y: 1000 }, obstacles, spawnAreas: [], ambience: 'vale', npcs: [], documents: [], portals: [], places: [], ...over };
}

const straightShot = (base: ActionDef): ActionDef => ({
  ...base, clip: 'cast', windupMs: 220, activeMs: 60, recoveryMs: 200, moveScale: 0.6, lunge: 0, manaCost: 10, cooldownMs: 1200,
  effect: { kind: 'projectile', visual: 'spark', speed: 700, radius: 16, range: 750, pierce: 0, damage: 1.7, knockback: 260, staggerMs: 260, hitstopMs: 60 },
});

export class Rig {
  readonly world: World;
  events: SimEvent[] = [];
  constructor(map = arena(), seed = 1, data: GameData = createGameData(), weapon?: WeaponId) {
    // Sem arma pedida: Estocada no Q e um tiro reto no E, para testar o que vale para qualquer habilidade.
    if (!weapon) { const s = data.weapons.sword.skills, [quick, thrust] = s; if (quick && thrust) { quick.action = straightShot(quick.action); s[0] = thrust; s[1] = quick; } }
    // Sem crítico nem variação, para números exatos.
    data.player.critChance = 0; data.player.damageVariance = 0;
    this.world = new World({ map, data, seed, weapon: weapon ?? 'sword' });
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
  /** Libera tudo e põe a habilidade na tecla Q. */
  know(skillId: string): void { this.world.arsenal.unlockAll(); this.world.arsenal.equip(this.world.arsenal.current, 0, skillId); }
  count(type: SimEvent['type']): number { return this.events.filter((e) => e.type === type).length; }
}
