import Phaser from 'phaser';
import { wear, type Layer, type Outfit } from '../../services/wardrobe';
import type { WeaponId } from '../../shared/types';
import { FRAME } from '../../shared/wardrobe/format';
import { lookKey, type HeroId, type Look } from '../../shared/wardrobe/names';
import type { LayerId } from '../../shared/wardrobe/tailor';
import { crispTexture } from '../world/WorldView';

/** Texturas do herói com o que ele veste. Uma por jogo: atravessa a troca de mapa. O visual antigo fica até o novo estar inteiro. */
export class HeroSkin {
  private static readonly all = new WeakMap<Phaser.Game, HeroSkin>();
  static of(game: Phaser.Game): HeroSkin {
    let s = HeroSkin.all.get(game);
    if (!s) HeroSkin.all.set(game, (s = new HeroSkin(game)));
    return s;
  }

  /** Chamado com as texturas que vão sumir, já com as novas valendo: quem as usa troca agora. */
  onSwap: ((old: string[]) => void) | null = null;
  private readonly keys = new Map<LayerId, string>();
  /** Texturas da próxima aparência, à espera de corpo, pernas e arma em uso. */
  private readonly next = new Map<LayerId, string>();
  private readonly uploads: [LayerId, Layer][] = [];
  private readonly seen = new Set<LayerId>();
  private outfit: Outfit | null = null;
  private committed = false;
  private worn = '';
  private hand: WeaponId = 'sword';
  private made = 0;
  private stop: (() => void) | null = null;
  private waiting: ((ok: boolean) => void)[] = [];

  private constructor(private readonly game: Phaser.Game) {
    game.events.on(Phaser.Core.Events.STEP, this.upload, this);
    game.events.once(Phaser.Core.Events.DESTROY, () => { this.stop?.(); this.stop = null; this.onSwap = null; this.waiting = []; });
  }

  key(layer: LayerId): string | null { return this.keys.get(layer) ?? null; }

  /** Diz o que o herói veste. Sem mudança, não faz nada. */
  wear(hero: HeroId, look: Look, hand: WeaponId, belt: readonly WeaponId[]): void {
    const key = lookKey(hero, look);
    this.hand = hand;
    if (key === this.worn) return;
    this.worn = key;
    this.stop?.();
    this.uploads.length = 0; this.seen.clear(); this.outfit = null; this.committed = false;
    for (const k of this.next.values()) this.game.textures.remove(k);
    this.next.clear();
    this.stop = wear(hero, look, [hand, ...belt], (o) => this.arrived(o));
  }

  /** Avisa quando há o que desenhar; `false` se o vestuário não pôde ser lido. */
  whenReady(tell: (ok: boolean) => void): void { if (this.keys.has('body')) tell(true); else this.waiting.push(tell); }

  private arrived(o: Outfit | 'missing'): void {
    if (o === 'missing') { this.worn = ''; if (!this.keys.has('body')) this.answer(false); return; }
    this.outfit = o;
    for (const [id, layer] of Object.entries(o.parts) as [LayerId, Layer][]) if (!this.seen.has(id)) { this.seen.add(id); this.uploads.push([id, layer]); }
  }

  /** Uma textura por quadro do jogo, para o envio à placa não pesar. */
  private upload(): void {
    const job = this.uploads.shift();
    if (job) {
      const [id, { image, frames }] = job, key = `roupa-${id}-${++this.made}`, t = this.game.textures.create(key, image as unknown as HTMLImageElement, image.width, image.height);
      if (!t) return;
      for (const [name, f] of Object.entries(frames)) t.add(name, 0, f.x, f.y, f.w, f.h)?.setTrim(FRAME, FRAME, f.dx, f.dy, f.w, f.h);
      crispTexture(this.game, key);
      this.next.set(id, key);
    }
    if (!this.next.size) return;
    // Faltando uma folha, o pedido termina sem ela: o resto vale assim mesmo.
    const whole = this.next.has('body') && this.next.has('legs') && this.next.has(this.hand);
    if (this.committed || whole || (this.outfit?.done && !this.uploads.length)) this.swap();
  }

  private swap(): void {
    const old: string[] = [];
    for (const [id, key] of this.next) { const k = this.keys.get(id); if (k) old.push(k); this.keys.set(id, key); }
    this.next.clear(); this.committed = true;
    this.onSwap?.(old);
    for (const k of old) this.game.textures.remove(k);
    this.answer(true);
  }

  private answer(ok: boolean): void { for (const tell of this.waiting.splice(0)) tell(ok); }
}
