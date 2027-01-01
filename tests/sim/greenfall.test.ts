import { goal } from '../../src/sim/quests/QuestLog';
import { describe, expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import type { EnemyAttack } from '../../src/data/schema';
import { QUESTS } from '../../src/data/world/quests';
import type { Obstacle } from '../../src/shared/types';
import { angleTo, dist } from '../../src/shared/math';
import { priceOf } from '../../src/sim/items/shop';
import { rollItem } from '../../src/sim/items/item';
import { newHero } from '../../src/sim/progression/hero';
import { World } from '../../src/sim/world/World';
import { arena, Rig } from './helpers';

const foe = (r: Rig, id: string, dx: number, dy = 0) => {
  const def = r.world.data.enemies[id];
  if (!def) throw new Error(`sem ${id}`);
  return r.world.spawnEnemy(def, { x: r.p.pos.x + dx, y: r.p.pos.y + dy });
};
const only = (r: Rig, id: string, attack: string, dx: number) => {
  const def = r.world.data.enemies[id];
  if (!def) throw new Error(`sem ${id}`);
  const pick = def.attacks.find((k) => k.action.id === attack) as EnemyAttack;
  return r.world.spawnEnemy({ ...def, attacks: [pick] }, { x: r.p.pos.x + dx, y: r.p.pos.y });
};
const wall = (x: number, y: number, w: number, h: number): Obstacle => ({ kind: 'rect', x, y, w, h, blocksProjectiles: true });
const immortal = (r: Rig) => { r.p.maxHp = 1e6; r.p.hp = 1e6; };

describe('comportamento dos inimigos', () => {
  it('arqueiro mantém distância, foge de perto e atira', () => {
    const r = new Rig(); immortal(r);
    const a = foe(r, 'bandit-archer', 120);
    r.run(1600);
    expect(dist(a.actor.pos, r.p.pos)).toBeGreaterThan(160);
    r.run(6000);
    expect(r.count('projectileSpawn')).toBeGreaterThan(1);
    expect(r.events.some((e) => e.type === 'hit' && e.targetId === r.p.id)).toBe(true);
  });

  it('javali que bate na parede fica tonto', () => {
    // O jogador sai da frente e a parede está logo atrás.
    const r = new Rig(arena([wall(760, 800, 60, 400)])); immortal(r);
    const b = only(r, 'boar', 'boar.charge', 260);
    while (b.actor.action?.phase !== 'active') r.step();
    r.p.pos = { x: 1000, y: 1300 };
    r.run(1200);
    expect(r.count('crash')).toBe(1);
    expect(b.actor.state).toBe('hit'); expect(b.actor.stunned).toBe(true);
  });

  it('escudo segura golpe de frente, mas não pelas costas', () => {
    const cut = (behind: boolean) => {
      const r = new Rig(); immortal(r);
      const s = foe(r, 'bandit-shield', 80);
      while (s.actor.state !== 'blocking' && s.actor.state !== 'moving') r.step();
      if (behind) s.actor.facing += Math.PI;
      const hp = s.actor.hp, a = r.world.data.weapons.sword.basicCombo[0];
      if (!a) throw new Error('sem golpe');
      r.world.applyHit(r.p, s.actor, a, angleTo(r.p.pos, s.actor.pos), r.p);
      return hp - s.actor.hp;
    };
    expect(cut(false)).toBeLessThan(cut(true) * 0.65);
  });

  it('elite não é interrompido por golpe leve; inimigo comum é', () => {
    const r = new Rig(), a = r.world.data.weapons.sword.basicCombo[0], elite = foe(r, 'goblin-captain', 200), weak = foe(r, 'goblin', -200);
    if (!a) throw new Error('sem golpe');
    for (const e of [elite, weak]) r.world.applyHit(r.p, e.actor, a, 0, null);
    expect(elite.actor.state).not.toBe('hit'); expect(weak.actor.state).toBe('hit');
  });

  it('chamados respeitam o limite, não rendem nada e somem com quem chamou', () => {
    const r = new Rig(); immortal(r);
    const c = only(r, 'goblin-captain', 'goblin.call', 200);
    r.run(60000);
    const allies = [...r.world.enemies.values()].filter((e) => e.summoner === c.actor.id);
    expect(allies.length).toBeGreaterThan(1); expect(allies.length).toBeLessThanOrEqual(3);
    const kills = r.world.kills, hit = r.world.data.weapons.sword.basicCombo[0];
    if (!hit) throw new Error('sem golpe');
    c.actor.hp = 1;
    r.world.applyHit(r.p, c.actor, hit, 0, null);
    expect(r.world.kills).toBe(kills + 1);
    expect(allies.every((e) => e.actor.state === 'dead')).toBe(true);
    r.run(3000);
    expect(r.world.enemies.size).toBe(0);
  });

  it('visco deixa o jogador lento por um tempo', () => {
    const r = new Rig(); immortal(r);
    only(r, 'slime-spitter', 'slime.spit', 220);
    while (!r.p.slow) r.step();
    expect(r.p.slow.scale).toBeLessThan(1);
    for (const e of r.world.enemies.values()) r.world.enemies.delete(e.actor.id);
    r.run(1700);
    expect(r.p.slow).toBeNull();
  });
});

describe.each(['aldric', 'morvana'])('chefe %s', (boss) => {
  it('três fases, cada uma com a fala e o golpe de abertura', () => {
    const r = new Rig(); immortal(r);
    const b = foe(r, boss, 220);
    r.run(1500);
    expect(b.phase).toBe(0);
    for (const [i, p] of (b.def.phases ?? []).entries()) {
      b.actor.hp = b.actor.maxHp * p.below - 1;
      r.events = [];
      r.run(5000);
      expect(b.phase).toBe(i + 1);
      expect(r.events.filter((e) => e.type === 'phase')).toEqual([{ type: 'phase', actorId: b.actor.id, phase: i + 1, say: p.say }]);
      expect(r.events.find((e) => e.type === 'actionStart' && e.actorId === b.actor.id && e.actionId === p.opening), p.opening).toBeDefined();
    }
    expect(b.phase).toBe(2);
  });

  it('todo golpe dá tempo de reagir', () => {
    const e = createGameData().enemies[boss];
    for (const { action: a } of e?.attacks ?? []) expect(a.windupMs, a.id).toBeGreaterThanOrEqual(600);
  });

  it('se o jogador morre, volta para o lugar e se refaz por completo', () => {
    const r = new Rig(), b = foe(r, boss, 200);
    r.run(500);
    b.actor.hp = b.actor.maxHp * 0.2;
    r.run(300);
    r.p.hp = 0; r.p.state = 'dead';
    r.world.respawnPlayer();
    r.p.pos = { x: 2800, y: 2800 };
    r.run(20000);
    expect(b.actor.hp).toBe(b.actor.maxHp); expect(b.phase).toBe(0);
  });
});

describe('missões', () => {
  const kill = (r: Rig, id: string) => {
    const e = foe(r, id, 300), hit = r.world.data.weapons.sword.basicCombo[0];
    if (!hit) throw new Error('sem golpe');
    e.actor.hp = 1;
    r.world.applyHit(r.p, e.actor, hit, 0, null);
  };

  it('da oferta à recompensa, e a seguinte se abre', () => {
    const r = new Rig(), w = r.world, q = w.quests;
    expect(q.of('maeve').map((x) => x.quest.id)).toEqual(['q-slimes']);
    kill(r, 'slime');
    expect(q.accept('q-goblins')).toBe(false);
    expect(q.accept('q-slimes')).toBe(true); expect(q.accept('q-slimes')).toBe(false);
    expect(w.finishQuest('q-slimes')).toBeNull();
    kill(r, 'goblin');
    for (let i = 0; i < 3; i++) { kill(r, 'slime'); kill(r, 'slime-spitter'); }
    expect(q.active.get('q-slimes')).toEqual([6, 0]);
    expect(w.read('d-marco')).toBe(true);
    expect(q.of('maeve')[0]?.stage).toBe('ready');
    const coins = w.inventory.coins, bag = w.inventory.bag.length, done = w.finishQuest('q-slimes');
    expect(done?.item?.base).toBeDefined();
    expect(w.inventory.coins).toBe(coins + (QUESTS['q-slimes']?.reward.coins ?? 0)); expect(w.inventory.bag.length).toBe(bag + 1);
    expect(q.of('maeve').map((x) => x.quest.id)).toEqual(['q-goblins']);
    expect(w.finishQuest('q-slimes')).toBeNull();
  });

  it('papel lido antes de aceitar já conta', () => {
    const r = new Rig(), q = r.world.quests;
    q.done.add('q-slimes');
    r.world.read('d-goblin');
    q.accept('q-goblins');
    expect(q.active.get('q-goblins')).toEqual([0, 1]);
  });

  it('com a mochila cheia, a recompensa espera', () => {
    const r = new Rig(), w = r.world;
    w.quests.accept('q-slimes');
    for (let i = 0; i < 6; i++) kill(r, 'slime');
    w.read('d-marco');
    while (!w.inventory.full) w.inventory.add(rollItem(w.rng, w.inventory.newUid(), 'ring', 1, 'common'));
    expect(w.finishQuest('q-slimes')).toBeNull();
    expect(w.quests.active.has('q-slimes')).toBe(true);
    const uid = w.inventory.bag[0]?.uid;
    if (uid === undefined) throw new Error('mochila vazia');
    w.sellItem(uid);
    expect(w.finishQuest('q-slimes')).not.toBeNull();
  });

  it('contrato pode ser aceito de novo', () => {
    const r = new Rig(), q = r.world.quests;
    q.done.add('q-goblins');
    for (let n = 0; n < 2; n++) {
      expect(q.accept('c-goblins')).toBe(true);
      for (let i = 0; i < 12; i++) kill(r, 'goblin');
      expect(r.world.finishQuest('c-goblins')).not.toBeNull();
    }
  });

  it('a corrente principal inteira é possível, do começo ao chefe', () => {
    const r = new Rig(), w = r.world, q = w.quests, main = Object.values(QUESTS).filter((x) => !x.repeat && x.id !== 'q-food');
    for (let round = 0; round < 20 && q.done.size < main.length; round++) for (const x of main) {
      if (!q.accept(x.id)) continue;
      for (const o of x.objectives) if (o.kind === 'kill') q.onKill({ id: o.target, family: o.target }); else if (o.kind === 'read') w.read(o.document); else if (o.kind === 'visit') q.onVisit(o.place); else if (o.kind === 'use') q.onUse(o.spot); else if (o.kind === 'deliver') q.onDeliver(o.npc); else if (o.kind === 'talk') q.onTalk(o.npc);
      const n = q.active.get(x.id);
      x.objectives.forEach((o, i) => { if (n) n[i] = goal(o); });
      expect(w.finishQuest(x.id), x.id).not.toBeNull();
    }
    expect([...q.done].sort()).toEqual(main.map((x) => x.id).sort());
  });
});

describe('ferreiro e boticária', () => {
  it('vende só a quem pode pagar, e a peça sai da vitrine', () => {
    const w = new Rig().world, item = w.stock.items[0];
    if (!item) throw new Error('vitrine vazia');
    w.inventory.coins = priceOf(item) - 1;
    expect(w.buyItem(item.uid)).toBe(false);
    w.inventory.coins++;
    expect(w.buyItem(item.uid)).toBe(true);
    expect(w.inventory.coins).toBe(0); expect(w.stock.items.includes(item)).toBe(false); expect(w.inventory.bag.some((i) => i.uid === item.uid)).toBe(true);
  });

  it('comprar e desmontar nunca dá lucro', () => {
    const w = new Rig().world;
    for (const i of [...w.stock.items]) {
      const start = w.inventory.coins = 1e6;
      w.buyItem(i.uid); w.sellItem(i.uid);
      expect(w.inventory.coins).toBeLessThan(start);
    }
  });

  it('a vitrine se mantém ao salvar e muda com o tempo', () => {
    const r = new Rig(), w = r.world, first = w.stock.items.map((i) => i.uid), again = new World({ map: arena(), data: createGameData(), seed: 9, hero: w.snapshot() });
    expect(again.stock.items.map((i) => i.uid)).toEqual(first);
    again.hero.clock = again.stock.until;
    expect(again.stock.items.map((i) => i.uid)).not.toEqual(first);
  });

  it('poções e materiais', () => {
    const inv = new Rig(), w = inv.world;
    w.inventory.coins = 0;
    expect(w.buyStack('potion-health')).toBe(false); expect(w.buyStack('leather')).toBe(false);
    w.inventory.addStack('wolf-pelt', 3);
    expect(w.sellStack('wolf-pelt', 10)).toBe(21); expect(w.inventory.coins).toBe(21); expect(w.inventory.stacks['wolf-pelt'] ?? 0).toBe(0);
  });
});

describe('de um mapa a outro', () => {
  const door = { id: 'norte', x: 900, y: 0, w: 200, h: 60, to: 'greenfall-02', door: 'sul', exit: { x: 1000, y: 200 } };

  it('a passagem avisa uma vez e congela o mundo; do outro lado, sai na porta certa', () => {
    const r = new Rig(arena([], { portals: [door] }));
    r.p.pos = { x: 1000, y: 40 };
    r.step(); r.run(200);
    expect(r.events.filter((e) => e.type === 'portal')).toEqual([{ type: 'portal', to: 'greenfall-02', door: 'sul' }]);
    const hero = { ...r.world.snapshot(), pos: null, door: 'norte' };
    expect(new World({ map: arena([], { portals: [door] }), data: createGameData(), seed: 1, hero }).player.pos).toEqual(door.exit);
  });

  it('chefe derrotado continua derrotado ao voltar, até a hora certa', () => {
    const area = { id: 'covil', x: 2400, y: 2400, radius: 60, enemyId: 'aldric', level: 1, maxAlive: 1, respawnMs: 600000 }, map = arena([], { spawnAreas: [area] });
    const r = new Rig(map), b = [...r.world.enemies.values()][0], hit = r.world.data.weapons.sword.basicCombo[0];
    if (!b || !hit) throw new Error('sem chefe');
    b.actor.hp = 1; r.world.applyHit(r.p, b.actor, hit, 0, null);
    const back = (after: number) => { const hero = { ...r.world.snapshot(), pos: null }; hero.clock += after; return new World({ map, data: createGameData(), seed: 2, hero }).enemies.size; };
    expect(back(0)).toBe(0); expect(back(599000)).toBe(0); expect(back(601000)).toBe(1);
  });

  it('lugar novo é descoberto uma única vez', () => {
    const r = new Rig(arena([], { places: [{ id: 'poco', name: 'Poço', x: 1000, y: 1000, radius: 100 }] }));
    r.step();
    r.p.pos = { x: 2000, y: 1000 }; r.step(); r.p.pos = { x: 1000, y: 1000 }; r.step();
    expect(r.events.filter((e) => e.type === 'place').map((e) => e.type === 'place' && e.first)).toEqual([true, false]);
    expect(r.world.snapshot().places).toEqual(['teste/poco']);
  });

  it('morador e papel ao alcance; papel some depois de lido; morador não é atravessado', () => {
    const r = new Rig(arena([], { npcs: [{ id: 'bram', x: 1070, y: 1000, facing: 0 }], documents: [{ id: 'd-marco', x: 950, y: 1000 }] })), w = r.world;
    expect(w.nearby?.spot.id).toBe('d-marco');
    expect(w.read('d-marco')).toBe(true); expect(w.read('d-marco')).toBe(false);
    expect(w.nearby).toMatchObject({ kind: 'npc', spot: { id: 'bram' } });
    r.run(1500, { move: { x: 1, y: 0 } });
    expect(r.p.pos.x).toBeLessThan(1070 - 18);
  });
});

it('personagem novo começa no vale, sem missões', () => expect(newHero('sword')).toMatchObject({ map: 'greenfall-01', quests: { active: {}, done: [] }, documents: [] }));
