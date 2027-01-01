import { create } from 'zustand';
import type { AttributeId, ClassId, Gender, ItemKind, MarkerKind, RarityId, SlotId, QuickSlots, WeaponId } from '../shared/types';
import type { Look } from '../shared/wardrobe/names';
import { saves, type SaveFile } from '../services/save';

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

export interface StatChange { label: string; text: string; better: boolean }
export interface ItemView {
  uid: number; name: string; base: string; /** Posição na folha de equipamentos. */ art: number; kind: ItemKind; rarity: RarityId; rarityName: string; level: number;
  main: string; lines: string[]; unique: string | null; worth: number;
  /** Nível alto demais para vestir agora. */
  locked: boolean;
  /** Peça acima do nível de quem já ascendeu: vale como se fosse deste nível. */
  capped: number | null;
  /** Comparação com o que está vestido em cada lugar possível; vazio no que já está vestido. */
  compare: { slot: SlotId; against: string | null; changes: StatChange[]; /** Soma geral: positivo melhora. */ gain: number }[];
}
export interface StackView { id: string; name: string; icon: string; text: string; amount: number }
export interface AttributeView { id: AttributeId; name: string; total: number; base: number; gear: number; text: string }
/** Retrato do personagem para as telas de mochila e atributos. */
export interface HeroView {
  level: number; freePoints: number; spent: number; attributes: AttributeView[]; stats: { label: string; value: string }[];
  gear: Partial<Record<SlotId, ItemView>>; /** Folhas do vestuário para o que está vestido. */ look: Look; bag: ItemView[]; bagSize: number; stacks: StackView[]; coins: number; current: WeaponId; quick: QuickSlots;
  ascension: { count: number; max: number; ready: boolean; attributes: number; xp: number; perks: { name: string; text: string }[] };
}
export type HeroRequest =
  | { type: 'skill'; weapon: WeaponId; slot: 0 | 1 | 2 | 3; skillId: string }
  | { type: 'quick'; key: 0 | 1 | 2; weapon: WeaponId } | { type: 'ascend' }
  | { type: 'equip'; uid: number; slot?: SlotId } | { type: 'unequip'; slot: SlotId } | { type: 'dismantle'; uids: number[] }
  | { type: 'warp'; map: string; stone: string } | { type: 'accept' | 'finish'; quest: string } | { type: 'buyItem'; uid: number } | { type: 'upgrade'; uid: number } | { type: 'buyStack'; id: string; amount: number } | { type: 'sellStack'; id: string; amount: number }
  | { type: 'addMarker'; map: string; /** De 0 a 1, no tamanho do mapa. */ x: number; y: number; kind: MarkerKind; name: string; /** Já segue para lá. */ follow: boolean }
  | { type: 'editMarker'; id: number; name?: string; kind?: MarkerKind } | { type: 'removeMarker'; id: number }
  /** Escolhe um destino (0 a 1) ou, com null, para de seguir. */
  | { type: 'guide'; to: { map: string; x: number; y: number; name: string; marker: number | null } | null }
  | { type: 'spend'; attribute: AttributeId; points: number } | { type: 'resetPoints' };
/** Telas que param o jogo e se fecham com a própria tecla. */
export type Panel = 'skills' | 'bag' | 'hero' | 'quests' | 'map' | 'talk' | 'document' | 'reward';

