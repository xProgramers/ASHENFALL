import { memo, useEffect, useRef } from 'react';
import { useUi, type MapPin, type MinimapZoom, type RadarView } from '../store';
import { VOLTA } from '../map/view';
import { Mini } from '../pecas';
import { formatSteps, pinToEdge, stepZoom, turnTo, ZOOMS } from './radar';

/** Colunas de pinos.png, de 19 pontos cada. */
const PIN = 19, COLUMN = { player: 0, npc: 1, portal: 2, quest: 3, stone: 5, guide: 6, flag: 7, treasure: 8, danger: 9, herb: 10, camp: 11, star: 12 } as const;
/** De baixo para cima. Lugares não têm sinal aqui: o nome já aparece na plaquinha. */
const ORDER: Partial<Record<MapPin['kind'], number>> = { stone: 0, portal: 1, npc: 2, quest: 3, marker: 4 };
/** Intervalo entre duas amostras do jogo; o desenho desliza de uma para a outra. */
const SAMPLE_MS = 70;
/** Giro mínimo da roda para trocar de aproximação: um touchpad manda muitos giros pequenos. */
const WHEEL = 50;

/** Desenha fora do React: o jogo troca `radar` ~15 vezes por segundo. */
class Drawing {
  private readonly ctx: CanvasRenderingContext2D;
  private readonly pins = new Image();
  private picture = new Image();
  /** O cenário em volta do mapa, para a vista nunca mostrar vazio. */
  private around = new Image();
  private map = '';
  /** Imagem do mapa já no tamanho da aproximação, para não reduzir a cada quadro. */
  private readonly ground = document.createElement('canvas');
  private groundKey = '';
  private from: RadarView | null = null;
  private to: RadarView | null = null;
  private since = 0;
  private last = '';
  private frame = 0;
  private zoom: MinimapZoom = 1;
  /** Px físicos por ponto da arte (`--px`) e por ponto dos sinais (`--px-mini`). */
  private px = 2;
  private unit = 1;

  constructor(private readonly canvas: HTMLCanvasElement) {
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('Sem canvas 2D para o minimapa.');
    this.ctx = ctx;
    this.pins.onload = this.redraw;
    this.pins.src = 'assets/ui/pinos.png';
  }

  destroy(): void { cancelAnimationFrame(this.frame); this.pins.onload = this.picture.onload = this.around.onload = null; }

  resize(): void {
    const root = getComputedStyle(document.documentElement), read = (name: string, or: number) => parseFloat(root.getPropertyValue(name)) || or;
    this.px = read('--px', 2) * devicePixelRatio;
    this.unit = Math.max(1, Math.round(read('--px-mini', 1) * devicePixelRatio));
    const side = Math.round(this.canvas.clientWidth * devicePixelRatio);
    if (side > 0 && side !== this.canvas.width) this.canvas.width = this.canvas.height = side;
    this.redraw();
  }

  setZoom(z: MinimapZoom): void { if (z !== this.zoom) { this.zoom = z; this.redraw(); } }

  show(r: RadarView | null): void {
    if (!r) return;
    const key = JSON.stringify(r);
    if (key === this.last) return;
    this.last = key;
    if (r.map !== this.map) {
      this.map = r.map;
      this.groundKey = '';
      this.picture.onload = null;
      this.picture = new Image();
      this.picture.onload = this.redraw;
      this.picture.src = `assets/world/mini-${r.map}.png`;
      this.around.onload = null;
      this.around = new Image();
      this.around.onload = () => { this.groundKey = ''; this.redraw(); };
      this.around.src = `assets/world/volta-${r.map}.png`;
    }
    const now = performance.now(), here = this.at(now);
    // Um salto (marco, renascer) não desliza.
    this.from = here && here.map === r.map && Math.hypot((here.x - r.x) * r.width, (here.y - r.y) * r.height) < 200 ? here : r;
    this.to = r;
    this.since = now;
    this.redraw();
  }

  private readonly redraw = (): void => { this.frame ||= requestAnimationFrame(this.draw); };

