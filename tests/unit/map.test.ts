import { SPOTS, TRAILS } from '../../src/data/world/finds';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import type { MapDef, MapIndex, Obstacle, Vec2 } from '../../src/shared/types';
import { parseMap } from '../../src/game/world/loadMap';
import { createGameData } from '../../src/data';
import { DOCUMENTS } from '../../src/data/world/documents';
import { MAPS, type MapId } from '../../src/data/world/maps';
import { NPCS } from '../../src/data/world/npcs';
import { familyOf, QUESTS } from '../../src/data/world/quests';

const RAIO = 18, PASSO = 8;
const texto = readFileSync('public/assets/world/greenfall-01.tmj', 'utf8');
interface Camada { name: string; objects: Record<string, unknown>[] }
interface Bruto { layers: Camada[]; [k: string]: unknown }
const bruto = () => JSON.parse(texto) as Bruto;

const toca = (o: Obstacle, p: Vec2, r: number): boolean => (o.kind === 'circle'
  ? (p.x - o.x) ** 2 + (p.y - o.y) ** 2 < (o.r + r) ** 2
  : Math.hypot(Math.max(0, o.x - p.x, p.x - o.x - o.w), Math.max(0, o.y - p.y, p.y - o.y - o.h)) < r);

/** O centro do jogador cabe neste ponto? */
function livre(m: MapDef, p: Vec2, r = RAIO): boolean {
  if (p.x < r || p.y < r || p.x > m.width - r || p.y > m.height - r) return false;
  return !m.obstacles.some((o) => toca(o, p, r));
}

/** Preenche a partir do início; devolve o que foi alcançado e o que é livre. */
function inundar(m: MapDef) {
  const cols = Math.floor(m.width / PASSO), rows = Math.floor(m.height / PASSO);
  const aberto = new Uint8Array(cols * rows).fill(1), visto = new Uint8Array(cols * rows);
  const ao = (i: number) => (i + 0.5) * PASSO, ate = (v: number, n: number) => Math.max(0, Math.min(n - 1, Math.floor(v / PASSO)));
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) if (ao(i) < RAIO || ao(j) < RAIO || ao(i) > m.width - RAIO || ao(j) > m.height - RAIO) aberto[j * cols + i] = 0;
  // Cada obstáculo risca as células em volta dele: com milhares por mapa, testar célula por célula não caberia no tempo.
  for (const o of m.obstacles) {
    const [x0, y0, x1, y1] = o.kind === 'circle' ? [o.x - o.r, o.y - o.r, o.x + o.r, o.y + o.r] : [o.x, o.y, o.x + o.w, o.y + o.h];
    for (let j = ate(y0 - RAIO, rows); j <= ate(y1 + RAIO, rows); j++) for (let i = ate(x0 - RAIO, cols); i <= ate(x1 + RAIO, cols); i++) if (toca(o, { x: ao(i), y: ao(j) }, RAIO)) aberto[j * cols + i] = 0;
  }
  const cel = (p: Vec2) => Math.floor(p.y / PASSO) * cols + Math.floor(p.x / PASSO);
  const fila = [cel(m.playerSpawn)];
  visto[fila[0] ?? 0] = 1;
  for (let n = fila.pop(); n !== undefined; n = fila.pop()) {
    for (const v of [n - 1, n + 1, n - cols, n + cols, n - cols - 1, n - cols + 1, n + cols - 1, n + cols + 1]) if (aberto[v] && !visto[v]) { visto[v] = 1; fila.push(v); }
  }
  return { cols, rows, aberto, visto, alcanca: (p: Vec2) => visto[cel(p)] === 1 };
}

const mapas = Object.fromEntries(Object.keys(MAPS).map((id) => [id, parseMap(JSON.parse(readFileSync(`public/assets/world/${id}.tmj`, 'utf8')))]));
const inimigos = createGameData().enemies;

