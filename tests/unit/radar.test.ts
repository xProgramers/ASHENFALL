import { describe, expect, it } from 'vitest';
import { formatSteps, pinToEdge, stepZoom, turnTo, viewOffset } from '../../src/ui/hud/radar';
import { harmView } from '../../src/game/worldViews';
import type { Actor } from '../../src/sim/types';

describe('minimapa', () => {
  it('centra o jogador e para na beira do mundo', () => {
    expect(viewOffset(500, 1000, 200)).toBe(-400);
    expect(viewOffset(130, 1000, 200)).toBe(-30);
    expect(viewOffset(30, 1000, 200)).toBe(0);
    expect(viewOffset(990, 1000, 200)).toBe(-800);
  });
  it('centra um mapa menor que a vista', () => {
    expect(viewOffset(10, 100, 200)).toBe(50);
  });
  it('deixa no lugar o destino que está à vista', () => {
    expect(pinToEdge({ x: 100, y: 100 }, { x: 150, y: 40 }, 200, 10)).toEqual({ x: 150, y: 40, stuck: false });
  });
  it('prende o destino distante na borda, na mesma direção', () => {
    expect(pinToEdge({ x: 100, y: 100 }, { x: 1000, y: 100 }, 200, 10)).toEqual({ x: 190, y: 100, stuck: true });
    const p = pinToEdge({ x: 100, y: 100 }, { x: 700, y: -200 }, 200, 10);
    expect(p.x).toBe(190);
    expect((p.y - 100) / (p.x - 100)).toBeCloseTo(-0.5);
  });
  it('não sai da vista com o jogador encostado na beira do mundo', () => {
    for (const to of [{ x: -500, y: 90 }, { x: 900, y: 900 }, { x: 5, y: 900 }]) {
      const p = pinToEdge({ x: 4, y: 198 }, to, 200, 10);
      expect(Math.min(p.x, p.y)).toBeGreaterThanOrEqual(10);
      expect(Math.max(p.x, p.y)).toBeLessThanOrEqual(190);
    }
  });
  it('gira pelo lado mais curto', () => {
    expect(turnTo(3, -3, 0.5)).toBeCloseTo(Math.PI);
    expect(turnTo(0, 1, 0.25)).toBeCloseTo(0.25);
  });
  it('não passa da primeira nem da última aproximação', () => {
    expect(stepZoom(0, -120)).toBe(0);
    expect(stepZoom(1, 120)).toBe(2);
    expect(stepZoom(2, 1)).toBe(2);
  });
  it('conta a distância em passos', () => {
    expect(formatSteps(7680)).toBe('240 passos');
    expect(formatSteps(20)).toBe('1 passo');
    expect(formatSteps(40000)).toBe('1.250 passos');
  });
});

describe('efeitos nocivos no HUD', () => {
  it('a barra parte do maior tempo visto e recomeça depois que o efeito acaba', () => {
    const totals = new Map<string, number>(), p = { state: 'idle', poison: null, burn: null, slow: { scale: 0.6, leftMs: 2000, by: '' } } as unknown as Actor;
    expect(harmView(p, totals)).toMatchObject([{ id: 'slow', leftMs: 2000, totalMs: 2000, harmful: true }]);
    if (p.slow) p.slow.leftMs = 500;
    expect(harmView(p, totals)).toMatchObject([{ leftMs: 500, totalMs: 2000 }]);
    p.slow = null;
    expect(harmView(p, totals)).toEqual([]);
    p.poison = { doses: [{ perTick: 1, ticksLeft: 2 }, { perTick: 1, ticksLeft: 4 }], nextMs: 300, weapon: null };
    expect(harmView(p, totals)).toMatchObject([{ id: 'poison', leftMs: 3300, totalMs: 3300 }]);
  });
});
