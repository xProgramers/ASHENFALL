import { useUi } from '../../ui/store';
import type { World } from '../../sim/world/World';

interface Knob { label: string; min: number; max: number; step: number; get: () => number; set: (v: number) => void }

/** Painel F1: altera os dados de combate da partida em curso, sem recarregar. */
export class TuningPanel {
  timeScale = 1;
  /** Altura do mundo visível: a mesma área em qualquer resolução. */
  viewHeight = 1120;
  private root: HTMLElement | null = null;

  constructor(private readonly world: World, private readonly onView: () => void) {}

  toggle(): void { if (this.root) this.destroy(); else this.open(); }
  destroy(): void { this.root?.remove(); this.root = null; }

  private knobs(): Knob[] {
    const d = this.world.data, p = d.player, [b1, b2] = d.weapons.sword.basicCombo, gob = d.enemies.goblin, smash = gob?.attacks[0]?.action;
    const k = (label: string, min: number, max: number, step: number, get: () => number, set: (v: number) => void): Knob => ({ label, min, max, step, get, set });
    const list = [
      k('Velocidade do jogo', 0.1, 1.5, 0.05, () => this.timeScale, (v) => { this.timeScale = v; }),
      k('Câmera: área visível', 800, 1600, 20, () => this.viewHeight, (v) => { this.viewHeight = v; this.onView(); }),
      k('Corrida', 120, 360, 5, () => p.runSpeed, (v) => { p.runSpeed = v; }),
      k('Aceleração', 600, 6000, 100, () => p.acceleration, (v) => { p.acceleration = v; }),
      k('Esquiva: distância', 80, 340, 5, () => p.dodge.distance, (v) => { p.dodge.distance = v; }),
      k('Esquiva: duração', 160, 600, 10, () => p.dodge.durationMs, (v) => { p.dodge.durationMs = v; p.dodge.invulnerableToMs = Math.round(v * 0.75); }),
      k('Janela de contra-ataque', 50, 400, 10, () => p.block.counterWindowMs, (v) => { p.block.counterWindowMs = v; }),
    ];
    if (b1 && b2) list.push(
      k('Corte: antecipação', 30, 300, 10, () => b1.windupMs, (v) => { b1.windupMs = b2.windupMs = v; }),
      k('Corte: recuperação', 60, 500, 10, () => b1.recoveryMs, (v) => { b1.recoveryMs = b2.recoveryMs = v; }),
      k('Corte: pausa de impacto', 0, 160, 5, () => b1.effect.hitstopMs, (v) => { b1.effect.hitstopMs = b2.effect.hitstopMs = v; }),
      k('Corte: empurrão', 0, 900, 10, () => b1.effect.knockback, (v) => { b1.effect.knockback = b2.effect.knockback = v; }),
    );
    if (gob && smash) list.push(
      k('Goblin: aviso do golpe', 200, 1200, 25, () => smash.windupMs, (v) => { smash.windupMs = v; }),
      k('Goblin: velocidade', 60, 300, 5, () => gob.runSpeed, (v) => { gob.runSpeed = v; }),
      k('Goblin: poder (novos)', 1, 60, 1, () => gob.power, (v) => { gob.power = v; }),
      k('Goblin: vida (novos)', 10, 400, 2, () => gob.hp, (v) => { gob.hp = v; }),
    );
    return list;
  }

  /** Cerca o jogador com goblins que não reaparecem. */
  private spawnHorde(count: number): void {
    const w = this.world, def = w.data.enemies.goblin, { x, y } = w.player.pos;
    if (!def) return;
    const area = { id: 'horda', enemyId: def.id, x, y, radius: 400, maxAlive: 0, respawnMs: 0 };
    for (let i = 0, placed = 0; placed < count && i < count * 8; i++) {
      const a = i * 2.4, r = 200 + i * 4, pos = { x: x + Math.cos(a) * r, y: y + Math.sin(a) * r };
      if (w.collision.overlaps(pos, def.radius)) continue;
      w.spawnEnemy(def, pos, area);
      placed++;
    }
  }

  private open(): void {
    const root = document.createElement('div');
    root.style.cssText = 'position:fixed;right:12px;top:64px;width:290px;max-height:calc(100vh - 84px);overflow:auto;padding:12px 14px;background:rgba(24,21,19,.94);color:#efe6d3;font:12px/1.35 system-ui;border:1px solid #5a4d3c;z-index:50;pointer-events:auto';
    const h = document.createElement('div');
    h.textContent = 'Ajuste de combate (F1). Vale só para esta partida.';
    h.style.cssText = 'font-weight:600;margin-bottom:8px';
    root.append(h);
    const knobs = this.knobs();
    for (const k of knobs) {
      const row = document.createElement('label'), value = document.createElement('b'), input = document.createElement('input');
      row.style.cssText = 'display:grid;grid-template-columns:1fr auto;gap:0 8px;margin:7px 0';
      Object.assign(input, { type: 'range', min: String(k.min), max: String(k.max), step: String(k.step) });
      input.value = String(k.get());
      input.style.cssText = 'grid-column:1/3;width:100%';
      value.textContent = String(k.get());
      input.oninput = () => { k.set(Number(input.value)); value.textContent = input.value; };
      // Devolve o teclado ao jogo ao soltar o controle.
      input.onchange = () => input.blur();
      row.append(k.label, value, input);
      root.append(row);
    }
    const copy = document.createElement('button');
    copy.textContent = 'Copiar valores';
    copy.style.cssText = 'width:100%;padding:7px;margin-top:6px;background:#3b3228;color:inherit;border:1px solid #6b5c47;cursor:pointer';
    copy.onclick = () => {
      const text = knobs.map((k) => `${k.label}: ${k.get()}`).join('\n');
      navigator.clipboard.writeText(text).then(() => { copy.textContent = 'Copiado'; }, () => { copy.textContent = 'Não foi possível copiar'; });
      copy.blur();
    };
    const horde = document.createElement('button');
    horde.textContent = 'Trazer 20 goblins (teste de FPS)';
    horde.style.cssText = copy.style.cssText;
    horde.onclick = () => { this.spawnHorde(20); useUi.setState({ devPanel: true }); horde.blur(); };
    const unlock = document.createElement('button');
    unlock.textContent = 'Liberar todas as habilidades';
    unlock.style.cssText = copy.style.cssText;
    unlock.onclick = () => { this.world.arsenal.unlockAll(); unlock.textContent = 'Habilidades liberadas. Abra com K'; unlock.blur(); };
    root.append(unlock, horde, copy);
    document.body.append(root);
    this.root = root;
  }
}