describe.each(Object.entries(mapas))('%s', (id, m) => {
  const agua = inundar(m);

  it('nome, tamanho e início', () => {
    expect(m.id).toBe(id);
    expect(m.name).toBe(MAPS[id as MapId].name);
    expect(livre(m, m.playerSpawn)).toBe(true);
    expect(m.obstacles.some((o) => o.blocksProjectiles)).toBe(true);
  });

  it('não há bolsões: todo lugar livre é alcançável', () => {
    // Poucas células de 8 unidades são frestas dentro de paredes: o corpo do jogador, de 36, não chega até elas.
    expect(agua.aberto.reduce((n, a, i) => n + (a && !agua.visto[i] ? 1 : 0), 0)).toBeLessThanOrEqual(6);
  });

  it('áreas de inimigos: níveis do mapa, alcançáveis e fora da vista de quem chega', () => {
    const [baixo, alto] = MAPS[id as MapId].levels;
    expect(new Set(m.spawnAreas.map((a) => a.id)).size).toBe(m.spawnAreas.length);
    for (const a of m.spawnAreas) {
      const def = inimigos[a.enemyId];
      expect(def, a.id).toBeDefined();
      expect(a.levels?.min, a.id).toBeGreaterThanOrEqual(baixo); expect(a.levels?.max, a.id).toBeLessThanOrEqual(alto);
      for (const p of [m.playerSpawn, ...m.portals.map((d) => d.exit), ...m.npcs]) expect(Math.hypot(a.x - p.x, a.y - p.y) - a.radius, a.id).toBeGreaterThan(Math.min(def?.detectRange ?? 0, 360));
      let ok = 0, total = 0;
      for (let g = 0; g < 360; g += 15) for (const k of [0.3, 0.65, 0.95]) {
        total++;
        if (agua.alcanca({ x: a.x + Math.cos(g * Math.PI / 180) * a.radius * k, y: a.y + Math.sin(g * Math.PI / 180) * a.radius * k })) ok++;
      }
      expect(ok / total, a.id).toBeGreaterThan(0.35);
    }
  });

  it('elites e chefe demoram a voltar; os outros levam de um a dois minutos e meio, menos os guardas de sala', () => {
    for (const a of m.spawnAreas) {
      if (inimigos[a.enemyId]?.rank === 'normal') { if (!a.id.endsWith('-guarda')) { expect(a.respawnMs, a.id).toBeGreaterThanOrEqual(60000); expect(a.respawnMs, a.id).toBeLessThanOrEqual(150000); } }
      else { expect(a.maxAlive, a.id).toBe(1); expect(a.respawnMs, a.id).toBeGreaterThanOrEqual(120000); }
    }
  });

  it('passagens levam e trazem de volta', () => {
    for (const d of m.portals) {
      expect(livre(m, d.exit), d.id).toBe(true); expect(agua.alcanca(d.exit), d.id).toBe(true);
      const outro = mapas[d.to]?.portals.find((x) => x.id === d.door);
      expect(outro, d.id).toMatchObject({ to: id, door: d.id });
      // Dá para encostar na passagem andando.
      let toca = false;
      for (let x = d.x; x <= d.x + d.w; x += PASSO) for (let y = d.y; y <= d.y + d.h; y += PASSO) toca ||= agua.alcanca({ x, y });
      expect(toca, d.id).toBe(true);
    }
  });

  it('é grande, e há sempre um marco de viagem por perto', () => {
    expect(m.width * m.height).toBeGreaterThanOrEqual(38e6);
    const marcos = m.places.filter((l) => l.stone);
    expect(marcos.length).toBeGreaterThanOrEqual(3);
    for (const l of marcos) {
      expect(livre(m, l), l.id).toBe(true); expect(agua.alcanca(l), l.id).toBe(true);
      // Quem renasce ou chega de viagem não acorda no meio de uma luta.
      for (const a of m.spawnAreas) expect(Math.hypot(a.x - l.x, a.y - l.y) - a.radius, `${l.id} e ${a.id}`).toBeGreaterThan(200);
    }
  });

  it('gente de níveis e tipos diferentes vive no mesmo mapa', () => {
    const [baixo, alto] = MAPS[id as MapId].levels;
    expect(new Set(m.spawnAreas.map((a) => a.enemyId)).size).toBeGreaterThanOrEqual(5);
    expect(Math.min(...m.spawnAreas.map((a) => a.levels?.min ?? 99))).toBeLessThanOrEqual(baixo + 1);
    expect(Math.max(...m.spawnAreas.map((a) => a.levels?.max ?? 0))).toBeGreaterThanOrEqual(alto - 1);
    expect(m.spawnAreas.reduce((n, a) => n + a.maxAlive, 0)).toBeGreaterThan(120);
  });

  it('o resumo que o jogo lê sem abrir o mapa confere com ele', () => {
    const r = JSON.parse(readFileSync(`public/assets/world/${id}.lugares.json`, 'utf8')) as MapIndex;
    expect([r.id, r.width, r.height]).toEqual([m.id, m.width, m.height]);
    expect(r.places.map((l) => [l.id, l.name, l.x, l.y, !!l.stone])).toEqual(m.places.map((l) => [l.id, l.name, l.x, l.y, !!l.stone]));
    expect(r.portals.map((d) => [d.id, d.to])).toEqual(m.portals.map((d) => [d.id, d.to]));
    expect(r.npcs.map((n) => n.id)).toEqual(m.npcs.map((n) => n.id));
  });

  it('moradores, papéis e lugares são alcançáveis', () => {
    const perto = (p: Vec2, r: number) => { for (let g = 0; g < 360; g += 15) if (agua.alcanca({ x: p.x + Math.cos(g * Math.PI / 180) * r, y: p.y + Math.sin(g * Math.PI / 180) * r })) return true; return agua.alcanca(p); };
    for (const n of m.npcs) { expect(NPCS[n.id], n.id).toBeDefined(); expect(perto(n, 60), n.id).toBe(true); }
    for (const d of m.documents) { expect(DOCUMENTS[d.id], d.id).toBeDefined(); expect(perto(d, 50), d.id).toBe(true); }
    for (const l of m.places) expect(perto(l, l.radius * 0.6), l.id).toBe(true);
  });
});