export interface GoalView { text: string; have: number; need: number; done: boolean }
export interface QuestView { id: string; title: string; level: number; contract: boolean; stage: 'open' | 'active' | 'ready' | 'done'; giver: string; receiver: string; where: string; text: string; goals: GoalView[]; rewards: string[]; /** Entre elas há uma peça, que ocupa a mochila. */ gear: boolean; /** Missão que se perde ao aceitar esta. */ closes: string | null; /** O que muda no mundo depois. */ effect: string | null }
/** Peça vestida que o ferreiro pode melhorar; sem custo, já chegou ao limite. */
export interface UpgradeView { item: ItemView; plus: number; max: number; cost: { coins: number; material: string; icon: string; amount: number; have: number; from: string; to: string; what: string } | null }
export interface ShopView { kind: 'smith' | 'apothecary'; coins: number; items: (ItemView & { price: number })[]; goods: (StackView & { price: number })[]; buys: (StackView & { value: number })[]; upgrades: UpgradeView[]; bagFull: boolean }
export interface TalkView { id: string; name: string; title: string; /** Missão que já abre no lugar da fala. */ first: string | null; line: string; quests: QuestView[]; shop: ShopView | null; bagFull: boolean }
/** Missão cumprida, com a recompensa a recolher. */
export interface RewardView { quest: QuestView; bagFull: boolean }
export interface DocumentView { id: string; title: string; author: string; text: string[] }
export interface JournalView { bagFull: boolean; quests: QuestView[]; documents: DocumentView[]; documentsTotal: number }
export interface MapPin { kind: 'player' | 'npc' | 'place' | 'portal' | 'quest' | 'stone' | 'marker'; name: string; /** De 0 a 1, no tamanho do mapa. */ x: number; y: number; /** Marco para onde dá para ir agora. */ warp?: { map: string; stone: string }; /** Marco ainda não encontrado: só o sinal, sem nome. */ unlit?: true; /** Só nos pontos marcados pelo jogador. */ marker?: { id: number; kind: MarkerKind } }
export interface MapView { id: string; name: string; levels: string; known: boolean; here: boolean; ratio: number; /** Em px do mundo; 32 px são um passo. */ width: number; height: number; pins: MapPin[]; /** Destino seguido, quando fica neste mapa. */ guide: { x: number; y: number; name: string; marker: number | null } | null }
/** O que o minimapa mostra, atualizado junto com o HUD. Posições de 0 a 1; distâncias em px do mundo. */
export interface RadarView {
  map: string; /** Lugar onde o jogador está; fora de todos, o nome do mapa. */ name: string; width: number; height: number;
  x: number; y: number; /** Para onde o personagem olha, em radianos (0 = leste, sentido horário). */ facing: number;
  pins: MapPin[]; foes: { x: number; y: number; rank: 'normal' | 'elite' | 'boss' }[];
  /** Para onde andar agora: o destino, ou a passagem que leva até ele (`via` = nome do próximo mapa). */
  guide: { name: string; x: number; y: number; distance: number; via: string | null } | null;
}
export interface PotionSlot { id: string; key: string; name: string; icon: string; amount: number; leftMs: number; totalMs: number }
export type Session = Pick<SaveFile, 'id' | 'createdAt' | 'playMs'> & { hero: SaveFile['hero'] | null };

export interface HudState {
  hp: number; maxHp: number;
  mana: number; maxMana: number;
  level: number; xp: number; xpToNext: number;
  ascension: number;
  coins: number;
  weapon: { id: WeaponId; name: string; icon: string; level: number; xp: number; /** 0 = nível máximo. */ xpToNext: number };
  /** Armas das teclas 1, 2 e 3. */
  arms: { id: WeaponId; icon: string; /** Desenho da arma vestida; nulo sem nenhuma. */ art: number | null; held: boolean }[];
  skills: SkillSlot[];
  potions: PotionSlot[];
  freePoints: number;
  /** Os nocivos vêm no fim. */
  effects: StatusEffect[];
  mapName: string;
  /** Chefe ou elite em luta. */
  boss: { name: string; level: number; hp: number; maxHp: number; marks: number[]; elite: boolean; /** No lugar do nível, para o que não é inimigo. */ note?: string } | null;
  /** Dica de quem está começando. */
  lesson: LessonId | null;
  /** O que a tecla G faz agora. */
  focus: string | null;
  tracker: { id: string; title: string; ready: string | null; goals: GoalView[] }[];
}

export const LESSONS = ['move', 'attack', 'dodge', 'potion'] as const;
export type LessonId = (typeof LESSONS)[number];
export interface Settings { volume: number; music: number; screenShake: boolean; damageNumbers: boolean; /** A seta liga sozinha quando uma missão é aceita. */ autoGuide: boolean; hints: boolean; /** Dicas já aprendidas, por qualquer personagem. */ taught: LessonId[]; /** Aproximação do minimapa. */ minimapZoom: MinimapZoom }
export type MinimapZoom = 0 | 1 | 2;

