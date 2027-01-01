import type { Vec2 } from '../../shared/types';
import type { Panel } from '../../ui/store';
import { NO_COMMAND, type PlayerCommand } from '../../sim/types';

export type GameAction =
  | 'up' | 'down' | 'left' | 'right' | 'run' | 'skill1' | 'skill2' | 'skill3' | 'skill4' | 'dodge' | 'block' | 'attack' | 'target'
  | 'weapon1' | 'weapon2' | 'weapon3' | 'potionHealth' | 'potionMana' | 'skills' | 'bag' | 'hero' | 'quests' | 'map' | 'interact' | 'skipHints' | 'menu' | 'zoomIn' | 'zoomOut' | 'tuning' | 'metrics';

/** Teclas por posição física (code), para funcionar em qualquer layout. Remapear = trocar esta tabela. */
export const DEFAULT_BINDINGS: Record<GameAction, readonly string[]> = {
  up: ['KeyW', 'ArrowUp'], down: ['KeyS', 'ArrowDown'], left: ['KeyA', 'ArrowLeft'], right: ['KeyD', 'ArrowRight'], run: ['KeyX'],
  skill1: ['KeyQ'], skill2: ['KeyE'], skill3: ['KeyR'], skill4: ['KeyF'],
  dodge: ['ShiftLeft', 'ShiftRight'], block: ['Mouse2', 'Space'], attack: ['Mouse0'], target: ['Tab'],
  weapon1: ['Digit1', 'Numpad1'], weapon2: ['Digit2', 'Numpad2'], weapon3: ['Digit3', 'Numpad3'], potionHealth: ['Digit4', 'Numpad4'], potionMana: ['Digit5', 'Numpad5'],
  skills: ['KeyK'], bag: ['KeyI', 'KeyB'], hero: ['KeyC'],
  quests: ['KeyJ'], map: ['KeyM'], interact: ['KeyG'], skipHints: ['KeyH'],
  zoomIn: ['Equal', 'NumpadAdd'], zoomOut: ['Minus', 'NumpadSubtract'],
  menu: ['Escape'], tuning: ['F1'], metrics: ['F3'],
};

const WEAPONS = ['weapon1', 'weapon2', 'weapon3'] as const;
const SKILLS = ['skill1', 'skill2', 'skill3', 'skill4'] as const;

export class InputController {
  /** Posição do cursor em px da janela. */
  readonly pointer: Vec2 = { x: innerWidth / 2, y: innerHeight / 2 };
  onMenu: () => void = () => {};
  onPanel: (p: Panel) => void = () => {};
  onInteract: () => void = () => {};
  onSkipHints: () => void = () => {};
  /** Aproxima (1) ou afasta (-1) o minimapa. */
  onZoom: (step: 1 | -1) => void = () => {};
  onTuning: () => void = () => {};
  onMetrics: () => void = () => {};
  /** Com a interface por cima (pausa, morte), o jogo ignora comandos, mas segue anotando as teclas seguradas. */
  enabled = true;
  private sprinting = false;
  private readonly held = new Set<string>();
  private readonly pressed = new Set<GameAction>();
  private readonly byCode = new Map<string, GameAction>();
  private readonly abort = new AbortController();

  constructor(private readonly surface: HTMLElement, bindings = DEFAULT_BINDINGS) {
    for (const [action, codes] of Object.entries(bindings)) for (const c of codes) this.byCode.set(c, action as GameAction);
    const opt = { signal: this.abort.signal };
    window.addEventListener('keydown', (e) => {
      const a = this.byCode.get(e.code);
      if (!a || e.ctrlKey || e.metaKey || e.altKey) return;
      if (a === 'menu' || a === 'tuning' || a === 'metrics') {
        e.preventDefault();
        if (!e.repeat) (a === 'menu' ? this.onMenu : a === 'tuning' ? this.onTuning : this.onMetrics)();
        return;
      }
      if (e.target instanceof HTMLInputElement) return;
      if (a === 'interact') { if (!e.repeat) this.onInteract(); return; }
      if (a === 'skipHints') { if (!e.repeat && this.enabled) this.onSkipHints(); return; }
      if (a === 'skills' || a === 'bag' || a === 'hero' || a === 'quests' || a === 'map') { if (!e.repeat) this.onPanel(a); return; }
      // Com uma tela aberta, estas teclas são dela (o mapa as usa).
      if (a === 'zoomIn' || a === 'zoomOut') { if (this.enabled) this.onZoom(a === 'zoomIn' ? 1 : -1); return; }
      if (this.enabled) e.preventDefault();
      if (!e.repeat) this.down(e.code);
    }, opt);
    window.addEventListener('keyup', (e) => this.held.delete(e.code), opt);
    window.addEventListener('pointermove', (e) => { this.pointer.x = e.clientX; this.pointer.y = e.clientY; }, opt);
    // mousedown, e não pointerdown: o segundo botão não gera outro pointerdown com o primeiro já apertado.
    this.surface.addEventListener('mousedown', (e) => this.down(`Mouse${e.button}`), opt);
    window.addEventListener('mouseup', (e) => this.held.delete(`Mouse${e.button}`), opt);
    window.addEventListener('contextmenu', (e) => e.preventDefault(), opt);
    // Sem isto, soltar a tecla fora da janela deixaria o personagem andando sozinho.
    window.addEventListener('blur', () => this.release(), opt);
  }

  private down(code: string): void {
    const a = this.byCode.get(code);
    if (!a) return;
    this.held.add(code);
    if (this.enabled) this.pressed.add(a);
  }

  release(): void { this.held.clear(); this.pressed.clear(); this.sprinting = false; }

  private isHeld(a: GameAction): boolean {
    for (const c of this.held) if (this.byCode.get(c) === a) return true;
    return false;
  }

  /** Comando do passo. Os "acabou de apertar" valem para um único passo da simulação. */
  consume(aim: Vec2): PlayerCommand {
    if (!this.enabled) { this.pressed.clear(); return { ...NO_COMMAND, aim }; }
    const axis = (neg: GameAction, pos: GameAction) => (this.isHeld(pos) ? 1 : 0) - (this.isHeld(neg) ? 1 : 0);
    const slot = SKILLS.findIndex((s) => this.pressed.has(s));
    const moving = this.isHeld('left') || this.isHeld('right') || this.isHeld('up') || this.isHeld('down');
    // A tecla de correr liga e desliga; parar de andar também desliga.
    if (this.pressed.has('run')) this.sprinting = !this.sprinting;
    if (!moving) this.sprinting = false;
    const arm = WEAPONS.findIndex((w) => this.pressed.has(w));
    const cmd: PlayerCommand = {
      move: { x: axis('left', 'right'), y: axis('up', 'down') }, aim,
      attack: this.isHeld('attack'), block: this.isHeld('block'), sprint: this.sprinting || this.isHeld('dodge'),
      attackPressed: this.pressed.has('attack'), dodgePressed: this.pressed.has('dodge'), targetPressed: this.pressed.has('target'),
      skillPressed: slot < 0 ? null : (slot as 0 | 1 | 2 | 3),
      weaponPressed: arm < 0 ? null : (arm as 0 | 1 | 2),
      potionPressed: this.pressed.has('potionHealth') ? 'potion-health' : this.pressed.has('potionMana') ? 'potion-mana' : null,
    };
    this.pressed.clear();
    return cmd;
  }

  destroy(): void { this.abort.abort(); }
}