describe('Greenfall como um todo', () => {
  const todos = Object.values(mapas);
  it('cada morador e cada papel aparece uma única vez', () => {
    expect(todos.flatMap((m) => m.npcs.map((n) => n.id)).sort()).toEqual(Object.keys(NPCS).sort());
    expect(todos.flatMap((m) => m.documents.map((d) => d.id)).sort()).toEqual(Object.keys(DOCUMENTS).sort());
  });

  it('todas as missões podem ser feitas: quem pede existe e o objetivo está em algum mapa', () => {
    const vivos = todos.flatMap((m) => m.spawnAreas.map((a) => inimigos[a.enemyId])).filter((e) => !!e);
    for (const q of Object.values(QUESTS)) {
      const lugar = mapas[q.where.map];
      expect(NPCS[q.giver], q.id).toBeDefined(); expect(NPCS[q.receiver ?? q.giver], q.id).toBeDefined();
      expect(lugar?.places.some((p) => p.id === q.where.place), q.id).toBe(true);
      for (const r of q.requires ?? []) expect(QUESTS[r], q.id).toBeDefined();
      for (const o of q.objectives) {
        if (o.kind === 'kill') expect(vivos.some((e) => familyOf(o.target, e)), `${q.id}: ${o.target}`).toBe(true);
        else if (o.kind === 'read') expect(DOCUMENTS[o.document], q.id).toBeDefined();
        else if (o.kind === 'visit') expect(todos.some((m) => m.places.some((p) => p.id === o.place)), q.id).toBe(true);
        else if (o.kind === 'use' || o.kind === 'hold') expect(SPOTS[o.spot], q.id).toBeDefined();
        else if (o.kind === 'trail') expect(TRAILS[o.trail]?.points.length, q.id).toBe(o.count);
        else expect(NPCS[o.npc], q.id).toBeDefined();
      }
    }
  });

  it('todo golpe de inimigo existe no desenho dele, e o nome do chamado existe nos dados', () => {
    for (const e of Object.values(inimigos)) {
      const folha = JSON.parse(readFileSync(`public/assets/characters/${e.sprite}.json`, 'utf8')) as { clips: Record<string, unknown> };
      for (const { action: a } of e.attacks) {
        expect(folha.clips[a.clip], `${e.id}: ${a.clip}`).toBeDefined();
        if (a.effect.kind === 'summon') expect(inimigos[a.effect.enemy], e.id).toBeDefined();
      }
      for (const c of ['idle', 'walk', 'run', 'hit', 'death']) expect(folha.clips[c], `${e.id}: ${c}`).toBeDefined();
      for (const p of e.phases ?? []) if (p.opening) expect(e.attacks.some((k) => k.action.id === p.opening), e.id).toBe(true);
    }
  });
});

describe('mapas com defeito', () => {
  const camada = (m: Bruto, nome: string) => m.layers.find((l) => l.name === nome) as Camada;
  const casos: [string, (m: Bruto) => unknown, RegExp][] = [
    ['não é mapa', () => 'texto', /não é um mapa do Tiled/],
    ['nulo', () => null, /não é um mapa do Tiled/],
    ['infinito', (m) => ({ ...m, infinite: true }), /infinitos/],
    ['tamanho', (m) => ({ ...m, width: 0 }), /largura do mapa/],
    ['sem colisão', (m) => ({ ...m, layers: m.layers.filter((l) => l.name !== 'collision') }), /falta a camada de objetos "collision"/],
    ['sem jogador', (m) => { camada(m, 'player').objects = []; return m; }, /exatamente um ponto/],
    ['jogador na mata', (m) => { Object.assign(camada(m, 'player').objects[0] ?? {}, { x: 2, y: 2 }); return m; }, /dentro de um obstáculo/],
    ['jogador fora', (m) => { Object.assign(camada(m, 'player').objects[0] ?? {}, { x: -50 }); return m; }, /fora do mapa/],
    ['sem blocksProjectiles', (m) => { Object.assign(camada(m, 'collision').objects[0] ?? {}, { properties: [] }); return m; }, /blocksProjectiles/],
    ['elipse achatada', (m) => { camada(m, 'collision').objects.push({ id: 9, name: 'x', x: 0, y: 0, width: 10, height: 30, ellipse: true, properties: [{ name: 'blocksProjectiles', value: true }] }); return m; }, /elipse achatada/],
    ['sem inimigo', (m) => { Object.assign(camada(m, 'spawns').objects[0] ?? {}, { properties: [] }); return m; }, /enemyId/],
    ['sem ambiente', (m) => ({ ...m, properties: [] }), /nome|ambiente|propriedade/],
    ['passagem sem destino', (m) => { Object.assign(camada(m, 'portals').objects[0] ?? {}, { properties: [] }); return m; }, /mapa|número/],
    ['coordenada inválida', (m) => { Object.assign(camada(m, 'spawns').objects[0] ?? {}, { x: 'a' }); return m; }, /deveria ser um número/],
  ];
  it.each(casos)('%s', (_nome, estraga, erro) => expect(() => parseMap(estraga(bruto()))).toThrow(erro));
});
