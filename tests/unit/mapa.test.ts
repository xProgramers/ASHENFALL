import { describe, expect, it } from 'vitest';
import { beside, clampCamera, lineBetween, offsetOf, onMap, panBy, placeLabels, seat, toMap, worldSize, ZOOM, zoomBy, type Camera, type Label } from '../../src/ui/map/view';

const VISTA = { w: 1420, h: 815 }, R = 1.25;
const meio: Camera = { zoom: 1.4, x: 0.5, y: 0.5 };

describe('vista do mapa', () => {
  it('em 100%, o mapa inteiro cabe na vista, larga ou alta, e fica centrado', () => {
    for (const v of [VISTA, { w: 400, h: 900 }]) { const s = worldSize(v, R, 1); expect(s.w).toBeLessThanOrEqual(v.w); expect(s.h).toBeLessThanOrEqual(v.h + 1);
      const o = offsetOf(clampCamera({ zoom: 1, x: 0.1, y: 0.9 }, v, R), v, R); expect(o.x).toBe(Math.round((v.w - s.w) / 2)); expect(Math.abs(o.y - (v.h - s.h) / 2)).toBeLessThanOrEqual(1); }
  });
  it('o cenário em volta não é mapa', () => {
    const c: Camera = { zoom: 1, x: 0.5, y: 0.5 };
    expect(onMap(c, VISTA, R, { x: 20, y: 400 })).toBe(false); expect(onMap(c, VISTA, R, { x: 710, y: 400 })).toBe(true);
  });
  it('nunca mostra além da beira', () => {
    for (const [x, y] of [[0, 0], [1, 1], [-3, 8]] as const) {
      const c = clampCamera({ zoom: 2, x, y }, VISTA, R), o = offsetOf(c, VISTA, R), s = worldSize(VISTA, R, 2);
      expect(o.x).toBeLessThanOrEqual(0); expect(o.y).toBeLessThanOrEqual(0);
      expect(o.x + s.w).toBeGreaterThanOrEqual(VISTA.w); expect(o.y + s.h).toBeGreaterThanOrEqual(VISTA.h);
    }
  });
  it('aproximar mantém o lugar embaixo do cursor', () => {
    const cursor = { x: 900, y: 300 }, antes = toMap(meio, VISTA, R, cursor), c = zoomBy(meio, VISTA, R, 1, cursor), depois = toMap(c, VISTA, R, cursor);
    expect(c.zoom).toBeCloseTo(1.75);
    expect(depois.x).toBeCloseTo(antes.x, 5); expect(depois.y).toBeCloseTo(antes.y, 5);
  });
  it('a aproximação para em 100% e em 600%', () => {
    let c = meio;
    for (let i = 0; i < 12; i++) c = zoomBy(c, VISTA, R, 1);
    expect(c.zoom).toBe(ZOOM.max);
    for (let i = 0; i < 12; i++) c = zoomBy(c, VISTA, R, -1);
    expect(c.zoom).toBe(ZOOM.min);
  });
  it('andar move o que se pediu, em px', () => {
    const perto: Camera = { ...meio, zoom: 3 }, a = offsetOf(perto, VISTA, R), b = offsetOf(panBy(perto, VISTA, R, 80, -40), VISTA, R);
    expect(a.x - b.x).toBe(80); expect(a.y - b.y).toBe(-40);
  });
});

describe('sinais e nomes', () => {
  const mapa = { w: 1000, h: 800 };
  const nome = (x: number, y: number, rank: number, half = 19): Label => ({ at: { x, y }, half, w: 100, h: 20, rank });
  it('o sinal fincado aponta com a ponta, e nenhum sai do mapa', () => {
    expect(seat({ x: 0.5, y: 0.5 }, mapa, 38, true)).toEqual({ x: 500, y: 381 });
    expect(seat({ x: 0.5, y: 0.5 }, mapa, 38, false)).toEqual({ x: 500, y: 400 });
    expect(seat({ x: 0, y: 0 }, mapa, 38, true)).toEqual({ x: 19, y: 19 });
  });
  it('entre dois nomes que se cobrem, fica o do sinal mais alto na ordem', () => {
    const [marco, ponto, longe] = placeLabels([nome(500, 400, 1), nome(540, 405, 5), nome(800, 400, 1)], mapa);
    expect(marco).toBeNull(); expect(ponto).not.toBeNull(); expect(longe).not.toBeNull();
  });
  it('perto da beira, o nome sobe ou entra no mapa', () => {
    const [baixo, canto] = placeLabels([nome(500, 780, 1), nome(10, 300, 1)], mapa);
    expect(baixo).toMatchObject({ y: 741 }); expect(canto).toMatchObject({ x: 0, y: 319 });
  });
  it('o nome de um lugar se afasta de um sinal que está no mesmo ponto', () => {
    const [b] = placeLabels([nome(500, 400, 0, 0)], mapa, [{ x: 485, y: 385, w: 30, h: 30 }]);
    expect(b).not.toBeNull();
    expect((b?.y ?? 0) + 20 <= 385 || (b?.y ?? 0) >= 415).toBe(true);
  });
  it('a linha não entra nos sinais e some quando eles se encostam', () => {
    expect(lineBetween({ x: 0, y: 0 }, { x: 100, y: 0 }, 10, 20)).toEqual({ a: { x: 10, y: 0 }, b: { x: 80, y: 0 } });
    expect(lineBetween({ x: 0, y: 0 }, { x: 25, y: 0 }, 10, 20)).toBeNull();
  });
});

it('o balão abre à direita, troca de lado sem espaço e fica dentro da vista', () => {
  const b = { w: 360, h: 230 };
  expect(beside({ x: 300, y: 400 }, b, VISTA, 28).x).toBe(328);
  expect(beside({ x: 1300, y: 400 }, b, VISTA, 28).x).toBe(1300 - 28 - 360);
  for (const at of [{ x: 0, y: 0 }, { x: 1420, y: 815 }, { x: -500, y: 3000 }]) {
    const p = beside(at, b, VISTA, 28);
    expect(p.x).toBeGreaterThanOrEqual(8); expect(p.y).toBeGreaterThanOrEqual(8);
    expect(p.x + b.w).toBeLessThanOrEqual(VISTA.w); expect(p.y + b.h).toBeLessThanOrEqual(VISTA.h);
  }
});
