import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import type { MapDef, Vec2 } from '../../src/shared/types';
import { parseMap } from '../../src/game/world/loadMap';

const RAIO = 18, PASSO = 8;
const texto = readFileSync('public/assets/world/greenfall-01.tmj', 'utf8');
interface Camada { name: string; objects: Record<string, unknown>[] }
interface Bruto { layers: Camada[]; [k: string]: unknown }
const bruto = () => JSON.parse(texto) as Bruto;
const mapa = parseMap(bruto());

/** O centro do jogador cabe neste ponto? */
function livre(m: MapDef, p: Vec2, r = RAIO): boolean {
  if (p.x < r || p.y < r || p.x > m.width - r || p.y > m.height - r) return false;
  return !m.obstacles.some((o) => (o.kind === 'circle'
    ? (p.x - o.x) ** 2 + (p.y - o.y) ** 2 < (o.r + r) ** 2
    : Math.hypot(Math.max(0, o.x - p.x, p.x - o.x - o.w), Math.max(0, o.y - p.y, p.y - o.y - o.h)) < r));
}

/** Preenche a partir do início; devolve o que foi alcançado e o que é livre. */
function inundar(m: MapDef) {
  const cols = Math.floor(m.width / PASSO), rows = Math.floor(m.height / PASSO);
  const aberto = new Uint8Array(cols * rows), visto = new Uint8Array(cols * rows);
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) aberto[j * cols + i] = livre(m, { x: (i + 0.5) * PASSO, y: (j + 0.5) * PASSO }) ? 1 : 0;
  const cel = (p: Vec2) => Math.floor(p.y / PASSO) * cols + Math.floor(p.x / PASSO);
  const fila = [cel(m.playerSpawn)];
  visto[fila[0] ?? 0] = 1;
  for (let n = fila.pop(); n !== undefined; n = fila.pop()) {
    for (const v of [n - 1, n + 1, n - cols, n + cols, n - cols - 1, n - cols + 1, n + cols - 1, n + cols + 1]) if (aberto[v] && !visto[v]) { visto[v] = 1; fila.push(v); }
  }
  return { cols, rows, aberto, visto, alcanca: (p: Vec2) => visto[cel(p)] === 1 };
}

describe('Greenfall 01', () => {
  const agua = inundar(mapa);

  it('converte para unidades de mundo', () => {
    expect(mapa).toMatchObject({ id: 'greenfall-01', name: 'Vale de Greenfall', width: 3840, height: 2816 });
    expect(mapa.obstacles.some((o) => !o.blocksProjectiles)).toBe(true);
    expect(mapa.obstacles.some((o) => o.blocksProjectiles)).toBe(true);
  });

  it('o jogador nasce em lugar livre', () => expect(livre(mapa, mapa.playerSpawn)).toBe(true));

  it('não há bolsões: todo lugar livre é alcançável', () => {
    const presos = agua.aberto.reduce((n, a, i) => n + (a && !agua.visto[i] ? 1 : 0), 0);
    expect(presos).toBe(0);
  });

  it('caminho, ponte, clareira, santuário e bosque são alcançáveis', () => {
    for (const p of [{ x: 1828, y: 1280 }, { x: 2860, y: 1220 }, { x: 960, y: 840 }, { x: 2880, y: 2330 }, { x: 1200, y: 2180 }]) expect(agua.alcanca(p)).toBe(true);
  });

  it('a clareira tem 14x10 tiles sem obstáculos', () => {
    const x0 = 2860 - 448, y0 = 900, w = 14 * 64, h = 10 * 64;
    const dentro = (o: MapDef['obstacles'][number]) => (o.kind === 'circle'
      ? Math.hypot(Math.max(0, x0 - o.x, o.x - x0 - w), Math.max(0, y0 - o.y, o.y - y0 - h)) < o.r
      : o.x < x0 + w && o.x + o.w > x0 && o.y < y0 + h && o.y + o.h > y0);
    expect(mapa.obstacles.filter(dentro)).toEqual([]);
  });

  it('áreas de inimigos: longe do início, alcançáveis e com espaço', () => {
    expect(mapa.spawnAreas.reduce((n, a) => n + a.maxAlive, 0)).toBe(7);
    for (const a of mapa.spawnAreas) {
      expect(a).toMatchObject({ enemyId: 'goblin', respawnMs: 12000 });
      expect(Math.hypot(a.x - mapa.playerSpawn.x, a.y - mapa.playerSpawn.y) - a.radius).toBeGreaterThan(700);
      let ok = 0, total = 0;
      for (let g = 0; g < 360; g += 15) for (const k of [0.3, 0.65, 0.95]) {
        total++;
        if (agua.alcanca({ x: a.x + Math.cos(g * Math.PI / 180) * a.radius * k, y: a.y + Math.sin(g * Math.PI / 180) * a.radius * k })) ok++;
      }
      expect(ok / total, a.id).toBeGreaterThan(0.8);
    }
  });

  it('a borda do mapa é fechada pela mata', () => {
    for (let x = 20; x < mapa.width; x += 40) { expect(agua.alcanca({ x, y: 40 })).toBe(false); expect(agua.alcanca({ x, y: mapa.height - 40 })).toBe(false); }
    for (let y = 20; y < mapa.height; y += 40) { expect(agua.alcanca({ x: 40, y })).toBe(false); expect(agua.alcanca({ x: mapa.width - 40, y })).toBe(false); }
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
    ['coordenada inválida', (m) => { Object.assign(camada(m, 'spawns').objects[0] ?? {}, { x: 'a' }); return m; }, /deveria ser um número/],
  ];
  it.each(casos)('%s', (_nome, estraga, erro) => expect(() => parseMap(estraga(bruto()))).toThrow(erro));
});
