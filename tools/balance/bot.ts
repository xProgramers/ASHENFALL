/** Jogador automático para medir lutas: persegue ou mantém distância, usa habilidades, reage aos avisos e bebe poções. */
import { createGameData } from '../../src/data';
import { ITEM_BASES } from '../../src/data/items/bases';
import type { ActionDef } from '../../src/data/schema';
import type { AttributeId, SlotId, WeaponId } from '../../src/shared/types';
import { newHero, totalPoints, zeroAttributes, type HeroState } from '../../src/sim/progression/hero';
import { scaleEnemy } from '../../src/sim/progression/scaling';
import type { PlayerCommand } from '../../src/sim/types';
import { NO_COMMAND } from '../../src/sim/types';
import type { Slot } from '../../src/sim/weapons/Arsenal';
import { STEP_MS, World } from '../../src/sim/world/World';
import { arena } from '../../tests/sim/helpers';
import { STANCE, worth } from './dps';

const MAIN: Record<WeaponId, AttributeId> = { sword: 'str', dagger: 'dex', hammer: 'str', spear: 'str', bow: 'dex', crossbow: 'dex', staff: 'int', book: 'int' };
const PIECES = [['helmet', 'helmet', 'vit'], ['chest', 'chest', 'hpPct'], ['gloves', 'gloves', null], ['pants', 'pants', 'defensePct'], ['boots', 'boots', 'agi'], ['ring1', 'ring', 'damage'], ['ring2', 'ring', 'crit'], ['amulet', 'amulet', null]] as const;

/** Personagem típico do nível: metade dos pontos no dano e peças incomuns, como quem chega caçando. */
export function typicalHero(weapon: WeaponId, level: number): HeroState {
  const h = newHero(weapon), n = totalPoints(level), geared = level >= 4;
  h.level = level;
  h.spent = { ...zeroAttributes(), [MAIN[weapon]]: Math.round(n * 0.5), vit: Math.round(n * 0.3), luk: n - Math.round(n * 0.5) - Math.round(n * 0.3) };
  let uid = 900;
  const piece = (icon: string, affix: AttributeId | 'hpPct' | 'defensePct' | 'damage' | 'crit') => ({
    uid: uid++, base: Object.values(ITEM_BASES).filter((b) => b.kind === icon && !b.cloth && b.from <= level && !b.id.startsWith('u-')).at(-1)?.id ?? `${icon}-1`,
    rarity: 'uncommon' as const, level, main: 1, affixes: [{ id: affix, roll: 1 }],
  });
  if (geared) { h.inventory.gear[weapon] = piece(weapon, MAIN[weapon]); for (const [slot, icon, affix] of PIECES) h.inventory.gear[slot as SlotId] = piece(icon, affix ?? MAIN[weapon]); }
  h.inventory.stacks = { 'potion-health': 6, 'potion-mana': 4 };
  return h;
}

export interface Fight { win: boolean; seconds: number; lost: number; potions: number; left: number }

