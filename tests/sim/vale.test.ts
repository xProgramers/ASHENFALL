import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import { DOCUMENTS } from '../../src/data/world/documents';
import { SPOTS, TRAILS } from '../../src/data/world/finds';
import { familyOf, QUESTS, type Objective, type QuestDef } from '../../src/data/world/quests';
import { parseMap } from '../../src/game/world/loadMap';
import { dist } from '../../src/shared/math';
import type { Place } from '../../src/shared/types';
import { xpToNext } from '../../src/sim/progression/levels';
import { scaleEnemy } from '../../src/sim/progression/scaling';
import { QuestLog } from '../../src/sim/quests/QuestLog';
import { Rig } from './helpers';
import { NO_COMMAND } from '../../src/sim/types';
import { World } from '../../src/sim/world/World';

const ID = 'greenfall-01', PERTO = 1600;
const mapa = () => parseMap(JSON.parse(readFileSync(`public/assets/world/${ID}.tmj`, 'utf8')));
const m = mapa(), dados = createGameData();
/** Na ordem em que são feitas. */
const historia = ['q-slimes', 'q-orchard', 'q-mill', 'q-goblins', 'q-trail', 'q-quarry', 'q-iron', 'q-spring', 'q-hold', 'q-casco', 'q-arrows', 'q-tower', 'q-grukk'];
const doVale = Object.values(QUESTS).filter((q) => q.where.map === ID);
const lugar = (q: QuestDef): Place => { const p = m.places.find((l) => l.id === q.where.place); if (!p) throw new Error(`${q.id}: sem lugar`); return p; };
/** Áreas com o alvo perto do lugar. Elite só conta quando é ele o alvo. */
const areas = (q: QuestDef, alvo: string) => m.spawnAreas.filter((a) => { const e = dados.enemies[a.enemyId]; return !!e && familyOf(alvo, e) && (e.rank === 'normal' || e.id === alvo) && dist(a, lugar(q)) <= PERTO; });

