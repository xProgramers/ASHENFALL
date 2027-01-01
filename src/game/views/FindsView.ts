import Phaser from 'phaser';
import { CHESTS, TRAILS, type BarrelDef, type SpotDef } from '../../data/world/finds';
import { angleTo, dist } from '../../shared/math';
import type { World } from '../../sim/world/World';
import { ART_SCALE } from '../world/tmj';
import { crispTexture, texOf } from '../world/WorldView';

const SHEET = 'finds', TURNS = 16;
/** Passo do rastro e quanto cada pé sai da linha. */
const STRIDE = 50, WIDTH = 11;

export const loadFinds = (scene: Phaser.Scene): unknown => scene.load.atlas(SHEET, 'assets/world/achados.png', 'assets/world/achados.json');
export const readyFinds = (scene: Phaser.Scene): void => crispTexture(scene, SHEET);

/** Baús, barris, objetos de missão e pegadas. */
export class FindsView {
  private readonly chests: { key: string; image: Phaser.GameObjects.Image; glow: Phaser.GameObjects.Image }[];
  private readonly barrels = new Map<BarrelDef, Phaser.GameObjects.Image>();
  private readonly spots = new Map<string, { def: SpotDef; image: Phaser.GameObjects.Image; glow: Phaser.GameObjects.Image }>();
  private prints: Phaser.GameObjects.Image[] = [];
  private trail = '';

  constructor(private readonly scene: Phaser.Scene, private readonly world: World) {
    this.chests = CHESTS.filter((c) => c.map === world.map.id).map((c) => ({ key: `${c.map}/${c.id}`, glow: this.glow(c.x, c.y), image: this.put(SHEET, 'bau', c.x, c.y) }));
    for (const b of world.barrels.keys()) this.barrels.set(b, this.put(texOf(world.map.id).props, b.look, b.x, b.y));
  }

  /** O pé do desenho fica um pouco abaixo do centro do corpo. */
  private put(sheet: string, frame: string, x: number, y: number): Phaser.GameObjects.Image { return this.scene.add.image(x, y + 14, sheet, frame).setOrigin(0.5, 1).setScale(ART_SCALE).setDepth(y); }
  private glow(x: number, y: number): Phaser.GameObjects.Image { return this.scene.add.image(x, y - 12, 'fx-glow').setTint(0xffe2a0).setBlendMode(Phaser.BlendModes.ADD).setDisplaySize(130, 100).setDepth(y - 1); }

  update(timeMs: number): void {
    const { world } = this, pulse = Math.sin(timeMs * 0.003);
    for (const c of this.chests) { const open = world.opened.has(c.key); c.image.setFrame(open ? 'bau-aberto' : 'bau'); c.glow.setVisible(!open).setAlpha(0.3 + 0.15 * pulse); }
    for (const [b, i] of this.barrels) if (!world.barrels.has(b)) { i.destroy(); this.barrels.delete(b); }
    const now = world.errands.spots();
    for (const s of now) if (!this.spots.has(s.id)) this.spots.set(s.id, { def: s, image: this.put(SHEET, s.look, s.x, s.y), glow: this.glow(s.x, s.y) });
    for (const [id, v] of this.spots) { if (now.includes(v.def)) v.glow.setAlpha(0.45 + 0.2 * pulse); else { v.image.destroy(); v.glow.destroy(); this.spots.delete(id); } }
    this.follow();
  }

  /** As pegadas já vencidas ficam, mais fracas: servem de caminho de volta. */
  private follow(): void {
    const [t] = this.world.errands.trails(), key = t ? `${t.id}/${t.n}` : '';
    if (key === this.trail) return;
    this.trail = key;
    for (const p of this.prints) p.destroy();
    this.prints = [];
    if (!t) return;
    const points = TRAILS[t.id]?.points ?? [];
    for (let i = 1; i <= Math.max(1, t.n); i++) {
      const a = points[i - 1], b = points[i];
      if (!a || !b) break;
      const ang = angleTo(a, b), long = dist(a, b), fresh = i >= t.n, turn = (Math.round((ang / (Math.PI * 2)) * TURNS) + TURNS) % TURNS;
      // Antes do primeiro ponto só se vê onde o rastro começa.
      for (let d = 0, n = 0; d < (t.n ? long : 120); d += STRIDE, n++) {
        const side = n % 2 ? WIDTH : -WIDTH;
        this.prints.push(this.scene.add.image(a.x + Math.cos(ang) * d - Math.sin(ang) * side, a.y + Math.sin(ang) * d + Math.cos(ang) * side, SHEET, `pegada-${turn}`).setScale(ART_SCALE).setDepth(-1.5).setAlpha(fresh ? 1 : 0.45));
      }
    }
  }
}