  /** Onde a seta aparece agora, entre a amostra anterior e a última. */
  private at(now: number): RadarView | null {
    const { from: a, to: b } = this;
    if (!a || !b) return b;
    const t = Math.min(1, (now - this.since) / SAMPLE_MS);
    return t >= 1 ? b : { ...b, x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, facing: turnTo(a.facing, b.facing, t) };
  }

  private scaledGround(scale: number): HTMLCanvasElement | null {
    const im = this.picture;
    if (!im.complete || !im.naturalWidth) return null;
    const w = Math.round(im.naturalWidth * scale), h = Math.round(im.naturalHeight * scale), key = `${this.map} ${w}`;
    if (key !== this.groundKey) {
      this.groundKey = key;
      // Só a parte do cenário que o círculo alcança, igual dos quatro lados.
      const edge = Math.ceil(VOLTA.y * scale), { around } = this;
      this.ground.width = w + edge * 2; this.ground.height = h + edge * 2;
      const c = this.ground.getContext('2d');
      if (c) { c.imageSmoothingEnabled = scale < 1 || scale % 1 !== 0; c.imageSmoothingQuality = 'high'; c.drawImage(im, edge, edge, w, h); if (around.complete && around.naturalWidth) c.drawImage(around, edge - VOLTA.x * scale, edge - VOLTA.y * scale, around.naturalWidth * scale, around.naturalHeight * scale); }
    }
    return this.ground;
  }

  private readonly draw = (now: number): void => {
    this.frame = 0;
    const r = this.at(Math.max(now, this.since)), { ctx, unit: u } = this, view = this.canvas.width;
    if (!r) return;
    const scale = ZOOMS[this.zoom] * this.px, ground = this.scaledGround(scale), edge = Math.ceil(VOLTA.y * scale);
    if (!ground) return;
    const w = ground.width - edge * 2, h = ground.height - edge * 2, ox = Math.round(view / 2 - r.x * w), oy = Math.round(view / 2 - r.y * h);
    const spot = (p: { x: number; y: number }) => ({ x: ox + p.x * w, y: oy + p.y * h });
    const inside = (p: { x: number; y: number }, m: number) => p.x > -m && p.y > -m && p.x < view + m && p.y < view + m;
    // O jogador fica sempre no centro, e quem anda é o mapa.
    ctx.fillStyle = '#1b1517'; ctx.fillRect(0, 0, view, view);
    ctx.drawImage(ground, ox - edge, oy - edge);
    ctx.imageSmoothingEnabled = false;
    const me = spot(r), half = (PIN * u) / 2;
    const pin = (column: number, p: { x: number; y: number }, tip = false) => {
      if (inside(p, half * 2)) ctx.drawImage(this.pins, column * PIN, 0, PIN, PIN, Math.round(p.x - half), Math.round(p.y - (tip ? PIN * u : half)), PIN * u, PIN * u);
    };
    const goal = r.guide && pinToEdge(me, spot(r.guide), view / 2 - 11 * u);
    if (goal) this.way(me, goal);
    for (const p of r.pins.filter((q) => ORDER[q.kind] !== undefined).sort((a, b) => (ORDER[a.kind] ?? 0) - (ORDER[b.kind] ?? 0))) {
      if (p.kind === 'place' || p.kind === 'player') continue;
      const at = spot(p);
      // O sinal da missão fica acima da pessoa, e o ponto do jogador se apoia na ponta, como no mapa.
      if (p.kind === 'quest') pin(COLUMN.quest, { x: at.x, y: at.y - 10 * u }); else if (p.kind === 'marker') pin(COLUMN[p.marker?.kind ?? 'flag'], at, true); else pin(COLUMN[p.kind], at);
    }
    for (const f of r.foes) {
      const at = spot(f);
      if (!inside(at, 12 * u)) continue;
      if (f.rank === 'boss') { pin(COLUMN.danger, at); continue; }
      this.foe(at, f.rank === 'elite');
    }
    if (goal) pin(COLUMN.guide, goal);
    ctx.save();
    ctx.translate(Math.round(me.x), Math.round(me.y));
    ctx.rotate(r.facing + Math.PI / 2);
    pin(COLUMN.player, { x: 0, y: 0 });
    ctx.restore();
    if (this.from !== this.to && now - this.since < SAMPLE_MS) this.redraw();
    else this.from = this.to;
  };

