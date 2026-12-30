import { create } from 'zustand';
import type { ClassId, Gender, WeaponId } from '../shared/types';

/** Única ponte entre React e jogo. O jogo escreve o HUD; a interface chama ações. */
export type Screen = 'title' | 'create' | 'loading' | 'game';

export interface CharacterChoice { name: string; gender: Gender; classId: ClassId }

export interface SkillSlot {
  key: 'Q' | 'E' | 'R' | 'F';
  /** null = espaço ainda bloqueado. */
  id: string | null;
  name: string;
  description: string;
  icon: string;
  manaCost: number;
  cooldownMs: number;
  cooldownLeftMs: number;
  /** Espera uma condição, como bloquear um golpe antes. */
  waiting?: boolean;
}

export interface SkillInfo { id: string; name: string; description: string; icon: string; manaCost: number; cooldownMs: number; unlock: number; unlocked: boolean }
export interface WeaponInfo { id: WeaponId; name: string; icon: string; level: number; xp: number; /** 0 = nível máximo. */ xpToNext: number; loadout: (string | null)[]; skills: SkillInfo[] }
export interface ArsenalView { current: WeaponId; weapons: WeaponInfo[] }
export interface Notice { id: number; title: string; text: string }

export interface StatusEffect { id: string; name: string; icon: string; leftMs: number; totalMs: number; harmful: boolean }

export interface HudState {
  hp: number; maxHp: number;
  mana: number; maxMana: number;
  level: number; xp: number; xpToNext: number;
  ascension: number;
  coins: number;
  weapon: { id: WeaponId; name: string; icon: string; level: number; xp: number; /** 0 = nível máximo. */ xpToNext: number };
  skills: SkillSlot[];
  effects: StatusEffect[];
  kills: number;
  mapName: string;
}

export interface Settings { volume: number; screenShake: boolean; damageNumbers: boolean }

export interface UiStore {
  screen: Screen;
  loadingProgress: number;
  character: CharacterChoice | null;
  hud: HudState | null;
  paused: boolean;
  dead: boolean;
  /** Tela de habilidades (K); o jogo para enquanto ela está aberta. */
  skillsOpen: boolean;
  arsenal: ArsenalView | null;
  notice: Notice | null;
  /** Pedido de troca de habilidade; o jogo observa, aplica e limpa. */
  equipRequest: { weapon: WeaponId; slot: 0 | 1 | 2 | 3; skillId: string } | null;
  setSkillsOpen(open: boolean): void;
  notify(title: string, text: string): void;
  /** Erro fatal legível; a interface mostra uma tela com opção de recarregar. */
  fatalError: string | null;
  /** Painel de ajuste de combate (F1) e métricas (F3). */
  devPanel: boolean;
  fps: number;
  settings: Settings;
  goTo(screen: Screen): void;
  startGame(c: CharacterChoice): void;
  setPaused(p: boolean): void;
  /** Incrementado para pedir renascimento; o jogo observa. */
  respawnRequest: number;
  requestRespawn(): void;
  quitToTitle(): void;
  updateSettings(s: Partial<Settings>): void;
}

const SETTINGS_KEY = 'ashenfall.settings';
const defaults: Settings = { volume: 0.6, screenShake: true, damageNumbers: true };

function loadSettings(): Settings {
  try {
    const raw: unknown = JSON.parse(localStorage.getItem(SETTINGS_KEY) ?? '{}');
    const s = (raw && typeof raw === 'object' ? raw : {}) as Partial<Settings>;
    return {
      volume: typeof s.volume === 'number' && s.volume >= 0 && s.volume <= 1 ? s.volume : defaults.volume,
      screenShake: typeof s.screenShake === 'boolean' ? s.screenShake : defaults.screenShake,
      damageNumbers: typeof s.damageNumbers === 'boolean' ? s.damageNumbers : defaults.damageNumbers,
    };
  } catch {
    return defaults;
  }
}

export const useUi = create<UiStore>((set, get) => ({
  screen: 'title',
  loadingProgress: 0,
  character: null,
  hud: null,
  paused: false,
  dead: false,
  skillsOpen: false,
  arsenal: null,
  notice: null,
  equipRequest: null,
  fatalError: null,
  devPanel: false,
  fps: 0,
  settings: loadSettings(),
  respawnRequest: 0,
  goTo: (screen) => set({ screen }),
  startGame: (character) => set({ character, screen: 'loading', loadingProgress: 0, paused: false, dead: false, hud: null, skillsOpen: false, arsenal: null, notice: null }),
  // Uma tela por vez: pausar (ou perder o foco da janela) fecha a de habilidades.
  setPaused: (paused) => set(paused ? { paused, skillsOpen: false } : { paused }),
  setSkillsOpen: (skillsOpen) => set({ skillsOpen }),
  notify: (title, text) => set({ notice: { id: (get().notice?.id ?? 0) + 1, title, text } }),
  requestRespawn: () => set({ respawnRequest: get().respawnRequest + 1 }),
  quitToTitle: () => set({ screen: 'title', character: null, hud: null, paused: false, dead: false, skillsOpen: false, arsenal: null, notice: null }),
  updateSettings: (s) => {
    const settings = { ...get().settings, ...s };
    try { localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings)); } catch { /* sem armazenamento: vale só nesta sessão */ }
    set({ settings });
  },
}));
