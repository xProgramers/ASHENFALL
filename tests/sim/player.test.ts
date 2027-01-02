import { describe, expect, it } from 'vitest';
import { STEP_MS } from '../../src/sim/world/World';
import type { WeaponId } from '../../src/shared/types';
import { Rig, arena } from './helpers';

describe('movimento', () => {
  it('corre à mesma velocidade na reta e na diagonal', () => {
    const a = new Rig(), b = new Rig();
    a.run(1000, { move: { x: 1, y: 0 } });
    b.run(1000, { move: { x: 1, y: 1 } });
    const da = a.p.pos.x - 1000, db = Math.hypot(b.p.pos.x - 1000, b.p.pos.y - 1000);
    expect(da).toBeGreaterThan(210);
    expect(Math.abs(da - db)).toBeLessThan(1);
  });
  it('responde no primeiro passo após o comando', () => {
    const r = new Rig();
    r.step({ move: { x: 0, y: -1 } });
    expect(r.p.state).toBe('moving');
    expect(r.p.pos.y).toBeLessThan(1000);
  });
  it('desliza ao longo de paredes sem entrar nelas', () => {
    const r = new Rig(arena([{ kind: 'rect', x: 1100, y: 0, w: 50, h: 3000, blocksProjectiles: true }]));
    r.run(1500, { move: { x: 1, y: 1 } });
    expect(r.p.pos.x).toBeCloseTo(1100 - r.p.radius, 0);
    expect(r.p.pos.y).toBeGreaterThan(1150);
  });
});

describe('corrida', () => {
  const east = { move: { x: 1, y: 0 }, sprint: true };
  it('é mais rápida na medida dos dados, e só com uma direção', () => {
    const walk = new Rig(), run = new Rig(), still = new Rig(), { scale } = walk.world.data.player.sprint;
    walk.run(2000, { move: { x: 1, y: 0 } }); run.run(2000, east); still.run(200, { sprint: true });
    expect((run.p.pos.x - 1000) / (walk.p.pos.x - 1000)).toBeCloseTo(scale, 1);
    expect(run.p.sprinting).toBe(true); expect(still.p.sprinting).toBe(false); expect(still.p.pos.x).toBe(1000);
  });
  it('para ao atacar, ao bloquear e ao levar um golpe, e volta depois da pausa', () => {
    for (const act of ['attack', 'block', 'hurt'] as const) {
      const r = new Rig(), rest = r.world.data.player.sprint.breakMs;
      r.run(300, east);
      if (act === 'hurt') { const g = r.goblin(45); for (let t = 0; t < 4000 && !r.events.some((e) => e.type === 'hit' && e.targetId === r.p.id); t += STEP_MS) r.step(); r.world.enemies.delete(g.actor.id); r.run(300); } else { r.step({ [act]: true, attackPressed: act === 'attack' }); r.run(act === 'attack' ? 700 : 50, act === 'block' ? { block: true } : {}); }
      r.run(200, east); expect(r.p.sprinting, act).toBe(false);
      r.run(rest + 400, east); expect(r.p.sprinting, act).toBe(true);
    }
  });
  it('correndo olha para onde vai, mesmo com um alvo por perto', () => {
    const r = new Rig(); r.goblin(-200); r.step({ targetPressed: true }); r.run(200, { move: { x: 1, y: 0 } });
    expect(Math.abs(r.p.facing)).toBeGreaterThan(2);
    r.run(200, east); expect(r.p.facing).toBeCloseTo(0, 5);
  });
});

describe('arma empunhada', () => {
  it('sai no primeiro golpe, fica enquanto há luta e some quando ela acaba', () => {
    const r = new Rig(undefined, 1, undefined, 'book'), { calmMs } = r.world.data.player;
    r.run(500, { move: { x: 1, y: 0 } }); expect(r.world.drawn).toBe(false);
    r.step({ attackPressed: true }); r.step(); expect(r.world.drawn).toBe(true);
    r.run(calmMs - 500); expect(r.world.drawn).toBe(true);
    r.run(2500); expect(r.world.drawn).toBe(false);
  });
  it('com um inimigo no encalço, continua na mão', () => {
    const r = new Rig(undefined, 1, undefined, 'book'), g = r.goblin(300);
    r.step({ attackPressed: true }); for (let t = 0; t < 6000; t += STEP_MS) { r.p.hp = r.p.maxHp; r.step(); }
    expect(g.actor.state).not.toBe('dead'); expect(r.world.drawn).toBe(true);
  });
});

