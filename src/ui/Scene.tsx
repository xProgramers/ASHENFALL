import { memo, useEffect, useRef } from 'react';
import { useReducedMotion } from './useReducedMotion';

/**
 * Fundo das telas fora do jogo: os cinco pilares de um Santuário partido na névoa.
 * O SVG é estático; só o canvas de cinzas e brasas se move, a 30 quadros por segundo.
 */
function random(seed: number): () => number {
  let s = seed;
  return () => (s = (s * 16807) % 2147483647) / 2147483647;
}

function conifer(x: number, base: number, h: number, r: () => number): string {
  const w = h * (0.17 + r() * 0.05);
  const tiers = 6;
  const left: string[] = [];
  const right: string[] = [];
  for (let i = 1; i <= tiers; i++) {
    const y = base - h + (h * 0.93 * i) / tiers;
    const half = w * (i / tiers) * (0.85 + r() * 0.3);
    const neck = i === tiers ? h * 0.018 : half * 0.45;
    left.push(`L${(x - half).toFixed(1)} ${y.toFixed(1)}L${(x - neck).toFixed(1)} ${(y - h * 0.025).toFixed(1)}`);
    right.unshift(`L${(x + neck).toFixed(1)} ${(y - h * 0.025).toFixed(1)}L${(x + half).toFixed(1)} ${y.toFixed(1)}`);
  }
  return `M${x.toFixed(1)} ${(base - h).toFixed(1)}${left.join('')}L${(x - h * 0.018).toFixed(1)} ${base + 6}L${(x + h * 0.018).toFixed(1)} ${base + 6}${right.join('')}Z`;
}

function forest(seed: number, count: number, from: number, to: number, base: number, min: number, max: number): string {
  const r = random(seed);
  let d = '';
  for (let i = 0; i < count; i++) {
    const x = from + ((to - from) * (i + r() * 0.8)) / count;
    d += conifer(x, base + r() * 14, min + r() * (max - min), r);
  }
  return d;
}

/** Crista erodida: subdivide os picos principais com pequenos desvios. */
function ridge(seed: number, peaks: [number, number][]): string {
  const r = random(seed);
  let d = '';
  peaks.forEach(([x, y], i) => {
    d += `${i === 0 ? 'M' : 'L'}${x} ${y}`;
    const next = peaks[i + 1];
    if (!next) return;
    for (let k = 1; k < 7; k++) {
      const t = k / 7;
      const px = x + (next[0] - x) * (t + (r() - 0.5) * 0.07);
      const py = y + (next[1] - y) * t + (r() - 0.5) * 24;
      d += `L${px.toFixed(1)} ${py.toFixed(1)}`;
    }
  });
  return `${d}V900H0Z`;
}

const farRidge = ridge(23, [[0, 520], [210, 470], [400, 552], [640, 500], [800, 560], [1010, 450], [1200, 540], [1420, 430], [1600, 500]]);
const nearRidge = ridge(31, [[0, 610], [250, 566], [470, 612], [760, 572], [980, 606], [1300, 560], [1600, 590]]);
const farTrees = forest(71, 46, -20, 1640, 676, 40, 92);
const midTrees = forest(19, 7, 1400, 1640, 756, 120, 230) + forest(43, 7, -30, 150, 770, 90, 190);
const nearTrees = forest(8, 3, 1490, 1670, 890, 330, 470);