export interface UiStore {
  screen: Screen;
  loadingProgress: number;
  character: CharacterChoice | null;
  hud: HudState | null;
  radar: RadarView | null;
  paused: boolean;
  dead: boolean;
  /** O jogo para enquanto uma destas telas está aberta. */
  panel: Panel | null;
  heroView: HeroView | null;
  talk: TalkView | null;
  document: DocumentView | null;
  reward: RewardView | null;
  journal: JournalView | null;
  maps: MapView[];
  /** Personagem em jogo, para salvar; `hero` nulo é personagem novo. */
  session: Session | null;
  arsenal: ArsenalView | null;
  notice: Notice | null;
  /** Pedido da interface; o jogo observa, aplica e limpa. */
  heroRequest: HeroRequest | null;
  request(r: HeroRequest): void;
  setPanel(panel: Panel | null): void;
  /** Tela pedida por um clique no HUD: o jogo a abre como faria pela tecla, com os dados em dia. */
  panelRequest: Panel | null;
  openPanel(panel: Panel): void;
  notify(title: string, text: string): void;
  /** Erro fatal legível; a interface mostra uma tela com opção de recarregar. */
  fatalError: string | null;
  /** Painel de ajuste de combate (F1) e métricas (F3). */
  devPanel: boolean;
  fps: number;
  settings: Settings;
  goTo(screen: Screen): void;
  startGame(c: CharacterChoice): void;
  /** Abre um personagem salvo. */
  resumeGame(f: SaveFile): void;
  setPaused(p: boolean): void;
  /** Incrementado para pedir renascimento; o jogo observa. */
  respawnRequest: number;
  requestRespawn(): void;
  quitToTitle(): void;
  updateSettings(s: Partial<Settings>): void;
}

const SETTINGS_KEY = 'ashenfall.settings';
const defaults: Settings = { volume: 0.6, music: 0.5, screenShake: true, damageNumbers: true, autoGuide: true, hints: true, taught: [], minimapZoom: 1 };

function loadSettings(): Settings {
  try {
    const raw: unknown = JSON.parse(localStorage.getItem(SETTINGS_KEY) ?? '{}');
    const s = (raw && typeof raw === 'object' ? raw : {}) as Partial<Settings>;
    return {
      volume: typeof s.volume === 'number' && s.volume >= 0 && s.volume <= 1 ? s.volume : defaults.volume,
      music: typeof s.music === 'number' && s.music >= 0 && s.music <= 1 ? s.music : defaults.music,
      screenShake: typeof s.screenShake === 'boolean' ? s.screenShake : defaults.screenShake,
      damageNumbers: typeof s.damageNumbers === 'boolean' ? s.damageNumbers : defaults.damageNumbers,
      autoGuide: typeof s.autoGuide === 'boolean' ? s.autoGuide : defaults.autoGuide,
      hints: typeof s.hints === 'boolean' ? s.hints : defaults.hints,
      taught: Array.isArray(s.taught) ? LESSONS.filter((l) => s.taught?.includes(l)) : defaults.taught,
      minimapZoom: s.minimapZoom === 0 || s.minimapZoom === 2 ? s.minimapZoom : defaults.minimapZoom,
    };
  } catch {
    return defaults;
  }
}

/** Nada de um personagem passa para o seguinte. */
const FRESH = { character: null, session: null, loadingProgress: 0, paused: false, dead: false, hud: null, radar: null, panel: null, arsenal: null, heroView: null, talk: null, document: null, reward: null, journal: null, maps: [], heroRequest: null, panelRequest: null, notice: null };

export { saves };

export const useUi = create<UiStore>((set, get) => ({
  screen: 'title',
  loadingProgress: 0,
  character: null,
  hud: null,
  radar: null,
  paused: false,
  dead: false,
  panel: null,
  heroView: null,
  talk: null,
  document: null,
  reward: null,
  journal: null,
  maps: [],
  session: null,
  arsenal: null,
  notice: null,
  heroRequest: null,
  panelRequest: null,
  fatalError: null,
  devPanel: false,
  fps: 0,
  settings: loadSettings(),
  respawnRequest: 0,
  goTo: (screen) => set({ screen }),
  startGame: (character) => set({ ...FRESH, character, screen: 'loading', session: { id: crypto.randomUUID(), createdAt: Date.now(), playMs: 0, hero: null } }),
  resumeGame: (f) => set({ ...FRESH, character: f.character, screen: 'loading', session: { id: f.id, createdAt: f.createdAt, playMs: f.playMs, hero: f.hero } }),
  // Uma tela por vez: pausar (ou perder o foco da janela) fecha as outras.
  setPaused: (paused) => set(paused ? { paused, panel: null } : { paused }),
  setPanel: (panel) => set({ panel }),
  openPanel: (panelRequest) => set({ panelRequest }),
  request: (heroRequest) => set({ heroRequest }),
  notify: (title, text) => set({ notice: { id: (get().notice?.id ?? 0) + 1, title, text } }),
  requestRespawn: () => set({ respawnRequest: get().respawnRequest + 1 }),
  quitToTitle: () => set({ ...FRESH, screen: 'title' }),
  updateSettings: (s) => {
    const settings = { ...get().settings, ...s };
    try { localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings)); } catch { /* sem armazenamento: vale só nesta sessão */ }
    set({ settings });
  },
}));