describe('esquiva', () => {
  it('percorre a distância definida (mais um curto deslize) e termina', () => {
    const r = new Rig();
    r.step({ dodgePressed: true, move: { x: 1, y: 0 } });
    r.run(500);
    expect(r.p.pos.x - 1000).toBeGreaterThan(180);
    expect(r.p.pos.x - 1000).toBeLessThan(220);
    expect(r.p.state).toBe('idle');
  });
  it('não atravessa parede fina', () => {
    const r = new Rig(arena([{ kind: 'rect', x: 1040, y: 0, w: 4, h: 3000, blocksProjectiles: true }]));
    r.step({ dodgePressed: true, move: { x: 1, y: 0 } });
    r.run(500);
    expect(r.p.pos.x).toBeLessThan(1040);
  });
  it('cancela a recuperação do golpe, mas nunca a fase ativa', () => {
    const r = new Rig();
    r.step({ attackPressed: true });
    r.run(110);
    expect(r.p.action?.phase).toBe('active');
    r.step({ dodgePressed: true });
    expect(r.p.state).toBe('attacking');
    r.run(100);
    expect(r.p.state).toBe('dodging');
  });
  it('não cancela a preparação da Estocada', () => {
    const r = new Rig();
    r.step({ skillPressed: 0 });
    r.run(20);
    r.step({ dodgePressed: true });
    expect(r.p.action?.def.id).toBe('sword.thrust');
  });
  it('pedida cedo demais, espera um pouco, sai logo que dá e não fica para muito depois', () => {
    const late = (at: number) => {
      const r = new Rig(undefined, 1, undefined, 'hammer'); r.know('hammer.leap'); r.world.mana = 999;
      r.step({ skillPressed: 0 }); r.run(at); expect(r.p.action?.def.id).toBe('hammer.leap');
      for (let t = 0; t < 1500; t += STEP_MS) { r.step({ dodgePressed: t === 0 }); if (r.p.state === 'dodging') return t; }
      return Infinity;
    };
    expect(late(200)).toBeLessThanOrEqual(350);
    expect(late(0)).toBe(Infinity);
  });
  it('corta os golpes que faltam de uma sequência', () => {
    const r = new Rig(undefined, 1, undefined, 'sword'); r.know('sword.dance'); r.world.mana = 999;
    r.step({ skillPressed: 0 });
    while (r.p.action?.phase === 'windup') r.step();
    r.step({ dodgePressed: true }); r.run(350);
    expect(r.count('dodge')).toBe(1);
  });
  it('clicar para atacar não apaga a esquiva pedida', () => {
    const r = new Rig();
    r.step({ attackPressed: true }); r.run(110);
    r.step({ dodgePressed: true }); r.step({ attackPressed: true, attack: true }); r.run(120, { attack: true });
    expect(r.count('dodge')).toBe(1);
  });
  it('atacar na esquiva solta o golpe próprio da arma, uma vez; sem ele, o básico', () => {
    for (const [w, id] of [['sword', 'sword.dodge'], ['dagger', 'dagger.dodge'], ['hammer', 'hammer.dodge'], ['bow', 'bow.basic']] as const) {
      const r = new Rig(undefined, 1, undefined, w);
      r.step({ dodgePressed: true }); r.run(60); r.step({ attackPressed: true });
      const acts = () => r.events.flatMap((e) => (e.type === 'actionStart' ? [e.actionId] : []));
      expect(acts()).toEqual([]);
      r.run(1200, { attack: true });
      expect(acts()[0], w).toBe(id);
      expect(acts()[1], w).not.toBe('sword.dodge'); expect(acts().filter((a) => a.endsWith('.dodge')).length).toBeLessThanOrEqual(1);
    }
  });
  it('escapar de um golpe no instante certo fortalece o próximo, um prêmio por esquiva', () => {
    const r = new Rig(), g = r.goblin(60), smash = g.def.attacks[0]?.action, cut = r.world.data.weapons.sword.basicCombo[0];
    if (!smash || !cut) throw new Error('sem golpe');
    g.def.attacks.length = 0;
    const hurt = () => { const hp = g.actor.hp; r.world.applyHit(r.p, g.actor, cut, 0, r.p); return hp - g.actor.hp; };
    const plain = hurt();
    r.run(300); r.step({ dodgePressed: true }); r.run(80);
    r.world.applyHit(g.actor, r.p, smash, 0, g.actor); r.world.applyHit(g.actor, r.p, smash, 0, g.actor); r.step();
    expect(r.events.flatMap((e) => (e.type === 'evade' ? [e.perfect] : []))).toEqual([true, false]);
    expect(hurt() / plain).toBeCloseTo(r.world.data.player.dodgeStrike.perfectDamage, 1);
    expect(hurt()).toBe(plain);
  });
  it('só o último de um grupo para o tempo um pouco mais', () => {
    const r = new Rig(), cut = r.world.data.weapons.sword.basicCombo[0], a = r.goblin(60), b = r.goblin(80);
    if (!cut) throw new Error('sem golpe');
    a.onHurt(); b.onHurt(); r.step();
    for (const e of [a, b]) { e.actor.hp = 1; r.world.applyHit(r.p, e.actor, cut, 0, r.p); r.step(); }
    expect(r.count('finish')).toBe(1);
    expect(b.actor.hitstopMs).toBeGreaterThan(a.actor.hitstopMs);
    const lone = new Rig(), c = lone.goblin(60); c.onHurt(); lone.step(); c.actor.hp = 1; lone.world.applyHit(lone.p, c.actor, cut, 0, lone.p); lone.step();
    expect(lone.count('finish')).toBe(0);
  });
  it('só protege dentro da janela', () => {
    const r = new Rig();
    r.step({ dodgePressed: true });
    expect(r.p.invulnerableMs).toBe(0);
    r.run(100);
    expect(r.p.invulnerableMs).toBeGreaterThan(0);
    r.run(150);
    expect(r.p.invulnerableMs).toBe(0);
  });
});

