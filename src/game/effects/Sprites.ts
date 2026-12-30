import Phaser from 'phaser';
import type { Vec2 } from '../../shared/types';
import { ART_SCALE } from '../world/tmj';

export const FX = 'fx';

export interface PlayOptions {
  /** Duração da animação inteira. Com `loop`, de cada volta. */
  ms?: number;
  /** Repete até `life` acabar ou `stop()` ser chamado. */
  loop?: boolean; life?: number;
  delay?: number; depth?: number; rot?: number; scale?: number; alpha?: number;
  flipX?: boolean; flipY?: boolean; originX?: number; originY?: number; tint?: number; add?: boolean;
  fadeIn?: number; fadeOut?: number;
  /** Posição a cada quadro, para o que acompanha alguém ou se move. `k`: fração da vida. */
  at?: (k: number) => Vec2;
  /** Profundidade pelo y do chão, somada a isto. */
  sort?: number;
  /** Começa a animação num ponto qualquer: vizinhos não batem juntos. */
  phase?: number;
  onEnd?: () => void;
}

export class Fx {
  age = 0;
  private stopping = -1;
  constructor(readonly img: Phaser.GameObjects.Image, readonly frames: string[], readonly o: PlayOptions, private x: number, private y: number) {}

  /** Encerra uma animação em laço, com o esmaecimento combinado. */
  stop(): void { if (this.stopping < 0) this.stopping = this.age; }

  /** Devolve `false` quando acabou. */
  step(dt: number): boolean {
    const { img, frames, o } = this, ms = o.ms ?? 400, out = o.fadeOut ?? 0;
    this.age += dt;
    if (this.age < 0) { img.setVisible(false); return true; }
    const life = o.life ?? (o.loop ? Infinity : ms), end = this.stopping >= 0 ? Math.min(life, this.stopping + out) : life;
    if (this.age >= end) return false;
    const t = this.age / ms, i = o.loop ? Math.floor((t + (o.phase ?? 0)) * frames.length) % frames.length : Math.min(frames.length - 1, Math.floor(t * frames.length));
    const p = o.at?.(life === Infinity ? 0 : this.age / life) ?? { x: this.x, y: this.y };
    const fade = Math.min(1, o.fadeIn ? this.age / o.fadeIn : 1, out ? (end - this.age) / out : 1);
    img.setFrame(frames[i] as string).setPosition(p.x, p.y).setAlpha((o.alpha ?? 1) * fade).setVisible(true);
    if (o.sort !== undefined) img.setDepth(p.y + o.sort);
    return true;
  }
}

/** Animações da folha de efeitos, com imagens reaproveitadas. */
export class Sprites {
  private readonly names = new Map<string, string[]>();
  private readonly live: Fx[] = [];
  private readonly pool: Phaser.GameObjects.Image[] = [];

  constructor(private readonly scene: Phaser.Scene) {
    for (const f of scene.textures.get(FX).getFrameNames()) {
      const n = f.slice(0, f.lastIndexOf('/')), l = this.names.get(n);
      if (l) l.push(f); else this.names.set(n, [f]);
    }
    for (const l of this.names.values()) l.sort();
  }

  has(name: string): boolean { return this.names.has(name); }

  play(name: string, x: number, y: number, o: PlayOptions = {}): Fx {
    const frames = this.names.get(name);
    if (!frames?.[0]) throw new Error(`Efeito "${name}" não existe na folha.`);
    const img = this.pool.pop() ?? this.scene.add.image(0, 0, FX);
    img.setFrame(frames[0]).setOrigin(o.originX ?? 0.5, o.originY ?? 0.5).setScale((o.scale ?? 1) * ART_SCALE).setRotation(o.rot ?? 0)
      .setFlip(o.flipX ?? false, o.flipY ?? false).setDepth(o.depth ?? y).setBlendMode(o.add ? Phaser.BlendModes.ADD : Phaser.BlendModes.NORMAL).setVisible(false);
    if (o.tint === undefined) img.clearTint(); else img.setTint(o.tint);
    const f = new Fx(img, frames, o, x, y);
    f.age = -(o.delay ?? 0);
    this.live.push(f);
    return f;
  }

  update(dt: number): void {
    // De trás para a frente: um `onEnd` pode criar outros efeitos no fim da lista.
    for (let i = this.live.length - 1; i >= 0; i--) {
      const f = this.live[i] as Fx;
      if (f.step(dt)) continue;
      this.live.splice(i, 1);
      f.img.setVisible(false);
      this.pool.push(f.img);
      f.o.onEnd?.();
    }
  }

  get count(): number { return this.live.length; }
}