  private foe(p: { x: number; y: number }, elite: boolean): void {
    const { ctx, unit: u } = this, s = elite ? 9 * u : 7 * u, box = (side: number, color: string) => { ctx.fillStyle = color; ctx.fillRect(-side / 2, -side / 2, side, side); };
    ctx.save();
    ctx.translate(Math.round(p.x) + (elite ? 0 : u / 2), Math.round(p.y) + (elite ? 0 : u / 2));
    if (elite) ctx.rotate(Math.PI / 4);
    box(s + 3 * u, '#14100f');
    box(s, elite ? '#ffb13d' : '#ff6a4d');
    ctx.restore();
  }

  /** Linha até o destino, por baixo dos sinais. */
  private way(me: { x: number; y: number }, to: { x: number; y: number }): void {
    const { ctx, unit: u } = this, d = Math.hypot(to.x - me.x, to.y - me.y), a = 11 * u, b = d - 9 * u;
    if (b <= a) return;
    const x = (to.x - me.x) / d, y = (to.y - me.y) / d;
    ctx.beginPath(); ctx.moveTo(me.x + x * a, me.y + y * a); ctx.lineTo(me.x + x * b, me.y + y * b);
    ctx.strokeStyle = 'rgb(20 16 15 / 0.75)'; ctx.lineWidth = 5 * u; ctx.stroke();
    ctx.setLineDash([7 * u, 5 * u]);
    ctx.strokeStyle = '#ffd07a'; ctx.lineWidth = 3 * u; ctx.stroke();
    ctx.setLineDash([]);
  }
}

/** Mapa em volta do jogador. É a única parte do HUD que recebe o mouse: clicar abre o mapa, a roda aproxima. */
export const Minimap = memo(function Minimap() {
  const canvas = useRef<HTMLCanvasElement>(null), spun = useRef(0);
  useEffect(() => {
    const el = canvas.current;
    if (!el) return;
    const d = new Drawing(el), now = useUi.getState();
    d.setZoom(now.settings.minimapZoom);
    d.show(now.radar);
    const size = new ResizeObserver(() => d.resize());
    size.observe(el);
    const stop = useUi.subscribe((s, prev) => {
      if (s.radar !== prev.radar) d.show(s.radar);
      if (s.settings !== prev.settings) d.setZoom(s.settings.minimapZoom);
    });
    return () => { stop(); size.disconnect(); d.destroy(); };
  }, []);
  const wheel = (e: React.WheelEvent) => {
    if (Math.sign(e.deltaY) !== Math.sign(spun.current)) spun.current = 0;
    spun.current += e.deltaMode === 0 ? e.deltaY : e.deltaY * 40;
    if (Math.abs(spun.current) < WHEEL) return;
    const s = useUi.getState();
    s.updateSettings({ minimapZoom: stepZoom(s.settings.minimapZoom, -spun.current) });
    spun.current = 0;
  };
  // Pelo teclado, o mapa é a tecla M. Sem o foco aqui, Enter e Espaço continuam sendo do jogo.
  return (
    <button type="button" className="minimapa" tabIndex={-1} aria-label="Abrir o mapa" onMouseDown={(e) => e.preventDefault()} onClick={() => useUi.getState().openPanel('map')} onWheel={wheel}>
      <canvas ref={canvas} aria-hidden="true" />
    </button>
  );
});

/** Nome do lugar e, se houver, o destino. */
export function PlacePlate() {
  const name = useUi((s) => s.radar?.name ?? ''), to = useUi((s) => (s.radar?.guide ? s.radar.guide.name || 'Destino' : '')), via = useUi((s) => s.radar?.guide?.via ?? '');
  const far = useUi((s) => (s.radar?.guide && !s.radar.guide.via ? formatSteps(s.radar.guide.distance) : ''));
  return (
    <div className="solto placa lugar">
      <h2>{name}</h2>
      {to && <p><Mini id="seguir" /><span className="corta">{to}</span>{far && <span className="longe">{far}</span>}</p>}
      {to && via && <p className="via"><span className="corta">Por {via}</span></p>}
    </div>
  );
}
