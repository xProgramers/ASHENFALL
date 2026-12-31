import type { HeroState } from '../sim/progression/hero';
import type { World } from '../sim/world/World';
import { saves, useUi, type CharacterChoice, type Session } from '../ui/store';

/** Espera um pouco para juntar acontecimentos próximos numa gravação só. */
const GROUP_MS = 2000, EVERY_MS = 60000;

/** Salva o personagem sozinho: logo após algo importante, a cada minuto e ao sair. */
export class AutoSave {
  private dueMs: number | null = 0;
  private sinceMs = 0;
  private playMs: number;
  private failing = false;
  /** Já de saída para outro mapa: vale este retrato, e não o mundo que ficou para trás. */
  private moved: HeroState | null = null;

  constructor(private readonly world: World, private readonly session: Session, private readonly character: CharacterChoice) { this.playMs = session.playMs; }

  mark(): void { this.dueMs ??= GROUP_MS; }

  tick(dtMs: number): void {
    this.playMs += dtMs; this.sinceMs += dtMs;
    if (this.dueMs !== null) this.dueMs -= dtMs;
    if ((this.dueMs !== null && this.dueMs <= 0) || this.sinceMs >= EVERY_MS) this.flush();
  }

  private file() {
    return { id: this.session.id, createdAt: this.session.createdAt, playMs: Math.round(this.playMs), character: this.character, hero: this.moved ?? this.world.snapshot() };
  }

  /** Muda de mapa: salva já do outro lado e devolve a sessão para a cena seguinte. */
  travel(hero: HeroState): Session {
    this.moved = hero;
    this.flush();
    return { ...this.session, playMs: this.playMs, hero };
  }

  flush(): void {
    const f = this.file();
    this.dueMs = null; this.sinceMs = 0;
    saves.save(f).then(() => { this.failing = false; }, () => {
      // Tenta de novo no próximo ciclo; avisa uma vez por sequência de falhas.
      this.mark();
      if (!this.failing) useUi.getState().notify('Não foi possível salvar', 'Verifique o espaço em disco. O jogo vai continuar tentando.');
      this.failing = true;
    });
  }

  /** A janela está fechando: não dá para esperar. */
  flushNow(): void { saves.saveNow(this.file()); }
}
