import Phaser from 'phaser';
import type { CharacterManifest } from '../../shared/types';
import type { Actor } from '../../sim/types';
import { lerp } from '../../shared/math';
import { ART_SCALE } from '../world/tmj';
import { choosePose } from './pose';

const CORPSE_FADE_FROM = 2000;

/** Desenha um ator. Só lê a simulação; nunca a altera. */
export class ActorView {
  private readonly shadow: Phaser.GameObjects.Image;
  private readonly legs: Phaser.GameObjects.Sprite | null;
  private readonly body: Phaser.GameObjects.Sprite;
  private readonly weapon: Phaser.GameObjects.Sprite | null;
  private readonly bar: Phaser.GameObjects.Graphics | null;
  private idleMs = Math.random() * 2000;
  private travelled = 0;
  private flashMs = 0;
  private flashColor = 0xffffff;
  private barShown = 0;
  private barHp = 1;
  x = 0;
  y = 0;

  constructor(scene: Phaser.Scene, readonly actor: Actor, private readonly m: CharacterManifest, private readonly targeted: () => boolean) {
    const { x, y } = actor.pos;
    this.shadow = scene.add.image(x, y, 'fx-shadow').setDepth(-1).setAlpha(0.42);
    this.shadow.setDisplaySize(actor.radius * 2.7, actor.radius * 1.4);
    const layer = (name: string) => scene.add.sprite(x, y, `${m.id}-${name}`).setOrigin(m.anchor.x, m.anchor.y).setScale(ART_SCALE);
    this.legs = m.legs ? layer('legs') : null;
    this.body = layer('body');
    this.weapon = m.weapon ? layer('weapon') : null;
    this.bar = actor.kind === 'enemy' ? scene.add.graphics() : null;
  }

  flash(color: number, ms = 90): void { this.flashColor = color; this.flashMs = ms; }

  update(alpha: number, dtMs: number): void {
    const a = this.actor;
    const x = lerp(a.prev.x, a.pos.x, alpha), y = lerp(a.prev.y, a.pos.y, alpha);
    if (a.state === 'moving' || (a.action && a.running)) this.travelled += Math.hypot(x - this.x, y - this.y);
    else this.travelled = 0;
    this.x = x; this.y = y;
    this.idleMs += dtMs;

    const pose = choosePose(a, this.m, { idleMs: this.idleMs, travelled: this.travelled });
    const sx = pose.shift.x * ART_SCALE, sy = pose.shift.y * ART_SCALE;
    const depth = a.state === 'dead' ? y - 20 : y;
    const fade = a.state === 'dead' && a.kind === 'enemy' ? Phaser.Math.Clamp(1 - (a.stateMs - CORPSE_FADE_FROM) / 600, 0, 1) : 1;
    // Tremor só no desenho, durante a pausa de impacto.
    const shake = a.hitstopMs > 0 && a.state === 'hit' ? Math.sin(a.hitstopMs * 1.1) * 3 : 0;
    this.flashMs = Math.max(0, this.flashMs - dtMs);
    for (const [s, part, dx, dy, above] of [[this.legs, pose.legs, 0, 0, 0], [this.body, pose.body, sx, sy, 0.05], [this.weapon, pose.body, sx, sy, 0.1]] as const) {
      if (!s) continue;
      if (!part || !s.texture.has(part.name)) { s.setVisible(false); continue; }
      s.setFrame(part.name).setVisible(true).setFlipX(part.flip).setPosition(x + shake + dx, y + dy).setDepth(depth + above).setAlpha(fade);
      if (this.flashMs > 0) s.setTint(this.flashColor).setTintMode(Phaser.TintModes.ADD);
      else s.clearTint().setTintMode(Phaser.TintModes.MULTIPLY);
    }
    this.shadow.setPosition(x, y).setAlpha(0.42 * fade);
    this.drawBar(x, y, dtMs);
  }

  private drawBar(x: number, y: number, dtMs: number): void {
    const a = this.actor, g = this.bar;
    if (!g) return;
    const ratio = a.hp / a.maxHp;
    const want = (ratio < 1 || this.targeted()) && a.state !== 'dead' ? 1 : 0;
    this.barShown += (want - this.barShown) * Math.min(1, dtMs / 120);
    // A perda aparece em claro e escorre em seguida: dá para ler o tamanho do golpe.
    this.barHp = Math.max(ratio, this.barHp - dtMs / 900);
    g.clear();
    if (this.barShown < 0.02) return;
    const w = 46, h = 5, top = y - 82;
    g.setDepth(90000).setAlpha(this.barShown);
    g.fillStyle(0x1b1714, 0.85).fillRect(x - w / 2 - 1.5, top - 1.5, w + 3, h + 3);
    g.fillStyle(0xe9d9a8, 0.9).fillRect(x - w / 2, top, w * this.barHp, h);
    g.fillStyle(0xb5452f, 1).fillRect(x - w / 2, top, w * ratio, h);
  }

  destroy(): void { this.shadow.destroy(); this.legs?.destroy(); this.body.destroy(); this.weapon?.destroy(); this.bar?.destroy(); }
}
