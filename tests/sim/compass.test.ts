import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { ARRIVE_RANGE, Compass, MARKERS, heading } from '../../src/sim/world/Compass';
import { MAPS } from '../../src/data/world/maps';
import type { MapIndex } from '../../src/shared/types';

const load = (id: string) => JSON.parse(readFileSync(`public/assets/world/${id}.lugares.json`, 'utf8')) as MapIndex;
const point = { map: 'greenfall-01', x: 500, y: 400, kind: 'flag' as const, name: '  Baú do moinho  ' };

describe('pontos do mapa', () => {
  it('marca, renomeia, segue e apaga', () => {
    const c = new Compass({ markers: [], guide: null }), m = c.add(point);
    expect(m).toMatchObject({ id: 1, name: 'Baú do moinho' });
    c.guide = { map: point.map, x: 500, y: 400, name: 'Baú do moinho', marker: 1 };
    c.edit(1, { name: 'Vazio', kind: 'star' });
    expect(c.markers[0]).toMatchObject({ name: 'Vazio', kind: 'star' });
    expect(c.guide?.name).toBe('Vazio');
    c.remove(1);
    expect([c.markers.length, c.guide]).toEqual([0, null]);
  });
  it('recusa lugar inválido e respeita o limite', () => {
    const c = new Compass({ markers: [], guide: null });
    expect(c.add({ ...point, x: NaN })).toBeNull();
    for (let i = 0; i < MARKERS.max; i++) c.add(point);
    expect(c.add(point)).toBeNull();
  });
  it('encerra o caminho só ao chegar, e só no mapa certo', () => {
    const c = new Compass({ markers: [], guide: { ...point, marker: null } });
    expect(c.arrive('greenfall-02', point)).toBeNull();
    expect(c.arrive('greenfall-01', { x: 500 + ARRIVE_RANGE + 1, y: 400 })).toBeNull();
    expect(c.arrive('greenfall-01', { x: 500 + ARRIVE_RANGE - 1, y: 400 })?.name).toBe(point.name);
    expect(c.guide).toBeNull();
  });
});

describe('caminho até o destino', () => {
  it('no mesmo mapa aponta para o próprio lugar', () => {
    expect(heading({ ...point, marker: null }, 'greenfall-01', load)).toEqual({ x: 500, y: 400, via: null });
  });
  it('de qualquer mapa para qualquer outro há uma passagem a seguir, e segui-la chega lá', () => {
    for (const from of Object.keys(MAPS)) for (const to of Object.keys(MAPS)) {
      let at = from, steps = 0;
      while (at !== to) {
        const h = heading({ ...point, map: to, marker: null }, at, load);
        expect(h?.via, `${from} para ${to}`).toBeTruthy();
        at = h?.via ?? to;
        expect(++steps).toBeLessThan(9);
      }
    }
  });
});
