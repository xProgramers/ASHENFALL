import { describe, expect, it } from 'vitest';
import { xpToNext, minutesForLevel } from '../../src/sim/progression/levels';
import { STEP_MS } from '../../src/sim/world/World';
import { angleToDir } from '../../src/shared/math';
import { createGameData } from '../../src/data';
import { Rig, arena } from './helpers';

const area = { id: 'a', enemyId: 'goblin', x: 2200, y: 1000, radius: 200, maxAlive: 3, respawnMs: 2000 };

describe('inimigo', () => {
  it('patrulha dentro da área enquanto não percebe o jogador', () => {
    const r = new Rig(arena([], { spawnAreas: [area] }));
    const start = [...r.world.enemies.values()].map((e) => ({ ...e.actor.pos }));
    let moved = 0;
    for (let i = 0; i < 1200; i++) {
      r.step();
      [...r.world.enemies.values()].forEach((e, k) => {
        expect(e.mode).toBe('patrol');
        expect(Math.hypot(e.actor.pos.x - area.x, e.actor.pos.y - area.y)).toBeLessThan(area.radius + 40);
        moved = Math.max(moved, Math.hypot(e.actor.pos.x - (start[k]?.x ?? 0), e.actor.pos.y - (start[k]?.y ?? 0)));
      });
    }
    expect(moved).toBeGreaterThan(40);
  });
  it('não enxerga através de parede', () => {
    const r = new Rig(arena([{ kind: 'rect', x: 1100, y: 600, w: 20, h: 800, blocksProjectiles: true }]));
    const g = r.goblin(200);
    r.run(500);
    expect(g.mode).toBe('patrol');
  });
  it('persegue, avisa por pelo menos 450 ms e só então fere', () => {
    const r = new Rig();
    r.goblin(300);
    let started = 0, hitAt = 0;
    for (let t = 0; t < 8000 && !hitAt; t += STEP_MS) for (const e of r.step()) {
      if (e.type === 'actionStart') started = t;
      if (e.type === 'hit') hitAt = t;
    }
    expect(r.count('alert')).toBe(1);
    expect(hitAt - started).toBeGreaterThanOrEqual(450);
  });
  it('sair de lado durante o aviso evita o golpe', () => {
    const r = new Rig();
    const g = r.goblin(65);
    let t = 0;
    while (!(g.actor.action && g.actor.action.phaseMs > 330) && t++ < 600) r.step();
    r.step({ dodgePressed: true, move: { x: -0.3, y: 1 } });
    r.run(500);
    expect(r.count('hit')).toBe(0);
  });
  it('no máximo dois atacam ao mesmo tempo', () => {
    const r = new Rig();
    for (let i = 0; i < 6; i++) r.goblin(Math.cos(i) * 150, Math.sin(i) * 150);
    for (let i = 0; i < 900; i++) {
      r.step(); r.p.hp = r.p.maxHp;
      expect([...r.world.enemies.values()].filter((e) => e.actor.action).length).toBeLessThanOrEqual(2);
    }
  });
  it('contorna um obstáculo para alcançar o jogador', () => {
    const r = new Rig(arena([{ kind: 'circle', x: 1150, y: 1000, r: 50, blocksProjectiles: false }]));
    const g = r.goblin(300);
    r.run(4000);
    expect(Math.hypot(g.actor.pos.x - r.p.pos.x, g.actor.pos.y - r.p.pos.y)).toBeLessThan(120);
  });
  it('volta para casa quando perde o alvo', () => {
    const r = new Rig(arena([], { spawnAreas: [{ ...area, x: 1700, maxAlive: 1 }] }));
    const g = [...r.world.enemies.values()][0];
    if (!g) throw new Error('sem inimigo');
    g.onHurt();
    r.run(600);
    expect(g.mode).toBe('chase');
    r.p.pos = { x: 100, y: 2900 };
    r.run(20000);
    expect(g.mode).toBe('patrol');
    expect(Math.hypot(g.actor.pos.x - 1700, g.actor.pos.y - 1000)).toBeLessThan(260);
  });
});

