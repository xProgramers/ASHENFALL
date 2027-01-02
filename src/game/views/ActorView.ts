import { COLD } from '../effects/Effects';
import Phaser from 'phaser';
import type { CharacterManifest, WeaponId } from '../../shared/types';
import type { Effects } from '../effects/Effects';
import type { Actor } from '../../sim/types';
import type { EnemyDef } from '../../data/schema';
import { lerp } from '../../shared/math';
import { ART_SCALE } from '../world/tmj';
import type { HeroSkin } from '../assets/HeroSkin';
import type { LayerId } from '../../shared/wardrobe/tailor';
import { choosePose } from './pose';

const CORPSE_FADE_FROM = 2000;
const FLINCH_MS = 110;
/** Altura da barra de vida sobre os pés, por desenho. */
const HEAD: Record<string, number> = { slime: 50, lobo: 62, javali: 60, cavaleiro: 128, aranha: 62, sapo: 58, morvana: 140 };

/** Desenha um ator. Só lê a simulação; nunca a altera. */
export class ActorView {
  private readonly shadow: Phaser.GameObjects.Image;
  private readonly legs: Phaser.GameObjects.Sprite | null;
  private readonly body: Phaser.GameObjects.Sprite;
  private readonly weapon: Phaser.GameObjects.Sprite | null;
  /** Quadros ao longo da ação, para o rastro de vultos. */
  private ghostMs = 0;
  private readonly bar: Phaser.GameObjects.Graphics | null;
  private readonly level: Phaser.GameObjects.Text | null;
  private idleMs = Math.random() * 2000;
  private travelled = 0;
  private readonly size: number;
  private readonly tint: number | null;
  private flashMs = 0;
  private flinchMs = 0;
  private flinchAngle = 0;
  private flashColor = 0xffffff;
  private barShown = 0;
  private barHp = 1;
  x = 0;
  y = 0;

  constructor(scene: Phaser.Scene, readonly actor: Actor, private readonly m: CharacterManifest, private readonly targeted: () => boolean, private readonly weaponId: () => WeaponId, private readonly fx: Effects, def: EnemyDef | null = null, private readonly skin: HeroSkin | null = null, /** A arma está à mostra? O livro só sai para lutar. */ private readonly armed: () => boolean = () => true) {
    const { x, y } = actor.pos;
    this.size = def?.look?.scale ?? 1; this.tint = def?.look?.tint ?? null;
    const title = def && def.rank === 'elite' ? `${actor.level}  ${def.name}` : `${actor.level}`;
    this.shadow = scene.add.image(x, y, 'fx-shadow').setDepth(-1).setAlpha(0.42);
    this.shadow.setDisplaySize(actor.radius * 2.7, actor.radius * 1.4);
    const layer = (id: LayerId) => scene.add.sprite(x, y, skin?.key(id) ?? `${m.id}-${id}`).setOrigin(m.anchor.x, m.anchor.y).setScale(ART_SCALE * this.size);
    this.legs = skin ? layer('legs') : null;
    this.body = layer('body');
    this.weapon = skin ? layer(weaponId()) : null;
    // O chefe tem a barra no alto da tela.
    this.bar = actor.kind === 'enemy' && def?.rank !== 'boss' ? scene.add.graphics() : null;
    this.level = actor.kind === 'enemy' ? scene.add.text(x, y, title, { fontFamily: 'Alegreya Sans, sans-serif', fontStyle: '700', fontSize: 15, color: '#f3ead2', stroke: '#1b1714', strokeThickness: 4, resolution: 2 }).setOrigin(1, 0.5).setVisible(false) : null;
  }

  /** Sobressalto de quem levou o golpe e não parou. */
  flinch(angle: number): void { this.flinchMs = FLINCH_MS; this.flinchAngle = angle; }
  flash(color: number, ms = 90): void { this.flashColor = color; this.flashMs = ms; }

  /** Passa às texturas do que o herói veste agora, no mesmo quadro: vale também com o jogo parado. */
  dress(): void {
    if (!this.skin) return;
    for (const [s, id] of [[this.legs, 'legs'], [this.body, 'body'], [this.weapon, this.weaponId()]] as const) {
      const key = this.skin.key(id);
      if (!s || s.texture.key === key) continue;
      // Sem a folha ou o quadro, some; o próximo `update` decide de novo.
      const frame = s.frame.name, known = key !== null && s.scene.textures.get(key).has(frame);
      if (key === null) s.setTexture('__DEFAULT'); else s.setTexture(key, known ? frame : undefined);
      if (!known) s.setVisible(false);
    }
  }

