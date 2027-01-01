import type { HudState, RadarView, SkillSlot } from '../store';
import { useUi } from '../store';

/**
 * Dados de exemplo para ver a interface sem o jogo (só em desenvolvimento).
 * ?mock=flow começa no título; hud, low, pause, dead, create, loading e error abrem direto.
 */
const skill = (key: SkillSlot['key'], rest: Partial<SkillSlot> = {}): SkillSlot =>
  ({ key, id: null, name: '', description: '', icon: 'lock', manaCost: 0, cooldownMs: 0, cooldownLeftMs: 0, ...rest });

const sampleHud = (): HudState => ({
  hp: 96, maxHp: 120, mana: 44, maxMana: 60, level: 7, xp: 1340, xpToNext: 2100, ascension: 2, coins: 1284,
  weapon: { id: 'sword', name: 'Espada de recruta', icon: 'sword', level: 4, xp: 60, xpToNext: 137 },
  arms: [{ id: 'sword', icon: 'sword', art: 2, held: true }, { id: 'hammer', icon: 'hammer', art: 45, held: false }, { id: 'bow', icon: 'bow', art: 84, held: false }],
  freePoints: 3, potions: [{ id: 'potion-health', key: '4', name: 'Poção de vida', icon: 'potion-health', amount: 3, leftMs: 0, totalMs: 15000 }, { id: 'potion-mana', key: '5', name: 'Poção de mana', icon: 'potion-mana', amount: 0, leftMs: 0, totalMs: 15000 }],
  mapName: 'Vale de Greenfall', boss: null, lesson: null, focus: 'Falar com Maeve', tracker: [{ id: 'q', title: 'Água turva', ready: null, goals: [{ text: 'Geleias de musgo derrotadas', have: 2, need: 6, done: false }] }],
  skills: [
    skill('Q', { id: 'thrust', name: 'Estocada', description: 'Avanço curto com dano concentrado.', icon: 'thrust', manaCost: 12, cooldownMs: 5000 }),
    skill('E', { id: 'bolt', name: 'Projétil arcano', description: 'Disparo que atinge o primeiro inimigo no caminho.', icon: 'bolt', manaCost: 20, cooldownMs: 8000, cooldownLeftMs: 5200 }),
    skill('R'), skill('F'),
  ],
  effects: [
    { id: 'counter', name: 'Contra-ataque', icon: 'counter', leftMs: 6000, totalMs: 6000, harmful: false },
    { id: 'poison', name: 'Veneno', icon: 'poison', leftMs: 75000, totalMs: 90000, harmful: true },
  ],
});

const sampleRadar = (t = 0): RadarView => ({
  map: 'greenfall-01', name: 'Vila de Greenfall', width: 10240, height: 8192, x: 0.158 + Math.sin(t / 4000) * 0.02, y: 0.78, facing: Math.cos(t / 4000) > 0 ? 0 : Math.PI,
  pins: [{ kind: 'npc', name: 'Maeve', x: 0.156, y: 0.767 }, { kind: 'quest', name: 'Água turva', x: 0.156, y: 0.767 }, { kind: 'npc', name: 'Bram', x: 0.134, y: 0.752 }, { kind: 'stone', name: 'Marco da Vila', x: 0.167, y: 0.87 }, { kind: 'marker', name: 'Cogumelos raros', x: 0.3, y: 0.65, marker: { id: 1, kind: 'herb' } }],
  foes: [{ x: 0.24, y: 0.73, rank: 'normal' }, { x: 0.25, y: 0.75, rank: 'elite' }, { x: 0.23, y: 0.84, rank: 'boss' }],
  guide: { name: 'Cogumelos raros', x: 0.3, y: 0.65, distance: 1810, via: null },
});

function tick(h: HudState, t: number, low: boolean): HudState {
  const dt = 66;
  const wave = low ? 18 : 78 + Math.sin(t / 1400) * 34;
  return {
    ...h,
    hp: low ? wave : Math.round(wave / 14) * 14,
    mana: low ? 6 : 34 + Math.sin(t / 2300) * 24,
    xp: (h.xp + 1) % h.xpToNext,
    skills: h.skills.map((s) => (s.id ? { ...s, cooldownLeftMs: s.cooldownLeftMs > 0 ? Math.max(0, s.cooldownLeftMs - dt) : t % 9000 < dt ? s.cooldownMs : 0 } : { ...s })),
    effects: h.effects.map((e) => ({ ...e, leftMs: e.leftMs > dt ? e.leftMs - dt : e.totalMs })),
  };
}

function paintGround(): void {
  const game = document.getElementById('game');
  if (game) game.style.background = 'radial-gradient(circle at 30% 40%, #7f9a5c 0 9%, transparent 10%), radial-gradient(circle at 72% 62%, #87a263 0 13%, transparent 14%), linear-gradient(120deg, #6f8b52, #5d7a4b 55%, #93855f)';
}

export function startMock(): void {
  const mode = new URLSearchParams(location.search).get('mock');
  const low = mode === 'low';
  paintGround();

  const enter = () => useUi.setState({ screen: 'game', hud: sampleHud(), radar: sampleRadar(), paused: mode === 'pause', dead: mode === 'dead', devPanel: mode !== 'flow', fps: 60 });
  const hero = { name: 'Aldren', gender: 'male', classId: 'warrior' } as const;

  if (mode === 'create') useUi.setState({ screen: 'create' });
  else if (mode === 'loading') useUi.setState({ screen: 'loading', loadingProgress: 0.62 });
  else if (mode === 'error') useUi.setState({ fatalError: 'Falha ao ler assets/world/greenfall.json: arquivo não encontrado.' });
  else if (mode !== 'flow') { useUi.setState({ character: hero }); enter(); }

  useUi.subscribe((now, before) => {
    if (now.respawnRequest !== before.respawnRequest) useUi.setState({ dead: false, hud: sampleHud() });
  });
  window.addEventListener('keydown', (e) => {
    const s = useUi.getState();
    if (s.screen !== 'game') return;
    if (e.key === 'Escape') s.setPaused(!s.paused);
    if (e.key === 'x') useUi.setState({ dead: true });
  });
  setInterval(() => {
    const s = useUi.getState();
    if (s.screen === 'loading' && mode !== 'loading') {
      if (s.loadingProgress >= 1) enter();
      else useUi.setState({ loadingProgress: Math.min(1, s.loadingProgress + 0.04) });
    } else if (s.screen === 'game' && s.hud && !s.paused && !s.dead) {
      useUi.setState({ hud: tick(s.hud, performance.now(), low), radar: sampleRadar(performance.now()), fps: 58 + Math.random() * 3 });
    }
  }, 66);
}
