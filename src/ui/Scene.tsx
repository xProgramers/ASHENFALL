import { memo, useEffect, useRef } from 'react';
import { useReducedMotion } from './useReducedMotion';

/**
 * Fundo das telas fora do jogo: a Roda dos Menires à noite, feita da arte do próprio mapa por tools/ui/fundo.py.
 * A imagem é estática; só as brasas da fogueira se movem, a 30 quadros por segundo.
 */
const ART = { w: 1280, h: 720 }, FIRE = { x: 872, y: 440 };
/** O mesmo recorte de `.cenario` em css/inicio.css: onde a imagem encosta quando sobra. */
const ANCHOR = { x: 0.66, y: 0.52 };
const EMBERS = 64, FRAME_MS = 33;
const COLORS = ['#fff0c0', '#ffd07a', '#f2a13c', '#d5691f', '#9c3c1a'] as const;

/** Sequência fixa: as brasas sobem do mesmo jeito em toda visita. */
function random(seed: number): () => number {
  let s = seed;
  return () => (s = (s * 16807) % 2147483647) / 2147483647;
}

interface Ember { x: number; y: number; vx: number; vy: number; age: number; life: number; sway: number; size: number }

function Embers() {
  const canvas = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const el = canvas.current, ctx = el?.getContext('2d');
    if (!el || !ctx) return;
    const r = random(77);
    let fire = { x: 0, y: 0 };
    // O canvas tem um ponto por ponto da arte: a brasa é do tamanho dos pontos do cenário.
    const fit = () => {
      const w = window.innerWidth, h = window.innerHeight, px = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--px')) || 2;
      const s = Math.max(px, w / ART.w, h / ART.h);
      el.width = Math.ceil(w / s); el.height = Math.ceil(h / s);
      fire = { x: (w / s - ART.w) * ANCHOR.x + FIRE.x, y: (h / s - ART.h) * ANCHOR.y + FIRE.y };
    };
    const born = (e: Ember) => { Object.assign(e, { x: fire.x + (r() - 0.5) * 14, y: fire.y - r() * 6, vx: -4 - r() * 34, vy: -18 - r() * 30, age: 0, life: 4 + r() * 9, sway: r() * 6.3, size: r() < 0.3 ? 2 : 1 }); };
    const step = (e: Ember, dt: number) => {
      e.age += dt;
      e.x += (e.vx * Math.min(1, e.age / 2) + Math.sin(e.age * 1.7 + e.sway) * 7) * dt;
      e.y += e.vy * dt;
      if (e.age > e.life) born(e);
    };
    fit();
    const embers = Array.from({ length: EMBERS }, () => { const e = {} as Ember; born(e); for (let t = r() * e.life; t > 0; t -= 0.1) step(e, 0.1); return e; });
    let raf = 0, last = performance.now();
    const frame = (now: number) => {
      raf = requestAnimationFrame(frame);
      if (now - last < FRAME_MS) return;
      const dt = Math.min(0.1, (now - last) / 1000);
      last = now;
      ctx.clearRect(0, 0, el.width, el.height);
      for (const e of embers) {
        step(e, dt);
        const t = e.age / e.life;
        ctx.globalAlpha = Math.min(1, (1 - t) * 1.6);
        ctx.fillStyle = COLORS[Math.min(COLORS.length - 1, Math.floor(t * COLORS.length))] ?? COLORS[0];
        ctx.fillRect(Math.round(e.x), Math.round(e.y), e.size, e.size);
      }
    };
    raf = requestAnimationFrame(frame);
    window.addEventListener('resize', fit);
    return () => { cancelAnimationFrame(raf); window.removeEventListener('resize', fit); };
  }, []);
  return <canvas ref={canvas} />;
}

/** `calm`: escurecido e sem brasas, para quando nada mais deve se mover. */
export const Scene = memo(function Scene({ calm = false }: { calm?: boolean }) {
  const still = useReducedMotion();
  return <div className={calm ? 'cenario apagado' : 'cenario'} aria-hidden="true">{!still && !calm && <Embers />}</div>;
});