describe('missões do Vale de Greenfall', () => {
  it('são as da história, na ordem dos níveis, com uma escolha entre duas, e dois contratos', () => {
    expect(doVale.filter((q) => !q.repeat && q.id !== 'q-food').map((q) => q.id)).toEqual(historia);
    expect([QUESTS['q-food']?.rival, QUESTS['q-arrows']?.rival]).toEqual(['q-arrows', 'q-food']);
    expect(doVale.filter((q) => q.repeat).map((q) => q.id).sort()).toEqual(['c-goblins', 'c-slimes']);
    const niveis = historia.map((id) => QUESTS[id]?.level ?? 0);
    expect(niveis).toEqual([...niveis].sort((a, b) => a - b));
  });

  it.each(doVale.map((q) => [q.id, q] as const))('%s: lugar, morador, papel e inimigo existem no vale', (_, q) => {
    const l = lugar(q);
    for (const n of [q.giver, q.receiver ?? q.giver]) expect(m.npcs.some((x) => x.id === n), n).toBe(true);
    for (const o of q.objectives) {
      if (o.kind === 'kill') expect(areas(q, o.target).reduce((n, a) => n + a.maxAlive, 0), o.target).toBeGreaterThanOrEqual(o.count);
      else if (o.kind === 'read') { const d = m.documents.find((x) => x.id === o.document); expect(d, o.document).toBeDefined(); if (d && !q.objectives.some((x) => x.kind === 'trail')) expect(dist(d, l)).toBeLessThanOrEqual(l.radius); }
      else if (o.kind === 'visit') expect(m.places.some((x) => x.id === o.place)).toBe(true);
      else if (o.kind === 'use' || o.kind === 'hold') { const s = SPOTS[o.spot]; expect(s?.map).toBe(ID); if (s) expect(dist(s, l), o.spot).toBeLessThanOrEqual(l.radius); }
      else if (o.kind === 'trail') { const t = TRAILS[o.trail], fim = t?.points.at(-1); expect(t?.points.length).toBe(o.count); expect(fim && m.documents.some((d) => dist(d, fim) < 300)).toBe(true); }
      else expect(m.npcs.some((x) => x.id === o.npc)).toBe(true);
    }
    if (!q.repeat) expect(q.objectives.some((o) => o.kind !== 'kill')).toBe(true);
  });

  it('falas e papéis são curtos, e cada papel serve a uma missão', () => {
    for (const q of doVale) for (const t of [q.offer, q.during, q.done]) expect(t.length, `${q.id}: ${t}`).toBeLessThanOrEqual(220);
    for (const d of m.documents) {
      expect(DOCUMENTS[d.id]?.text.length, d.id).toBeLessThanOrEqual(3);
      expect(doVale.some((q) => q.objectives.some((o) => o.kind === 'read' && o.document === d.id)), d.id).toBe(true);
    }
  });

  it.each([['as flechas', historia], ['a comida', historia.map((id) => (id === 'q-arrows' ? 'q-food' : id))]])('todas se concluem em ordem, escolhendo %s, com o que está no mapa', (_, ordem) => {
    const golpe = dados.weapons.sword.basicCombo[0];
    if (!golpe) throw new Error('sem golpe');
    let w = new World({ map: mapa(), data: dados, seed: 3 });
    const ir = (p: { x: number; y: number }) => { const j = w.player; j.pos = { x: p.x, y: p.y }; j.prev = { ...j.pos }; j.maxHp = j.hp = 1e6; };
    const falar = (id: string) => { const n = w.map.npcs.find((x) => x.id === id); if (!n) throw new Error(`sem ${id}`); ir({ x: n.x, y: n.y + 40 }); expect(w.nearby).toMatchObject({ kind: 'npc', spot: { id } }); };
    for (const id of ordem) {
      const def = QUESTS[id];
      if (!def) throw new Error(`sem ${id}`);
      // Entre uma missão e outra o jogo é salvo e reaberto: os comuns já voltaram.
      w = new World({ map: mapa(), data: dados, seed: 3, hero: w.snapshot() });
      const q = w.quests;
      falar(def.giver);
      expect(q.of(def.giver).some((x) => x.quest.id === id && x.stage === 'open'), id).toBe(true);
      expect(w.acceptQuest(id), id).toBe(true);
      // Quem espera para o duelo acabou de voltar ao lugar dele.
      if (def.duel) for (let i = 0; i < 240; i++) w.step({ ...NO_COMMAND, aim: w.player.pos });
      const l = lugar(def);
      def.objectives.forEach((o: Objective, i) => {
        if (o.kind === 'kill') while ((q.active.get(id)?.[i] ?? 0) < o.count) {
          const alvo = [...w.enemies.values()].filter((e) => e.actor.state !== 'dead' && familyOf(o.target, e.def) && dist(e.actor.pos, l) <= PERTO + 200).sort((a, b) => dist(a.actor.pos, l) - dist(b.actor.pos, l))[0];
          if (!alvo) throw new Error(`${id}: faltou ${o.target}`);
          alvo.actor.hp = 1; w.applyHit(w.player, alvo.actor, golpe, 0, null);
        } else if (o.kind === 'read') {
          const d = w.map.documents.find((x) => x.id === o.document);
          if (!d) throw new Error(`sem ${o.document}`);
          ir(d);
          expect(w.collision.overlaps(w.player.pos, w.player.radius), d.id).toBe(false);
          expect(w.nearby).toMatchObject({ kind: 'document', spot: { id: d.id } });
          expect(w.read(d.id)).toBe(true);
        } else if (o.kind === 'trail') for (const p of TRAILS[o.trail]?.points ?? []) { ir(p); w.step({ ...NO_COMMAND, aim: p }); }
        else if (o.kind === 'use') { const s = SPOTS[o.spot]!; ir({ x: s.x, y: s.y + 45 }); expect(w.nearby).toMatchObject({ kind: 'spot', spot: { id: o.spot } }); expect(w.errands.use(o.spot)).toBe(true); }
        else if (o.kind === 'deliver') { expect(w.errands.carrying).toBe(true); const n = w.map.npcs.find((x) => x.id === o.npc)!; ir({ x: n.x, y: n.y + 50 }); w.step({ ...NO_COMMAND, aim: n }); }
        else if (o.kind === 'hold') {
          const s = SPOTS[o.spot]!; ir({ x: s.x, y: s.y + 45 }); w.errands.use(o.spot);
          for (let t = 0; t < 6000 && w.errands.hold; t++) { w.step({ ...NO_COMMAND, aim: s }); for (const f of w.errands.hold?.foes ?? []) { const e = w.enemies.get(f); if (e && e.actor.state !== 'dead') { e.actor.hp = 1; w.applyHit(w.player, e.actor, golpe, 0, null); } } }
        } else { ir(l); w.step({ ...NO_COMMAND, aim: { x: l.x, y: l.y } }); }
      });
      expect(q.stage(def), id).toBe('ready');
      falar(def.receiver ?? def.giver);
      expect(w.finishQuest(id)?.item, id).toBeTruthy();
    }
    expect([...w.quests.done]).toEqual(ordem);
  });

  it('só com a caça das missões o vale termina perto do 11, e com metade a mais, abaixo do 14', () => {
    const fim = (folga: number) => {
      let nivel = 1, xp = 0;
      for (const id of historia) {
        const q = QUESTS[id];
        if (!q) throw new Error(`sem ${id}`);
        const mortos: Record<string, number> = {};
        let caca = 0;
        for (const o of [...q.objectives].reverse()) {
          if (o.kind !== 'kill') continue;
          // Um alvo mais específico já abatido conta também para a família.
          const ja = Object.entries(mortos).reduce((n, [k, v]) => n + (dados.enemies[k]?.family === o.target ? v : 0), 0), a = areas(q, o.target), vivos = a.reduce((n, x) => n + x.maxAlive, 0);
          const media = a.reduce((n, x) => n + scaleEnemy(dados.enemies[x.enemyId]!, ((x.levels?.min ?? 1) + (x.levels?.max ?? 1)) / 2, dados.player).xp * x.maxAlive, 0) / vivos;
          caca += media * Math.max(0, o.count - ja); mortos[o.target] = o.count;
        }
        const premio = Math.round(xpToNext(q.level) * q.reward.xp);
        // Quem aceita a missão está perto do nível indicado.
        if (folga === 1) expect(Math.abs(nivel + xp / xpToNext(nivel) - q.level), id).toBeLessThanOrEqual(2);
        xp += caca * folga + premio;
        while (xp >= xpToNext(nivel)) { xp -= xpToNext(nivel); nivel++; }
        if (process.env.CONTA) process.stderr.write(`${folga} ${id} caça ${Math.round(caca * folga)} prêmio ${premio} nível ${(nivel + xp / xpToNext(nivel)).toFixed(1)}\n`);
      }
      return nivel + xp / xpToNext(nivel);
    };
    expect(fim(1)).toBeGreaterThanOrEqual(10); expect(fim(1)).toBeLessThan(11.5);
    expect(fim(1.5)).toBeGreaterThan(11); expect(fim(1.5)).toBeLessThan(14);
  });
});