export const Scene = memo(function Scene() {
  return (
    <div className="scene" aria-hidden="true">
      <svg viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice">
        <defs>
          <linearGradient id="sc-sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#7f918d" />
            <stop offset=".45" stopColor="#b3bdb3" />
            <stop offset=".74" stopColor="#d3d5c4" />
          </linearGradient>
          <radialGradient id="sc-glow">
            <stop offset="0" stopColor="#f2b35c" stopOpacity=".85" />
            <stop offset=".35" stopColor="#e8a257" stopOpacity=".32" />
            <stop offset="1" stopColor="#e8a257" stopOpacity="0" />
          </radialGradient>
          <linearGradient id="sc-mist" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#d3d5c4" stopOpacity="0" />
            <stop offset="1" stopColor="#d3d5c4" stopOpacity=".8" />
          </linearGradient>
          <linearGradient id="sc-stone" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#6d7d77" />
            <stop offset="1" stopColor="#4b5b56" />
          </linearGradient>
        </defs>
        <rect width="1600" height="900" fill="url(#sc-sky)" />
        <path d={farRidge} fill="#b1bcb1" />
        <path d={nearRidge} fill="#a0aea4" />
        <path d={farTrees} fill="#8d9d94" />
        <path d="M0 668C300 640 520 690 800 664S1300 640 1600 660V900H0Z" fill="#8d9d94" />
        <rect y="520" width="1600" height="240" fill="url(#sc-mist)" />

        {/* Santuário: cinco pilares em arco, cada um partido numa altura */}
        <ellipse cx="1130" cy="600" rx="250" ry="260" fill="url(#sc-glow)" />
        <g fill="url(#sc-stone)">
          <path d="M880 742 886 520 878 512 880 498 902 486 918 500 924 742Z" />
          <path d="M980 734 985 392 976 384 976 368 1000 372 1012 356 1030 366 1030 384 1022 392 1026 734Z" />
          <path d="M1104 730 1108 322 1096 312 1096 292 1166 292 1166 312 1154 322 1158 730Z" />
          <path d="M1236 734 1240 470 1252 452 1262 462 1276 440 1282 734Z" />
          <path d="M1340 744 1345 580 1337 572 1339 558 1358 546 1366 560 1384 552 1388 744Z" />
          <path d="M1096 292 1090 268 1132 262 1140 276 1172 270 1166 292ZM976 368 968 346 996 340 1004 354 1000 372Z" />
          <path d="M1190 742 1206 706 1268 690 1290 712 1286 742ZM930 746 948 722 984 728 990 746Z" />
        </g>
        {/* A Ruptura ainda aberta na pedra do pilar central */}
        <path d="M1130 322 1137 378 1126 420 1138 474 1128 520 1139 580 1131 640 1134 730 1127 640 1132 582 1121 520 1130 474 1119 420 1130 378Z" fill="#f6b657" />
        <path d="M0 742C240 716 470 760 760 738S1330 716 1600 736V900H0Z" fill="#64766c" />
        <path d={midTrees} fill="#4a5d54" />
        <rect y="640" width="1600" height="180" fill="url(#sc-mist)" opacity=".4" />
        <path d="M0 806C200 780 420 812 700 800S1260 770 1600 790V900H0Z" fill="#33443c" />
        <path d={nearTrees} fill="#24322c" />
        <path d="M0 862C260 842 560 872 860 858S1380 832 1600 846V900H0Z" fill="#24322c" />
      </svg>
      <Cinders />
    </div>
  );
});

interface Flake { x: number; y: number; r: number; v: number; phase: number; ember: boolean }

function Cinders() {
  const ref = useRef<HTMLCanvasElement>(null);
  const still = useReducedMotion();
  useEffect(() => {
    const canvas = ref.current;
    const ctx = canvas?.getContext('2d');
    if (!canvas || !ctx) return;
    const r = random(5);
    // Posições em fração da tela, para sobreviver ao redimensionamento.
    const flakes: Flake[] = Array.from({ length: 58 }, (_, i) => {
      const ember = i % 3 === 0;
      return { x: ember ? 0.55 + r() * 0.35 : r(), y: r(), r: ember ? 1 + r() * 1.3 : 1 + r() * 2, v: 0.018 + r() * 0.035, phase: r() * 6.28, ember };
    });
    const draw = (t: number, dt: number) => {
      const { width: w, height: h } = canvas;
      const k = h / 720;
      ctx.clearRect(0, 0, w, h);
      for (const f of flakes) {
        f.y += (f.ember ? -f.v : f.v) * dt;
        if (f.y > 1.02) f.y = -0.02;
        if (f.y < 0.1 && f.ember) f.y = 0.94;
        const x = (f.x + Math.sin(t * 0.4 + f.phase) * 0.012) * w;
        ctx.globalAlpha = f.ember ? Math.min(1, (f.y - 0.1) * 2.2) : 0.5;
        ctx.fillStyle = f.ember ? '#ffc56b' : '#53635c';
        ctx.beginPath();
        ctx.ellipse(x, f.y * h, f.r * k, f.r * k * (f.ember ? 1 : 0.55), f.phase + t * 0.3, 0, 6.3);
        ctx.fill();
      }
    };
    const resize = () => {
      canvas.width = canvas.clientWidth;
      canvas.height = canvas.clientHeight;
      draw(0, 0);
    };
    const observer = new ResizeObserver(resize);
    observer.observe(canvas);
    resize();
    let raf = 0;
    if (!still) {
      let last = performance.now();
      const loop = (now: number) => {
        raf = requestAnimationFrame(loop);
        if (now - last < 32) return;
        draw(now / 1000, Math.min(0.1, (now - last) / 1000));
        last = now;
      };
      raf = requestAnimationFrame(loop);
    }
    return () => { cancelAnimationFrame(raf); observer.disconnect(); };
  }, [still]);
  return <canvas ref={ref} />;
}