describe('agilidade das adagas', () => {
  it('esquiva mais vezes e mais longe, e golpeia mais rápido', () => {
    const count = (weapon: WeaponId, type: 'dodge' | 'actionActive') => { const r = new Rig(undefined, 1, undefined, weapon); r.run(4000, type === 'dodge' ? { dodgePressed: true, move: { x: 0, y: 1 } } : { attack: true }); return r.count(type); };
    expect(count('dagger', 'dodge')).toBeGreaterThanOrEqual(count('sword', 'dodge') * 1.3);
    expect(count('dagger', 'actionActive')).toBeGreaterThan(count('sword', 'actionActive') * 1.6);
  });
});

describe('ataque', () => {
  it('causa dano só depois da antecipação e uma vez por golpe', () => {
    const r = new Rig();
    const g = r.goblin(70);
    r.step({ attackPressed: true });
    r.run(80);
    expect(g.actor.hp).toBe(g.actor.maxHp);
    r.run(500);
    // 12 × 60/(60+6) = 10,9 → 11
    expect(g.actor.maxHp - g.actor.hp).toBe(11);
    expect(r.count('hit')).toBe(1);
  });
  it('não acerta quem está atrás nem através de parede', () => {
    const r = new Rig(arena([{ kind: 'rect', x: 1035, y: 900, w: 6, h: 200, blocksProjectiles: true }]));
    const back = r.goblin(-70), wall = r.goblin(70), front = r.goblin(0, 70);
    r.step({ attackPressed: true, aim: front.actor.pos });
    r.run(200);
    expect(front.actor.hp).toBeLessThan(front.actor.maxHp);
    expect(back.actor.hp).toBe(back.actor.maxHp);
    expect(wall.actor.hp).toBe(wall.actor.maxHp);
  });
  it('segurar o botão encadeia os dois cortes', () => {
    const r = new Rig();
    r.run(900, { attack: true });
    const ids = r.events.flatMap((e) => (e.type === 'actionStart' ? [e.actionId] : []));
    expect(ids.slice(0, 3)).toEqual(['sword.basic1', 'sword.basic2', 'sword.basic1']);
  });
  it('comando dado pouco antes do fim da ação não se perde', () => {
    const r = new Rig();
    r.step({ attackPressed: true });
    r.run(270);
    r.step({ skillPressed: 0 });
    r.run(120);
    expect(r.p.action?.def.id).toBe('sword.thrust');
  });
});

