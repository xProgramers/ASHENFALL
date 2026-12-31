import Phaser from 'phaser';
import { NPCS } from '../../data/world/npcs';
import { angleTo, angleToDir } from '../../shared/math';
import type { CharacterManifest, DocumentSpot, NpcSpot } from '../../shared/types';
import type { World } from '../../sim/world/World';
import { getManifest } from '../assets/characters';
import { ART_SCALE } from '../world/tmj';
import { texOf } from '../world/WorldView';
import { frameName } from './frame';

const TURN_RANGE = 190;
const MARK = { ready: { text: '?', color: '#ffd75e' }, open: { text: '!', color: '#ffd75e' }, active: { text: '?', color: '#aeb8ad' } } as const;

interface Person { spot: NpcSpot; m: CharacterManifest; body: Phaser.GameObjects.Sprite; shadow: Phaser.GameObjects.Image; name: Phaser.GameObjects.Text; mark: Phaser.GameObjects.Text }
interface Paper { spot: DocumentSpot; image: Phaser.GameObjects.Image; glow: Phaser.GameObjects.Image }

/** Moradores e papéis do mapa: parados, com o nome por perto e o sinal de missão. */
export class PeopleView {
  private readonly people: Person[];
  private readonly papers: Paper[];

  constructor(scene: Phaser.Scene, private readonly world: World) {
    const label = (x: number, y: number, size: number, color: string) => scene.add.text(x, y, '', { fontFamily: size > 20 ? 'Grenze, Georgia, serif' : 'Alegreya Sans, sans-serif', fontStyle: '700', fontSize: size, color, stroke: '#1b1714', strokeThickness: 5, resolution: 2 }).setOrigin(0.5, 1).setDepth(90001);
    this.people = world.map.npcs.map((spot) => {
      const id = NPCS[spot.id]?.sprite ?? 'npc-maeve', m = getManifest(scene, id);
      return {
        spot, m, shadow: scene.add.image(spot.x, spot.y, 'fx-shadow').setDepth(-1).setAlpha(0.42).setDisplaySize(48, 24),
        body: scene.add.sprite(spot.x, spot.y, `${id}-body`).setOrigin(m.anchor.x, m.anchor.y).setScale(ART_SCALE).setDepth(spot.y),
        name: label(spot.x, spot.y - 84, 17, '#f3ead2').setText(NPCS[spot.id]?.name ?? spot.id), mark: label(spot.x, spot.y - 100, 40, '#ffd75e'),
      };
    });
    this.papers = world.map.documents.filter((d) => !world.documents.has(d.id)).map((spot) => ({
      spot, glow: scene.add.image(spot.x, spot.y - 8, 'fx-glow').setTint(0xffe2a0).setBlendMode(Phaser.BlendModes.ADD).setDisplaySize(90, 70).setDepth(spot.y - 1),
      image: scene.add.image(spot.x, spot.y, texOf(world.map.id).props, 'papel').setOrigin(0.5, 0.7).setScale(ART_SCALE).setDepth(spot.y),
    }));
  }

  update(timeMs: number): void {
    const p = this.world.player;
    for (const [i, n] of this.people.entries()) {
      const clip = n.m.clips.idle, near = Phaser.Math.Distance.Between(p.pos.x, p.pos.y, n.spot.x, n.spot.y) < TURN_RANGE;
      const f = frameName({ clip: 'idle', index: clip ? Math.floor((timeMs / 1000 + i * 0.37) * clip.fps) % clip.frames : 0 }, angleToDir(near ? angleTo(n.spot, p.pos) : n.spot.facing));
      n.body.setFrame(f.name).setFlipX(f.flip);
      const stage = this.world.quests.of(n.spot.id)[0]?.stage;
      n.mark.setVisible(!!stage).setY(n.spot.y - 98 + Math.sin(timeMs * 0.004 + i) * 3);
      if (stage) n.mark.setText(MARK[stage].text).setColor(MARK[stage].color);
    }
    for (const d of this.papers) {
      const there = !this.world.documents.has(d.spot.id);
      d.image.setVisible(there).setY(d.spot.y - 3 + Math.sin(timeMs * 0.003) * 2);
      d.glow.setVisible(there).setAlpha(0.4 + 0.2 * Math.sin(timeMs * 0.003));
    }
  }
}
