import Phaser from 'phaser';
import type { CharacterManifest } from '../../shared/types';
import type { Actor } from '../../sim/types';
import { angleToDir, lerp } from '../../shared/math';
import { chooseFrame, frameName } from './frame';

const CORPSE_FADE_FROM = 2000;

/** Desenha um ator. Só lê a simulação; nunca a altera. */
export class ActorView {
  private readonly shadow: Phaser.GameObjects.Image;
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

  constructor(scene: Phaser.Scene, readonly actor: Actor, private readonly m: CharacterManifest) {
    const { x, y } = actor.pos;
    this.shadow = scene.add.image(x, y, 'fx-shadow').setDepth(-1).setAlpha(0.42);
    this.shadow.setDisplaySize(actor.radius * 3.3, actor.radius * 1.7);
    this.body = scene.add.sprite(x, y, `${m.id}-body`).setOrigin(m.anchor.x, m.anchor.y);
    this.weapon = m.weapon ? scene.add.sprite(x, y, `${m.id}-weapon`).setOrigin(m.anchor.x, m.anchor.y) : null;
    this.bar = actor.kind === 'enemy' ? scene.add.graphics() : null;
  }

  flash(color: number, ms = 90): void { this.flashColor = color; this.flashMs = ms; }

  update(alpha: number, dtMs: number): void {
    const a = this.actor;
    const x = lerp(a.prev.x, a.pos.x, alpha), y = lerp(a.prev.y, a.pos.y, alpha);
    if (a.state === 'moving') this.travelled += Math.hypot(x - this.x, y - this.y);
    else this.travelled = 0;
    this.x = x; this.y = y;
    this.idleMs += dtMs;

    const { name, flip } = frameName(chooseFrame(a, this.m, { idleMs: this.idleMs, travelled: this.travelled }), angleToDir(a.facing));
    const depth = a.state === 'dead' ? y - 20 : y;
    const fade = a.state === 'dead' && a.kind === 'enemy' ? Phaser.Math.Clamp(1 - (a.stateMs - CORPSE_FADE_FROM) / 600, 0, 1) : 1;
    // Tremor só no desenho, durante a pausa de impacto.
    const shake = a.hitstopMs > 0 && a.state === 'hit' ? Math.sin(a.hitstopMs * 1.1) * 3 : 0;
    this.flashMs = Math.max(0, this.flashMs - dtMs);
    for (const s of [this.body, this.weapon]) {
      if (!s) continue;
      if (s.texture.has(name)) s.setFrame(name).setVisible(true);
      else s.setVisible(false);
      s.setFlipX(flip).setPosition(x + shake, y).setDepth(depth + (s === this.weapon ? 0.1 : 0)).setAlpha(fade);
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
    const want = ratio < 1 && a.state !== 'dead' ? 1 : 0;
    this.barShown += (want - this.barShown) * Math.min(1, dtMs / 120);
    // A perda aparece em claro e escorre em seguida: dá para ler o tamanho do golpe.
    this.barHp = Math.max(ratio, this.barHp - dtMs / 900);
    g.clear();
    if (this.barShown < 0.02) return;
    const w = 52, h = 5, top = y - 112;
    g.setDepth(90000).setAlpha(this.barShown);
    g.fillStyle(0x1b1714, 0.85).fillRect(x - w / 2 - 1.5, top - 1.5, w + 3, h + 3);
    g.fillStyle(0xe9d9a8, 0.9).fillRect(x - w / 2, top, w * this.barHp, h);
    g.fillStyle(0xb5452f, 1).fillRect(x - w / 2, top, w * ratio, h);
  }

  destroy(): void { this.shadow.destroy(); this.body.destroy(); this.weapon?.destroy(); this.bar?.destroy(); }
}