describe('habilidades', () => {
  it('Estocada gasta mana, entra em recarga e atinge inimigos em linha', () => {
    const r = new Rig();
    const a = r.goblin(80), b = r.goblin(150);
    r.step({ skillPressed: 0 });
    expect(r.world.mana).toBeCloseTo(48, 0);
    r.run(400);
    expect(a.actor.hp).toBeLessThan(a.actor.maxHp);
    expect(b.actor.hp).toBeLessThan(b.actor.maxHp);
    r.step({ skillPressed: 0 });
    expect(r.events.at(-1)).toMatchObject({ type: 'denied', reason: 'cooldown' });
  });
  it('informa falta de mana e espaço bloqueado', () => {
    const r = new Rig();
    r.world.mana = 1;
    expect(r.step({ skillPressed: 0 })).toContainEqual({ type: 'denied', reason: 'mana', slot: 0 });
    expect(r.step({ skillPressed: 2 })).toContainEqual({ type: 'denied', reason: 'locked', slot: 2 });
  });
});

describe('projétil', () => {
  it('nasce depois da preparação, viaja e só então causa dano', () => {
    const r = new Rig();
    const g = r.goblin(400);
    g.actor.stunned = true; g.actor.state = 'hit'; g.actor.stateDurationMs = 5000;
    r.step({ skillPressed: 1 });
    r.run(180);
    expect(r.world.projectiles.size).toBe(0);
    r.run(100);
    expect(r.world.projectiles.size).toBe(1);
    expect(g.actor.hp).toBe(g.actor.maxHp);
    r.run(600);
    expect(g.actor.hp).toBeLessThan(g.actor.maxHp);
    expect(r.events).toContainEqual(expect.objectContaining({ type: 'projectileEnd', reason: 'hit' }));
  });
  it('para em parede e passa por cima de água', () => {
    const wall = new Rig(arena([{ kind: 'rect', x: 1200, y: 800, w: 3, h: 400, blocksProjectiles: true }]));
    wall.step({ skillPressed: 1 }); wall.run(1500);
    expect(wall.events).toContainEqual(expect.objectContaining({ type: 'projectileEnd', reason: 'wall' }));
    const water = new Rig(arena([{ kind: 'rect', x: 1200, y: 800, w: 100, h: 400, blocksProjectiles: false }]));
    water.step({ skillPressed: 1 }); water.run(1500);
    expect(water.events).toContainEqual(expect.objectContaining({ type: 'projectileEnd', reason: 'range' }));
  });
});

describe('bloqueio e contra-ataque', () => {
  const attacked = (blockAfterMs: number | null, aimLeft = false, weapon?: WeaponId) => {
    const r = new Rig(undefined, 1, undefined, weapon);
    const g = r.goblin(60);
    const aim = { x: aimLeft ? 0 : 3000, y: 1000 };
    for (let t = 0; t < 4000 && !r.count('hit') && !r.count('counter'); t += STEP_MS) {
      const act = g.actor.action;
      const block = blockAfterMs !== null && !!act && act.phase === 'windup' && act.phaseMs >= blockAfterMs;
      r.step({ block: block || (r.p.state === 'blocking' && !!act), aim });
    }
    return { r, g, lost: r.p.maxHp - r.p.hp };
  };
  it('sem escudo reduz 70% do dano de frente; com ele, 90%; e nada pelas costas', () => {
    const open = attacked(null).lost;
    expect(open).toBeGreaterThan(10);
    expect(attacked(100).lost).toBe(Math.max(1, Math.round(open * 0.1)));
    expect(attacked(100, false, 'hammer').lost).toBe(Math.max(1, Math.round(open * 0.3)));
    expect(attacked(100, true).lost).toBe(open);
  });
  it('o escudo segura golpes dos lados e deixa andar; sem ele, não', () => {
    const side = (weapon?: WeaponId) => {
      const r = new Rig(undefined, 1, undefined, weapon), g = r.goblin(0, 60), def = r.world.data.enemies.goblin?.attacks[0]?.action;
      if (!def) throw new Error('sem golpe');
      // De lado (90°) para quem ataca: a mira fica à direita.
      r.run(400, { block: true, aim: { x: 3000, y: r.p.pos.y } });
      r.p.facing = 0; r.p.hp = r.p.maxHp; r.p.invulnerableMs = 0;
      r.world.applyHit(g.actor, r.p, def, -Math.PI / 2, g.actor);
      return r.world.drainEvents().some((e) => e.type === 'hit' && e.blocked);
    };
    expect(side()).toBe(true); expect(side('hammer')).toBe(false);
    const walk = (weapon?: WeaponId) => { const r = new Rig(undefined, 1, undefined, weapon); r.run(1000, { block: true, move: { x: 1, y: 0 } }); expect(r.p.state).toBe('blocking'); return r.p.pos.x - 1000; };
    expect(walk()).toBeGreaterThan(90); expect(walk('hammer')).toBe(0);
  });
  it('no momento certo anula o dano, atordoa e fortalece o próximo golpe', () => {
    const { r, g, lost } = attacked(420);
    expect(lost).toBe(0);
    expect(r.count('counter')).toBe(1);
    expect(g.actor.stunned).toBe(true);
    r.run(100);
    r.step({ attackPressed: true });
    r.run(400);
    expect(r.events).toContainEqual(expect.objectContaining({ type: 'hit', countered: true, amount: 20 }));
  });
  it('bater a tecla de bloqueio repetidamente não mantém a janela armada', () => {
    const r = new Rig();
    r.run(100, { block: true });
    r.run(100);
    r.step({ block: true });
    expect(r.p.state).toBe('blocking');
    expect(r.world.controller.canCounter()).toBe(false);
  });
});