/** `react`: chance de reagir a cada aviso de golpe. `skill`: quantas habilidades leva. */
export function duel(o: { enemy: string; level: number; weapon: WeaponId; react: number; seed: number; count?: number; /** Em vez de esquivar, segura o bloqueio de frente para o golpe. */ guard?: boolean; /** Muda os dados antes da luta, para comparar números. */ tweak?: (d: ReturnType<typeof createGameData>) => void; /** Inimigos seguidos, um por vez, sem descanso: mede a caça, não só a primeira explosão. */ rounds?: number; heroLevel?: number; skills?: number; maxSeconds?: number }): Fight {
  const data = createGameData(), base = data.enemies[o.enemy];
  if (!base) throw new Error(`sem ${o.enemy}`);
  o.tweak?.(data);
  const def = { ...scaleEnemy(base, o.level, data.player), loot: [] }, hero = typicalHero(o.weapon, o.heroLevel ?? o.level);
  const w = new World({ map: arena([], { playerSpawn: { x: 1500, y: 1500 } }), data, seed: o.seed, hero }), p = w.player;
  const pool = data.weapons[o.weapon].skills.slice(0, 3 + Math.floor(o.level / 4)).map((s) => s.action).filter((a) => !a.needsBlock && value(a) > 0).sort((a, b) => value(b) - value(a)).slice(0, o.skills ?? 4);
  w.arsenal.unlockAll();
  pool.forEach((a, i) => w.arsenal.equip(o.weapon, i as Slot, a.id));
  const n = o.count ?? 1, stance = STANCE[o.weapon], far = stance.ranged;
  const foes = Array.from({ length: n }, (_, i) => w.spawnEnemy(def, { x: 1500 + (far ? 300 : 230), y: 1500 + (i - (n - 1) / 2) * 80 }));
  for (const f of foes) f.onHurt();
  const main = foes[0], decided = new Map<object, boolean>();
  if (!main) throw new Error('sem luta');
  let start = -1, fighting = 0, round = 1, t = 0, taken = 0, potions = 0, hp = p.hp;
  for (; t < (o.maxSeconds ?? 60) * 1000 && p.state !== 'dead'; t += STEP_MS) {
    if (foes.every((f) => f.actor.state === 'dead')) {
      fighting += t - Math.max(0, start);
      if (round++ >= (o.rounds ?? 1)) break;
      const next = w.spawnEnemy(def, { x: 1500 + (p.pos.x > 1500 ? -1 : 1) * 100, y: 1500 });
      next.onHurt(); foes.push(next); start = -1;
    }
    const gap = (e: typeof main) => Math.hypot(e.actor.pos.x - p.pos.x, e.actor.pos.y - p.pos.y);
    const alive = [...w.enemies.values()].filter((e) => e.actor.state !== 'dead').sort((a, b) => gap(a) - gap(b)), near = alive[0];
    if (!near) break;
    const cmd: PlayerCommand = { ...NO_COMMAND, aim: { ...near.actor.pos } }, d = gap(near);
    // Aviso de golpe: decide uma vez por golpe e reage perto do fim da preparação.
    const flee = (x: number, y: number) => { const l = Math.hypot(p.pos.x - x, p.pos.y - y) || 1; return { x: (p.pos.x - x) / l, y: (p.pos.y - y) / l }; };
    for (const e of alive) {
      const act = e.actor.action, k = act?.def.effect;
      if (!act || !k || k.kind === 'summon' || k.kind === 'area' || act.phase !== 'windup') continue;
      const reach = (k.kind === 'arc' ? k.range : k.kind === 'line' ? k.length : k.kind === 'projectile' ? 380 : 0) + act.def.lunge + 20;
      if (gap(e) > reach) continue;
      if (!decided.has(act)) decided.set(act, w.rng.next() < o.react);
      if (!decided.get(act)) continue;
      if (o.guard) { if (act.phaseMs > act.def.windupMs - 260) { cmd.block = true; cmd.aim = { ...e.actor.pos }; } continue; }
      const around = k.kind === 'arc' && k.angleDeg >= 360;
      if (around) { cmd.move = flee(e.actor.pos.x, e.actor.pos.y); if (act.phaseMs > act.def.windupMs - 200) cmd.dodgePressed = true; }
      else if (act.phaseMs > act.def.windupMs - 170) { cmd.dodgePressed = true; cmd.move = { x: -Math.sin(act.angle), y: Math.cos(act.angle) }; }
    }
    // Praga que persegue: sair do caminho no lançamento não basta; a esquiva é na chegada.
    for (const b of w.projectiles.values()) {
      const k = b.def.effect;
      if (b.ownerId === p.id || k.kind !== 'projectile' || !k.homing || Math.hypot(b.pos.x - p.pos.x, b.pos.y - p.pos.y) > 95) continue;
      if (!decided.has(b)) decided.set(b, w.rng.next() < o.react);
      if (decided.get(b)) { const a = Math.atan2(b.vel.y, b.vel.x); cmd.dodgePressed = true; cmd.move = { x: -Math.sin(a), y: Math.cos(a) }; }
    }
    for (const a of w.areas.values()) {
      if (a.ownerId === p.id || Math.hypot(a.pos.x - p.pos.x, a.pos.y - p.pos.y) > a.radius + 24) continue;
      if (!decided.has(a)) decided.set(a, w.rng.next() < o.react);
      if (decided.get(a)) cmd.move = flee(a.pos.x, a.pos.y);
    }
    if (p.hp < p.maxHp * 0.45 && w.potionLeftMs('potion-health') === 0 && (w.inventory.stacks['potion-health'] ?? 0) > 0) { cmd.potionPressed = 'potion-health'; potions++; }
    const busyNow = cmd.move.x !== 0 || cmd.move.y !== 0;
    if (!cmd.dodgePressed && !cmd.block) {
      const reach = stance.reach;
      if (d < reach) { cmd.attack = true; const s = ([0, 1, 2, 3] as const).find((i) => { const k = w.arsenal.equipped(i); return k && w.arsenal.cooldownOf(k.id) === 0 && w.mana >= k.manaCost; }); if (s !== undefined) cmd.skillPressed = s; }
      if (!busyNow && d > stance.near) cmd.move = { x: near.actor.pos.x - p.pos.x, y: near.actor.pos.y - p.pos.y };
      else if (!busyNow && d < stance.keep) cmd.move = flee(near.actor.pos.x, near.actor.pos.y);
    }
    w.step(cmd);
    for (const e of w.drainEvents()) if (e.type === 'hit' && start < 0) start = t;
    taken += Math.max(0, hp - p.hp); hp = p.hp;
  }
  return { win: p.state !== 'dead' && foes.every((f) => f.actor.state === 'dead'), seconds: fighting / 1000 / foes.length, lost: taken / p.maxHp, potions, left: main.actor.hp / main.actor.maxHp };
}
const busy = (a: ActionDef) => a.windupMs + a.activeMs + a.recoveryMs;
/** Quanto rende levar a habilidade: dano por tempo de recarga. Proteção também conta: quem luta de longe leva a Barreira. */
const value = (a: ActionDef) => (a.effect.kind === 'shield' ? 6 : worth(a) * busy(a)) / Math.max(a.cooldownMs, 1500);