  update(alpha: number, dtMs: number): void {
    const a = this.actor;
    const x = lerp(a.prev.x, a.pos.x, alpha), y = lerp(a.prev.y, a.pos.y, alpha);
    if (a.state === 'moving' || a.state === 'blocking' || (a.action && a.running)) this.travelled += Math.hypot(x - this.x, y - this.y);
    else this.travelled = 0;
    this.x = x; this.y = y;
    this.idleMs += dtMs;

    const act = a.action, spinning = act?.phase === 'active' && act.def.spin;
    const shown = spinning ? { ...a, facing: act.angle + (act.phaseMs / act.def.activeMs) * Math.PI * 2 } : a;
    this.dress();
    const pose = choosePose(shown, this.m, { idleMs: this.idleMs, travelled: this.travelled });
    const sx = pose.shift.x * ART_SCALE, sy = pose.shift.y * ART_SCALE;
    const depth = a.state === 'dead' ? y - 20 : y;
    const fade = a.state === 'dead' && a.kind === 'enemy' ? Phaser.Math.Clamp(1 - (a.stateMs - CORPSE_FADE_FROM) / 600, 0, 1) : 1;
    // Tremor só no desenho, durante a pausa de impacto.
    const shake = a.hitstopMs > 0 && a.state === 'hit' ? Math.sin(a.hitstopMs * 1.1) * 3 : 0;
    this.flashMs = Math.max(0, this.flashMs - dtMs);
    this.flinchMs = Math.max(0, this.flinchMs - dtMs);
    const jolt = (this.flinchMs / FLINCH_MS) * 4, jx = Math.cos(this.flinchAngle) * jolt, jy = Math.sin(this.flinchAngle) * jolt;
    for (const [s, part, dx, dy, above] of [[this.legs, pose.legs, 0, 0, 0], [this.body, pose.body, sx, sy, 0.05], [this.weapon, pose.body, sx, sy, 0.1]] as const) {
      if (!s) continue;
      if (!part || !s.texture.has(part.name) || (s === this.weapon && !this.armed())) { s.setVisible(false); continue; }
      s.setFrame(part.name).setVisible(true).setFlipX(part.flip).setPosition(x + shake + jx + dx, y + jy + dy).setDepth(depth + above).setAlpha(fade);
      if (this.flashMs <= 0 && a.slow && COLD.test(a.slow.by)) { s.setTint(0x16345c).setTintMode(Phaser.TintModes.ADD); continue; }
      if (this.flashMs > 0) s.setTint(this.flashColor).setTintMode(Phaser.TintModes.ADD);
      else if (this.tint !== null) s.setTint(this.tint).setTintMode(Phaser.TintModes.MULTIPLY);
      else s.clearTint().setTintMode(Phaser.TintModes.MULTIPLY);
    }
    // Investida, salto e esquiva deixam vultos para trás.
    const dashing = a.state === 'dodging' || (act?.phase === 'active' && Math.abs(act.def.lunge) > 150);
    if (dashing && a.kind === 'player' && (this.ghostMs -= dtMs) <= 0) {
      this.ghostMs = 40;
      for (const s of [this.legs, this.body]) if (s?.visible) this.fx.ghost(s, a.state === 'dodging' ? 0x7fa9b8 : act?.def.evades ? 0x83cdb2 : 0xee5a3f);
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
    this.level?.setVisible(this.barShown >= 0.02);
    if (this.barShown < 0.02) return;
    const w = 46, h = 5, top = y - (HEAD[a.sprite] ?? 82) * this.size;
    this.level?.setPosition(x - w / 2 - 4, top + 2).setDepth(90000).setAlpha(this.barShown);
    g.setDepth(90000).setAlpha(this.barShown);
    g.fillStyle(0x1b1714, 0.85).fillRect(x - w / 2 - 1.5, top - 1.5, w + 3, h + 3);
    g.fillStyle(0xe9d9a8, 0.9).fillRect(x - w / 2, top, w * this.barHp, h);
    g.fillStyle(0xb5452f, 1).fillRect(x - w / 2, top, w * ratio, h);
  }

  destroy(): void { this.shadow.destroy(); this.legs?.destroy(); this.body.destroy(); this.weapon?.destroy(); this.bar?.destroy(); this.level?.destroy(); }
}