describe('estados', () => {
  it('todos os comandos juntos produzem um único estado válido, sempre', () => {
    const r = new Rig();
    r.goblin(60); r.goblin(-60); r.goblin(0, 70);
    const keys = [0, 1, 2, 3, null] as const;
    for (let i = 0; i < 12000; i++) {
      r.step({
        attack: i % 3 === 0, attackPressed: i % 7 === 0, block: i % 5 < 2, dodgePressed: i % 11 === 0,
        skillPressed: keys[i % 5] ?? null, move: { x: Math.sin(i), y: Math.cos(i / 9) },
      });
      const acting = r.p.state === 'attacking' || r.p.state === 'casting';
      expect(acting).toBe(r.p.action !== null);
      expect(Number.isFinite(r.p.pos.x + r.p.pos.y + r.p.vel.x)).toBe(true);
      if (r.p.state === 'dead') r.world.respawnPlayer();
    }
  });
});

describe('bloqueio segurado e proteção', () => {
  it('atacar com o bloqueio segurado acerta', () => {
    const r = new Rig();
    r.goblin(60);
    r.run(100, { block: true });
    r.step({ block: true, attackPressed: true });
    r.run(300, { block: true });
    expect(r.events.some((e) => e.type === 'hit' && e.targetId !== r.p.id)).toBe(true);
    r.run(300, { block: true });
    expect(r.p.state).toBe('blocking');
  });
  it('lançar o projétil com o bloqueio segurado não desperdiça mana', () => {
    const r = new Rig();
    r.run(100, { block: true });
    r.step({ block: true, skillPressed: 1 });
    r.run(600, { block: true });
    expect(r.count('projectileSpawn')).toBe(1);
  });
  it('apertar o bloqueio durante a preparação ainda cancela o golpe', () => {
    const r = new Rig();
    r.step({ attackPressed: true });
    r.run(20);
    r.step({ block: true });
    expect(r.p.state).toBe('blocking');
    expect(r.count('actionActive')).toBe(0);
  });
  it('esquivar não apaga a proteção que já existia', () => {
    const r = new Rig();
    r.p.invulnerableMs = 1500;
    r.step({ dodgePressed: true });
    r.run(400);
    expect(r.p.invulnerableMs).toBeGreaterThan(1000);
  });
  it('subir de nível depois de morto não devolve vida', () => {
    const r = new Rig();
    const e = r.goblin(400);
    e.actor.hp = 1;
    r.world.xp = r.world.xpToNext - 1;
    r.step({ skillPressed: 1 });
    r.run(400);
    expect(r.count('projectileSpawn')).toBe(1);
    r.p.hp = 0; r.p.state = 'dead'; r.p.action = null;
    r.run(1500);
    expect(r.p.level).toBe(2);
    expect(r.p.hp).toBe(0);
  });
});