describe('ciclo de vida', () => {
  it('morre, some e reaparece sem passar do limite', () => {
    const r = new Rig(arena([], { spawnAreas: [area] }));
    expect(r.world.enemies.size).toBe(3);
    const g = [...r.world.enemies.values()][0];
    if (!g) throw new Error('sem inimigo');
    g.actor.hp = 1;
    r.p.pos = { x: g.actor.pos.x - 60, y: g.actor.pos.y };
    r.step({ attackPressed: true, aim: g.actor.pos }); r.run(300, { aim: g.actor.pos });
    expect(g.actor.state).toBe('dead');
    expect(r.world.kills).toBe(1);
    expect(r.world.xp).toBe(11);
    r.p.pos = { x: 200, y: 2800 };
    let max = 0;
    for (let i = 0; i < 600; i++) { r.step(); max = Math.max(max, [...r.world.enemies.values()].filter((e) => e.actor.state !== 'dead').length); }
    expect(max).toBe(3);
    expect(r.world.enemies.has(g.actor.id)).toBe(false);
  });
  it('o grupo só volta depois da última morte, junto, e longe da vista do jogador', () => {
    const r = new Rig(arena([], { spawnAreas: [{ ...area, respawnMs: 5000 }] })), alive = () => [...r.world.enemies.values()].filter((e) => e.actor.state !== 'dead').length;
    const slay = () => {
      const g = [...r.world.enemies.values()].find((e) => e.actor.state !== 'dead');
      if (!g) throw new Error('sem inimigo');
      g.actor.hp = 1; r.p.hp = r.p.maxHp; r.p.pos = { x: g.actor.pos.x - 60, y: g.actor.pos.y };
      for (let i = 0; i < 90 && g.actor.state !== 'dead'; i++) { r.p.hp = r.p.maxHp; r.step({ attackPressed: i % 30 === 0, aim: g.actor.pos }); }
      expect(g.actor.state).toBe('dead');
      r.p.pos = { x: 200, y: 2800 };
    };
    slay(); r.run(4000); slay(); r.run(4000);
    // Oito segundos depois da primeira morte, mas só quatro depois da segunda.
    expect(alive()).toBe(1);
    slay();
    r.p.pos = { x: area.x - area.radius - 1100, y: area.y }; r.run(12000);
    expect(alive()).toBe(0);
    r.p.pos = { x: 200, y: 2800 }; r.run(700);
    expect(alive()).toBe(3);
  });
  it('não faz surgir inimigo ao lado do jogador', () => {
    const r = new Rig(arena([], { spawnAreas: [{ ...area, x: 1100, radius: 100 }] }));
    r.run(3000);
    expect(r.world.enemies.size).toBe(0);
  });
  it('morrer com projétil no ar e renascer não causa dano fantasma', () => {
    const r = new Rig();
    r.step({ skillPressed: 1, aim: { x: 0, y: 1000 } }); r.run(260);
    r.goblin(60);
    expect(r.world.projectiles.size).toBe(1);
    r.p.hp = 1;
    for (let i = 0; i < 1200 && r.p.state !== 'dead'; i++) r.step({ aim: { x: 0, y: 0 } });
    expect(r.p.state).toBe('dead');
    r.world.respawnPlayer();
    expect(r.world.projectiles.size).toBe(0);
    r.run(1400);
    expect(r.p.hp).toBe(r.p.maxHp);
  });
  it('mesma semente e mesmos comandos dão exatamente o mesmo resultado', () => {
    const play = () => {
      const r = new Rig(arena([], { spawnAreas: [area] }), 42);
      for (let i = 0; i < 3000; i++) r.step({ move: { x: 1, y: Math.sin(i / 40) }, attack: i % 100 < 50 });
      return JSON.stringify([r.p.pos, r.p.hp, r.world.xp, [...r.world.enemies.values()].map((e) => e.actor.pos)]);
    };
    expect(play()).toBe(play());
  });
});

describe('progressão', () => {
  it('a curva soma cerca de 40 h e sempre cresce', () => {
    let total = 0;
    for (let l = 1; l < 100; l++) {
      total += minutesForLevel(l);
      if (l < 99) expect(xpToNext(l + 1)).toBeGreaterThan(xpToNext(l));
    }
    expect(total / 60).toBeCloseTo(40, 0);
    expect(xpToNext(100)).toBe(Infinity);
  });
  it('sobe de nível sem perder o XP que sobra', () => {
    const r = new Rig();
    r.world.xp = r.world.xpToNext - 1;
    const g = r.goblin(60); g.actor.hp = 1;
    r.step({ attackPressed: true }); r.run(300);
    expect(r.p.level).toBe(2);
    expect(r.world.xp).toBe(10);
  });
});

describe('dados', () => {
  it('ajustar uma cópia não altera as outras', () => {
    const a = createGameData(); a.player.runSpeed = 1;
    expect(createGameData().player.runSpeed).toBe(245);
  });
  it('ângulos viram as direções certas', () => {
    expect([0, 90, 180, -90, 45, 135, -45, -135].map((d) => angleToDir((d * Math.PI) / 180)))
      .toEqual(['E', 'S', 'W', 'N', 'SE', 'SW', 'NE', 'NW']);
  });
});