describe('saves de antes da história do vale', () => {
  const abrir = (active: Record<string, number[]>, done: string[], lidos: string[] = []) => new QuestLog({ active, done }, () => undefined, (o) => o.kind === 'read' && lidos.includes(o.document));

  it('as duas missões antigas concluídas abrem as novas, e as do norte continuam abertas', () => {
    const q = abrir({}, ['q-slimes', 'q-goblins']), etapa = (id: string) => { const d = QUESTS[id]; if (!d) throw new Error(id); return q.stage(d); };
    expect(historia.map(etapa)).toEqual(['done', 'open', 'open', 'done', 'locked', 'open', 'locked', 'locked', 'locked', 'locked', 'locked', 'locked', 'locked']);
    expect([etapa('q-boars'), etapa('q-bandits'), etapa('c-goblins')]).toEqual(['open', 'open', 'open']);
  });

  it('“Água turva” pela metade ganha o objetivo novo, já cumprido para quem leu o marco', () => {
    expect(abrir({ 'q-slimes': [4] }, []).active.get('q-slimes')).toEqual([4, 0]);
    expect(abrir({ 'q-slimes': [6] }, [], ['d-marco']).active.get('q-slimes')).toEqual([6, 1]);
  });
});

describe('a virada de Grukk', () => {
  it('ele para e respira antes do próximo golpe, e abre com a cabeçada', () => {
    const r = new Rig(), def = r.world.data.enemies['goblin-captain']; if (!def) throw new Error('sem Grukk');
    const g = r.world.spawnEnemy(def, { x: r.p.pos.x + 150, y: r.p.pos.y }); g.onHurt(); r.step();
    g.actor.hp = g.actor.maxHp * 0.49; r.events = []; r.step();
    expect(r.count('phase')).toBe(1);
    r.p.hp = r.p.maxHp; r.run(700);
    expect(r.count('actionStart')).toBe(0);
    r.run(500);
    expect(r.events.find((e) => e.type === 'actionStart')).toMatchObject({ actionId: 'goblin.charge' });
  });
});
