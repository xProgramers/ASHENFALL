import Phaser from 'phaser';
import { CLASS_WEAPON, createGameData } from '../../data';
import { SPELL_WEAPONS, WEAPON_IDS } from '../../shared/types';
import { proficiencyToNext } from '../../sim/progression/levels';
import { clamp, lerp } from '../../shared/math';
import { STEP_MS, World } from '../../sim/world/World';
import type { EnemyBrain } from '../../sim/ai/EnemyBrain';
import type { SimEvent } from '../../sim/types';
import { RARITY_COLOR } from '../../shared/rarity';
import { POTIONS, STACKS } from '../../data/items/bases';
import { newHero } from '../../sim/progression/hero';
import { baseOf, itemName } from '../../sim/items/item';
import { useUi, type ArsenalView, type HeroRequest, type HudState, type MinimapZoom, type Panel, type SkillSlot } from '../../ui/store';
import { AutoSave } from '../AutoSave';
import { artOf, buildHeroView } from '../heroView';
import { DropsView } from '../views/DropsView';
import { lookOf } from '../../shared/wardrobe/names';
import { getManifest } from '../assets/characters';
import { HeroSkin } from '../assets/HeroSkin';
import { TuningPanel } from '../dev/TuningPanel';
import { Effects } from '../effects/Effects';
import { Sfx } from '../effects/Sfx';
import { basicSound, coating, weaponOf } from '../effects/hitSounds';
import { CAST, elementOf, LAND, spellOf, type Element } from '../effects/spellSounds';
import { music } from '../effects/Music';
import type { Fight } from '../effects/musicMix';
import { InputController } from '../input/InputController';
import { ActorView } from '../views/ActorView';
import { parseMap } from '../world/loadMap';
import { mapKey, WorldView } from '../world/WorldView';
import { heroId, indexKey } from './PreloadScene';
import { GuideView } from '../views/GuideView';
import { PeopleView } from '../views/PeopleView';
import { FindsView } from '../views/FindsView';
import { Lessons } from '../Lessons';
import { bodyOf, warnOf } from '../effects/foeSounds';
import { HOLD } from '../../data/balance/finds';
import { targetOf } from '../../sim/quests/target';
import { MAPS } from '../../data/world/maps';
import { documentView, journalView, offered, harmView, mapViews, radarView, questView, talkView } from '../worldViews';
import { PERKS, WEAPON_MASTER } from '../../data/balance/ascension';
import { QUESTS } from '../../data/world/quests';
import { DOCUMENTS } from '../../data/world/documents';
import { isMap } from '../../data/world/maps';
import { NPCS } from '../../data/world/npcs';
import { SmallTalk } from '../../sim/quests/SmallTalk';
import type { Guide, MapIndex, WeaponId } from '../../shared/types';

/** Após uma pausa longa (janela minimizada), o tempo perdido é descartado, não simulado de uma vez. */
const MAX_FRAME_MS = 100;
/** Sossego antes de o quadro da missão cumprida abrir: dá tempo de ver o inimigo cair e de soltar o botão do golpe. */
const REWARD_CALM_MS = 900;
const HUD_INTERVAL_MS = 66;
const SLOT_KEYS = ['Q', 'E', 'R', 'F'] as const;

/** Mais longe do que isto, a barra do chefe some da tela. */
const BOSS_BAR_RANGE = 950;
/** Um pouco além do que a tela mostra: só ali os inimigos têm desenho. */
const SIGHT = { x: 1500, y: 950 } as const;
const ARROW = /arrow|quarrel|shard|ricochet|ballista|knife|net|javelin/i;
/** De mais longe do que isto, um golpe sendo preparado não se ouve. */
const WARN_RANGE = 620;
/** Tremor da câmera num acerto, pelo peso da arma. O deslocamento cresce com o quadrado. */
const WEIGHT: Record<WeaponId, number> = { dagger: 0, sword: 0.23, spear: 0.23, hammer: 0.41, bow: 0.1, crossbow: 0.16, staff: 0.1, book: 0.1 };
const HEAVY = new Set(['smash', 'ironSpin', 'breaker', 'spearWheel']);

export class GameScene extends Phaser.Scene {
  sim!: World;
  private view!: WorldView;
  private controls!: InputController;
  private fx!: Effects;
  private sfx!: Sfx;
  private tuning!: TuningPanel;
  private drops!: DropsView;
  private people!: PeopleView;
  private guide!: GuideView;
  private finds!: FindsView;
  private lessons!: Lessons;
  /** O que aconteceu desde a última dica conferida. */
  private lately = { attacked: false, dodged: false, drank: false, hurt: false };
  private sinceLesson = 0;
  private lesson: HudState['lesson'] = null;
  /** Caminho posto pelo jogo, e de que missão: só ele é trocado sem pedir. */
  private led: { quest: string | null; guide: Guide } | null = null;
  private leaving = false;
  private keeper: AutoSave | null = null;
  private readonly actors = new Map<number, ActorView>();
  private readonly harms = new Map<string, number>();
  private readonly spells = new Map<string, { element: Element; tick: boolean }>();
  private inSight: EnemyBrain[] = [];
  private accumulator = 0;
  private sinceHud = 0;
  private stepDust = 0;
  private cam = { x: 0, y: 0 };
  private trauma = 0;

  constructor() { super('game'); }

  create(): void {
    this.actors.clear();
    this.accumulator = 0;
    this.harms.clear();
    this.trauma = 0;
    this.leaving = false;
    const { character, session } = useUi.getState(), classId = character?.classId ?? 'warrior';
    const hero = session?.hero ?? newHero(CLASS_WEAPON[classId], classId);
    const raw: unknown = this.cache.json.get(mapKey(hero.map));
    this.sim = new World({ map: parseMap(raw), data: createGameData(), seed: (Date.now() ^ (Math.random() * 1e9)) >>> 0, hero });
    this.view = new WorldView(this, raw, hero.map, this.sim.map.ambience);
    this.people = new PeopleView(this, this.sim);
    this.drops = new DropsView(this, this.sim, (rarity, show) => { this.sfx.treasure(rarity); if (show.shake) this.shake(show.shake); });
    this.finds = new FindsView(this, this.sim);
    const g0 = this.sim.compass.guide;
    this.led = g0 && g0.marker === null ? { quest: null, guide: g0 } : null;
    this.postponed.clear(); this.calmMs = 0;
    this.lessons = new Lessons(new Set(useUi.getState().settings.taught), (id) => { const s = useUi.getState(); s.updateSettings({ taught: [...new Set([...s.settings.taught, id])] }); });
    this.guide = new GuideView(this, this.sim, (id) => this.index(id));
    this.keeper = session && character ? new AutoSave(this.sim, session, character) : null;
    this.fx = new Effects(this);
    this.sfx = new Sfx();
    music.start();
    this.controls = new InputController(this.game.canvas);
    this.tuning = new TuningPanel(this.sim, () => this.applyZoom());
    // Entre morrer e a tela de morte aparecer, pausar deixaria as duas telas sobrepostas.
    const pause = () => { if (this.sim.player.state !== 'dead') useUi.getState().setPaused(true); };
    this.controls.onMenu = () => { const s = useUi.getState(); if (s.panel) s.setPanel(null); else if (s.paused) s.setPaused(false); else pause(); };
    this.controls.onPanel = (panel: Panel) => {
      const s = useUi.getState();
      if (s.panel === panel) s.setPanel(null); else this.openPanel(panel);
    };
    this.controls.onZoom = (step) => { const s = useUi.getState(); s.updateSettings({ minimapZoom: clamp(s.settings.minimapZoom + step, 0, 2) as MinimapZoom }); };
    this.controls.onInteract = () => this.interact();
    this.controls.onSkipHints = () => { if (this.lesson) { useUi.getState().updateSettings({ hints: false }); this.lesson = null; this.pushHud(); } };
    this.controls.onTuning = () => this.tuning.toggle();
    this.controls.onMetrics = () => useUi.setState({ devPanel: !useUi.getState().devPanel });

    const skin = HeroSkin.of(this.game);
    this.dressHero();
    skin.onSwap = (old) => { this.actors.get(this.sim.player.id)?.dress(); this.fx.forget(old); };
    this.addActor(this.sim.player.id);
    this.watch();
    this.sim.drainEvents();

    this.cam = { ...this.sim.player.pos };
    this.applyZoom();
    this.scale.on('resize', this.applyZoom, this);
    this.placeCamera(0);

    const unsubscribe = useUi.subscribe((s, prev) => {
      if (s.settings.hints && !prev.settings.hints) this.lessons = new Lessons(new Set(), (id) => { const u = useUi.getState(); u.updateSettings({ taught: [...new Set([...u.settings.taught, id])] }); });
      if (s.settings !== prev.settings) this.sfx.setVolume(s.settings.volume);
      if (s.respawnRequest !== prev.respawnRequest) this.sim.respawnPlayer();
      if (s.heroRequest !== prev.heroRequest && s.heroRequest) {
        this.obey(s.heroRequest);
        for (const e of this.sim.drainEvents()) this.onEvent(e);
        this.keeper?.mark();
        useUi.setState({ heroRequest: null });
        this.refreshViews();
        this.pushHud();
      }
      if (s.panelRequest !== prev.panelRequest && s.panelRequest) { useUi.setState({ panelRequest: null }); this.openPanel(s.panelRequest); }
      // Fechou sem recolher: fica no diário. Pausar, ou a janela perder o foco, não conta como recusa.
      if (prev.panel === 'reward' && s.panel !== 'reward' && !s.paused && prev.reward && this.isReady(prev.reward.quest.id)) this.postponed.add(prev.reward.quest.id);
      if (s.screen !== 'game' && prev.screen === 'game') this.lastSave();
      this.controls.enabled = !s.paused && !s.dead && !s.panel;
    });
    this.sfx.setVolume(useUi.getState().settings.volume);
    const onHide = () => { if (document.hidden) pause(); };
    document.addEventListener('visibilitychange', onHide);
    window.addEventListener('blur', pause);
    const onClose = () => this.keeper?.flushNow();
    window.addEventListener('pagehide', onClose);

    // Destruir o jogo inteiro só emite DESTROY; sair da cena emite SHUTDOWN. Vale o que vier primeiro.
    let cleaned = false;
    const cleanup = () => {
      if (cleaned) return;
      cleaned = true;
      skin.onSwap = null;
      unsubscribe();
      window.removeEventListener('blur', pause);
      window.removeEventListener('pagehide', onClose);
      this.lastSave();
      document.removeEventListener('visibilitychange', onHide);
      this.scale.off('resize', this.applyZoom, this);
      this.controls.destroy(); this.tuning.destroy(); this.sfx.destroy(); this.view.destroy();
    };
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, cleanup);
    this.events.once(Phaser.Scenes.Events.DESTROY, cleanup);

    this.pushHud();
    this.cameras.main.fadeIn(280, 12, 16, 14);
    useUi.setState({ screen: 'game', loadingProgress: 1 });
  }

  override update(time: number, delta: number): void {
    const dt = Math.min(delta, MAX_FRAME_MS);
    const ui = useUi.getState();
    // Com o jogo parado também: um item trocado e a janela esquecida aberta não podem ficar sem gravar.
    this.keeper?.tick(delta);
    if (!ui.paused && !ui.panel && !this.leaving) {
      this.accumulator += dt * this.tuning.timeScale;
      while (this.accumulator >= STEP_MS) {
        this.accumulator -= STEP_MS;
        this.sim.step(this.controls.consume(this.aim()));
        for (const e of this.sim.drainEvents()) this.onEvent(e);
      }
      this.watch();
      const alpha = this.accumulator / STEP_MS;
      for (const v of this.actors.values()) v.update(alpha, dt);
      this.drops.update(alpha, dt);
      this.fx.update(alpha, dt, this.inSight, this.sim.controller.targeting.current, this.sim.shield ? this.sim.player : null, this.sim.player);
      this.teach(dt);
      this.offerReward(dt);
      this.footsteps(dt);
      this.placeCamera(dt);
    }
    music.update(this.fight(), ui.settings.volume * ui.settings.music * (ui.paused ? 0.4 : 1));
    const p = this.actors.get(this.sim.player.id);
    this.people.update(time);
    this.finds.update(time);
    this.guide.update(time, p?.x ?? 0, p?.y ?? 0);
    this.view.update(time, dt, p?.x ?? 0, p?.y ?? 0);
    this.sinceHud += delta;
    if (this.sinceHud >= HUD_INTERVAL_MS) { this.sinceHud = 0; this.pushHud(); }
  }

  private aim() {
    const c = this.cameras.main, r = this.game.canvas.getBoundingClientRect(), { pointer } = this.controls;
    const w = c.getWorldPoint(((pointer.x - r.left) / r.width) * this.scale.width, ((pointer.y - r.top) / r.height) * this.scale.height);
    // O cursor aponta para o corpo do inimigo; a simulação mira os pés.
    return { x: w.x, y: w.y + 32 };
  }

  private addActor(id: number): void {
    const a = id === this.sim.player.id ? this.sim.player : this.sim.enemies.get(id)?.actor;
    if (!a || this.actors.has(id)) return;
    this.actors.set(id, new ActorView(this, a, getManifest(this, a.kind === 'player' ? heroId() : a.sprite), () => this.sim.controller.targeting.current === a, () => this.sim.arsenal.current, this.fx, this.sim.enemies.get(id)?.def ?? null, a.kind === 'player' ? HeroSkin.of(this.game) : null, a.kind === 'player' ? () => this.sim.arsenal.current !== 'book' || this.sim.drawn : undefined));
  }

  /** Cria o desenho de quem chega perto e desfaz o de quem ficou para trás. */
  private watch(): void {
    const p = this.sim.player.pos;
    this.inSight = this.sim.awake.filter(({ actor: a }) => Math.abs(a.pos.x - p.x) < SIGHT.x && Math.abs(a.pos.y - p.y) < SIGHT.y && this.sim.enemies.has(a.id));
    const near = new Set<number>([this.sim.player.id]);
    for (const e of this.inSight) { near.add(e.actor.id); this.addActor(e.actor.id); }
    for (const [id, v] of this.actors) if (!near.has(id)) { v.destroy(); this.actors.delete(id); }
  }

  /** Elemento da magia que acertou, e se ela fere em série. */
  private spellAction(id: string): { element: Element; tick: boolean } {
    let s = this.spells.get(id);
    if (!s) {
      const { staff, book } = this.sim.data.weapons, a = [staff, book].flatMap((w) => [...w.basicCombo, ...w.skills.map((k) => k.action)]).find((d) => d.id === id), k = a?.effect;
      s = { element: k ? spellOf(k) : 'arcano', tick: (k?.kind === 'area' && k.ticks > 1) || (k?.kind === 'projectile' && k.rehitMs !== undefined) || (a?.strikes ?? 1) > 1 };
      this.spells.set(id, s);
    }
    return s;
  }

  private onEvent(e: SimEvent): void {
    const sim = this.sim, settings = useUi.getState().settings;
    const actor = (id: number) => (id === sim.player.id ? sim.player : sim.enemies.get(id)?.actor);
    switch (e.type) {
      case 'despawn': this.actors.get(e.actorId)?.destroy(); this.actors.delete(e.actorId); break;
      case 'actionActive': {
        const a = actor(e.actorId);
        if (!a?.action) break;
        if (a.kind === 'player') this.lately.attacked = true;
        this.fx.slash(a, a.action.def, e.angle, e.strike, a.kind === 'player' ? sim.controller.targeting.current : null);
        const kind = a.action.def.effect.kind;
        const weapon = a.kind === 'player' ? weaponOf(a.action.def.id) : null;
        const spell = weapon && SPELL_WEAPONS.includes(weapon);
        if (spell) { if (kind !== 'projectile') this.sfx.spell((weapon && basicSound(a.action.def.id, 'attack')) ?? CAST[spellOf(a.action.def.effect)], 0.85); }
        else if (kind === 'arc' || kind === 'line') { if (weapon) this.sfx.swing(weapon, basicSound(a.action.def.id, 'attack')); else this.sfx.play('heavySwing'); }
        if (Math.abs(a.action.def.lunge) > 60) this.fx.puff(a.pos.x, a.pos.y, 7);
        if (HEAVY.has(a.action.def.fx ?? '')) { this.shake(0.55); this.sfx.play('impact'); }
        if (a.action.def.fx === 'colossus' || a.action.def.fx === 'dragon') { this.shake(0.9); this.sfx.play('meteor'); }
        if (a.action.def.fx === 'quake') { this.shake(0.8); this.sfx.play('meteor'); }
        if (a.action.def.fx === 'rupture' || a.action.def.fx === 'execution') { this.shake(0.6); this.sfx.play('impact'); }
        break;
      }
      case 'hit': {
        const mine = e.targetId === sim.player.id, v = this.actors.get(e.targetId);
        if (mine) this.lately.hurt = true;
        this.fx.impact(e.pos, e.angle, e.crit || e.countered, e.blocked);
        v?.flash(mine ? 0x7a1c12 : 0x6b6152);
        const weapon = weaponOf(e.actionId), target = sim.enemies.get(e.targetId)?.def, weight = weapon ? WEIGHT[weapon] : 0.16, struck = actor(e.targetId);
        this.shake(mine ? (e.blocked ? 0.22 : 0.5) : e.crit || e.countered ? Math.max(0.38, weight + 0.1) : e.actionId === 'sword.thrust' ? 0.32 : weight);
        // Aguentou o golpe: um sobressalto, sem parar o que fazia.
        if (!mine && struck && struck.state !== 'hit' && struck.state !== 'dead') v?.flinch(e.angle);
        if (!mine && weapon && SPELL_WEAPONS.includes(weapon)) { const s = this.spellAction(e.actionId); this.sfx.spellHit(s.element, s.tick, e.crit); }
        else if (!mine && weapon) this.sfx.strike(weapon, target ? coating(target) : null, e.blocked, e.crit || e.countered, basicSound(e.actionId, 'hit'));
        else this.sfx.play(e.blocked ? 'block' : mine ? 'hurt' : e.crit || e.countered ? 'crit' : 'hit');
        if (settings.damageNumbers) this.fx.text(e.pos, e.absorbed ? 'Absorvido' : `${e.amount}${e.crit ? '!' : ''}`, mine ? '#ff9a80' : e.countered ? '#9fe3ff' : e.crit ? '#ffd75e' : '#fff6e2', e.crit || e.countered);
        break;
      }
      case 'propHit': this.fx.propHit(e.pos, e.angle); this.shake(0.12); this.sfx.play('thud'); break;
      case 'counter':
        this.fx.counter(e.pos, e.angle); this.fx.text(e.pos, 'Contra-ataque!', '#9fe3ff', false);
        this.actors.get(e.actorId)?.flash(0x4a7f9f, 140); this.shake(0.3); this.sfx.play('counter');
        break;
      case 'evade':
        this.fx.text(e.pos, e.perfect ? 'Na hora certa!' : 'Esquivou', e.perfect ? '#9fe3ff' : '#cfe6c4', false);
        if (e.perfect) { this.actors.get(e.actorId)?.flash(0x4a7f9f, 140); this.sfx.play('counter'); }
        break;
      case 'finish': this.shake(e.boss ? 0.9 : 0.35); break;
      case 'dodge': if (e.actorId === sim.player.id) this.lately.dodged = true; this.fx.puff(sim.player.pos.x, sim.player.pos.y, 9); this.sfx.play('dodge'); break;
      case 'projectileSpawn': { const p = sim.projectiles.get(e.id); if (p) this.fx.boltSpawn(p); const el = elementOf(e.visual), own = p && p.ownerId === sim.player.id ? basicSound(p.def.id, 'attack') : null; if (own) this.sfx.spell(own, 0.85); else if (el) this.sfx.spell(CAST[el], 0.85); else this.sfx.play(ARROW.test(e.visual) ? 'bow' : e.visual === 'hammer' ? 'heavySwing' : e.visual === 'shockwave' ? 'impact' : e.visual === 'lightning' ? 'thunder' : 'cast'); break; }
      case 'projectileEnd': this.fx.boltEnd(e.id, e.pos, e.reason); { const arrow = ARROW.test(e.visual), el = elementOf(e.visual); if (el) { if (e.reason === 'wall') this.sfx.spell(LAND[el], 0.35); } else if (e.reason === 'wall') this.sfx.play(arrow ? 'thud' : 'impact'); else if (e.reason === 'hit' && !arrow) this.sfx.play('impact'); } break;
      case 'death':
        this.fx.puff(e.pos.x, e.pos.y, 14);
        { const d = sim.enemies.get(e.actorId)?.def; if (d) this.sfx.fall(bodyOf(d)); else this.sfx.play('death'); }
        if (e.actorId === sim.player.id) { this.shake(0.8); this.time.delayedCall(900, () => { if (sim.player.state === 'dead') useUi.setState({ dead: true }); }); }
        break;
      case 'respawn': useUi.setState({ dead: false }); this.cam = { ...sim.player.pos }; break;
      case 'alert': { const a = actor(e.actorId); if (a) this.fx.text({ x: a.pos.x, y: a.pos.y - 8 }, '!', '#ffcf5c', true); this.sfx.play('alert'); break; }
      case 'denied': this.sfx.play('denied'); break;
      case 'levelUp': this.keeper?.mark(); useUi.getState().notify(`Nível ${e.level}`, `${sim.freePoints} ${sim.freePoints === 1 ? 'ponto' : 'pontos'} de atributo para distribuir. Aperte C.`); this.fx.levelUp(sim.player); this.fx.text(sim.player.pos, `Nível ${e.level}`, '#ffd75e', true); this.sfx.play('levelUp'); break;
      case 'actionStart': { const a = actor(e.actorId); if (!a?.action) break; this.fx.windup(a, a.action.def); const d = sim.enemies.get(e.actorId)?.def; if (d) this.sfx.warn(warnOf(d, !!a.action.def.telegraph), 1 - Phaser.Math.Distance.BetweenPoints(a.pos, sim.player.pos) / WARN_RANGE); break; }
      case 'blast': this.fx.blast(e.visual, e.pos, e.radius); this.shake(0.28); { const el = elementOf(e.visual); if (el) { const land = LAND[el]; if (land) this.sfx.spell(land, 0.6); else this.sfx.spell(CAST[el], 0.85, 0.6); } else this.sfx.play('impact'); } break;
      case 'bounce': this.fx.chain(e.from, e.to); this.sfx.play('thunder'); break;
      case 'areaStart': this.fx.areaStart(e.area); break;
      case 'areaTick': {
        const { visual } = e;
        this.fx.areaTick(e.id, e.pos, e.first);
        if (visual === 'meteor') { this.shake(1); this.sfx.spell('meteoro', 0.9); }
        else if (visual === 'ember') { this.shake(0.2); this.sfx.spell('fogo-acerto', 0.45); }
        else if (visual === 'tear') { this.shake(0.22); this.sfx.play('ice'); }
        else if (visual === 'boneRain') this.sfx.play('impact');
        else if (visual === 'venomPool') { if (e.first) this.sfx.spell('sombra', 0.6, 0.6); }
        else if (visual === 'nova') { this.shake(0.3); this.sfx.play('ice'); }
        else if (visual === 'storm') { this.shake(0.14); this.sfx.spell('raio', 0.4); }
        else if (visual === 'arrowRain') this.sfx.play('bow');
        else if (visual === 'slam') { this.shake(0.8); this.sfx.play('meteor'); }
        else if (visual === 'bomb') { this.shake(0.6); this.sfx.play('meteor'); }
        else if (visual === 'spire' || visual === 'tremor') { this.shake(visual === 'spire' ? 0.4 : 0.25); this.sfx.play('impact'); }
        else if (visual === 'spikes') this.sfx.play('heavySwing');
        else if (visual === 'grasp' || visual === 'curse' || visual === 'vortex') { if (e.first) this.sfx.spell(visual === 'vortex' ? 'arcano' : 'sombra', 0.6, 0.6); }
        else if (visual === 'trap') { this.shake(0.3); this.sfx.play('counter'); }
        break;
      }
      case 'areaEnd': this.fx.areaEnd(e.id); break;
      case 'burn': this.fx.burn(e.pos); if (settings.damageNumbers) this.fx.text(e.pos, `${e.amount}`, '#ffab5e'); break;
      case 'poison': if (settings.damageNumbers) this.fx.text(e.pos, `${e.amount}`, '#b6ee62'); break;
      case 'bite':
        if (e.kind !== 'bleed') { this.fx.bite(e.kind, e.pos); this.sfx.play('hit'); }
        if (settings.damageNumbers) this.fx.text(e.pos, `${e.amount}`, e.kind === 'thorns' ? '#e9d9a8' : '#ff7a6a', e.kind === 'rend');
        break;
      case 'beam': this.fx.beam(e.visual, e.from, e.to); if (e.visual === 'wisp') this.sfx.spell('arcano', 0.35); else this.sfx.play(e.visual === 'turret' ? 'bow' : 'cast'); break;
      case 'buff': { const d = Object.values(sim.data.weapons).flatMap((w) => w.skills).find((s) => s.action.id === e.id)?.action.effect; this.fx.aura(e.id, d?.kind === 'buff' ? d.visual : '', e.on, sim.player); if (e.on && d?.kind === 'buff' && !elementOf(d.visual)) this.sfx.play('levelUp'); break; }
      case 'ascend': {
        const perk = PERKS[e.ascension - 1];
        this.keeper?.mark(); useUi.getState().setPanel(null);
        useUi.getState().notify(`Ascensão ${e.ascension}`, perk ? `${perk.name}: ${perk.text}` : '');
        this.fx.levelUp(sim.player); this.fx.blast('fireball', sim.player.pos, 170); this.shake(1); this.sfx.play('levelUp');
        break;
      }
      case 'blink': this.fx.blink(e.from, e.to); this.sfx.play('blink'); break;
      case 'shield': if (e.on) this.sfx.play('blink'); else this.fx.counter(sim.player.pos, -Math.PI / 2); break;
      case 'weapon': this.fx.puff(sim.player.pos.x, sim.player.pos.y, 4); this.sfx.play('swing'); break;
      case 'proficiency': {
        this.keeper?.mark();
        this.fx.levelUp(sim.player); this.sfx.play('levelUp');
        useUi.getState().notify(`${sim.data.weapons[e.weapon].name}: proficiência ${e.level}`, e.unlocked.length ? `Nova habilidade: ${e.unlocked.join(', ')}. Aperte K para escolher.` : 'Dano maior com esta arma.');
        break;
      }
      case 'drop': this.drops.add(e.id); break;
      case 'dropEnd': this.drops.remove(e.id); break;
      case 'pickup': {
        const c = e.content;
        this.keeper?.mark();
        if (c.kind === 'coins') { this.fx.text(e.pos, `+${c.amount}`, '#ffd75e'); this.sfx.play('coin'); }
        else { this.fx.text(e.pos, c.kind === 'item' ? itemName(c.item) : `${STACKS[c.id]?.name ?? c.id}${c.amount > 1 ? ` ×${c.amount}` : ''}`, c.kind === 'item' ? RARITY_COLOR[c.item.rarity] : '#e6e9df'); this.sfx.play('pickup'); }
        if (c.kind === 'item' && c.item.rarity === 'legendary') useUi.getState().notify(itemName(c.item), `${baseOf(c.item).name} lendário. Aperte I para ver.`);
        break;
      }
      case 'bagFull': useUi.getState().notify('Mochila cheia', 'Aperte I e desmonte o que não for usar. O item espera 3 minutos no chão.'); this.sfx.play('denied'); break;
      case 'potion': this.lately.drank = true; this.fx.text(sim.player.pos, STACKS[e.id]?.name ?? '', e.id === 'potion-health' ? '#ff9a80' : '#9fe3ff'); this.actors.get(sim.player.id)?.flash(e.id === 'potion-health' ? 0x5c2a1c : 0x1c3f5c, 160); this.sfx.play('potion'); break;
      case 'potionDenied': this.fx.text(sim.player.pos, { empty: 'Sem poções', cooldown: 'Ainda recarregando', full: e.id === 'potion-health' ? 'Vida cheia' : 'Mana cheia' }[e.reason], '#d3dad0'); this.sfx.play('denied'); break;
      case 'saved': this.fx.levelUp(sim.player); this.fx.text(e.pos, 'Vigília!', '#ffd75e', true); this.sfx.play('counter'); break;
      case 'phase': {
        const a = actor(e.actorId), d = sim.enemies.get(e.actorId)?.def;
        if (a) { this.fx.blast('fireball', a.pos, 75, true); this.actors.get(e.actorId)?.flash(0x8f3a1c, 260); }
        this.shake(0.8); this.sfx.play('meteor');
        if (d) useUi.getState().notify(d.name.split(',')[0] ?? d.name, `“${e.say}”`);
        break;
      }
      case 'summon': this.fx.blink(e.pos, e.pos); this.sfx.play('blink'); break;
      case 'crash': this.fx.propHit(e.pos, 0); this.fx.text(e.pos, 'Atordoado', '#9fe3ff', true); this.shake(0.6); this.sfx.play('impact'); break;
      case 'place': if (e.first) { this.keeper?.mark(); useUi.getState().notify(e.name, sim.map.places.some((l) => l.stone && l.id === e.id) ? 'Marco aceso. Aperte G junto dele para viajar entre os marcos que você já acendeu.' : 'Lugar descoberto. Aperte M para ver no mapa.'); this.sfx.play('pickup'); } break;
      case 'arrived': this.keeper?.mark(); useUi.getState().notify(e.name ? `Você chegou: ${e.name}` : 'Você chegou', ''); this.sfx.play('pickup'); break;
      case 'portal': this.travel(e.to, e.door); break;
      case 'quest': {
        this.keeper?.mark();
        const q = QUESTS[e.id];
        if (!q) break;
        this.lead(q.id, e.change);
        if (e.change === 'progress') break;
        if (e.change === 'accepted') { useUi.getState().notify(q.title, 'Missão aceita. Aperte J para ver.'); this.sfx.play('pickup'); }
        else if (e.change === 'ready') { this.postponed.delete(q.id); this.sfx.play('levelUp'); if (this.bagBlocks(q.id)) useUi.getState().notify(q.title, 'Missão cumprida. Abra um espaço na mochila para recolher a recompensa.'); }
        break;
      }
      case 'chest': this.keeper?.mark(); this.sfx.play('chest'); this.fx.puff(e.pos.x, e.pos.y, 6); break;
      case 'barrel': this.keeper?.mark(); this.sfx.play('smash'); this.fx.propHit(e.pos, -Math.PI / 2); this.fx.puff(e.pos.x, e.pos.y, 10); this.shake(0.16); break;
      case 'errand': this.errand(e); break;
      case 'warp': this.fx.blink(e.from, e.to); this.cam = { ...e.to }; this.cameras.main.fadeIn(260, 12, 16, 14); this.keeper?.mark(); this.sfx.play('blink'); break;
      case 'spawn': case 'blockStart': case 'xp': break;
    }
  }

  /** O que acontece nas missões de carregar, seguir e defender. */
  private errand(e: Extract<SimEvent, { type: 'errand' }>): void {
    const say = (title: string, text: string) => useUi.getState().notify(title, text);
    this.keeper?.mark();
    switch (e.kind) {
      case 'step': this.sfx.play('pickup'); break;
      case 'use':
        this.sfx.play(e.spot === 'flechas' ? 'meteor' : 'thud');
        if (e.spot === 'flechas') this.fx.blast('fireball', e.pos, 130); else this.fx.puff(e.pos.x, e.pos.y, 14);
        if (this.sim.errands.carrying) say('Ferro nas costas', 'Você não corre nem usa os marcos até entregar. Eles vão tentar tomar a carga.');
        break;
      case 'hold': this.sfx.play('anvil'); say('Filtro montado', 'Elas vêm pelo filtro. Não saia de perto.'); break;
      case 'wave': this.sfx.play('alert'); say(`Onda ${e.n} de ${e.of}`, ''); break;
      case 'held': this.sfx.play('levelUp'); this.fx.levelUp(this.sim.player); break;
      case 'lost': this.sfx.play('denied'); this.fx.puff(e.pos.x, e.pos.y, 18); say('O filtro se perdeu', 'Há outro barril no moinho. Monte de novo quando estiver pronto.'); break;
      case 'ambush': this.sfx.play('alert'); say('Emboscada', ''); break;
      case 'dropped': say('A carga caiu', 'Os goblins a levaram de volta para a pedreira.'); break;
    }
  }

  /** Liga a seta: ao aceitar, para onde a missão manda; cumprida, some; recolhida a recompensa, para a próxima. Um ponto marcado pelo jogador nunca é trocado. */
  private lead(id: string, change: 'accepted' | 'progress' | 'ready' | 'done'): void {
    const w = this.sim, { compass: c, quests } = w, mine = !!c.guide && c.guide === this.led?.guide;
    if (c.guide?.marker != null) return;
    // Cumprida, não há mais para onde ir, tenha a seta sido ligada pelo jogo ou pelo diário.
    if (change === 'ready') { if (c.guide && ((mine && this.led?.quest === id) || c.guide.name === QUESTS[id]?.title)) c.guide = null; return; }
    if (!useUi.getState().settings.autoGuide) return;
    if (change !== 'accepted' && c.guide && !(mine && (this.led?.quest === id || this.led?.quest === null))) return;
    if (change === 'progress' && !c.guide) { if (this.led?.quest !== id || !QUESTS[id]?.objectives.some((o) => o.kind === 'deliver')) return; }
    const next = change !== 'done' ? id : [...quests.active.keys()].sort((a, b) => Number(this.isReady(b)) - Number(this.isReady(a)) || (QUESTS[a]?.level ?? 0) - (QUESTS[b]?.level ?? 0))[0];
    const q = next ? QUESTS[next] : undefined, to = q && targetOf(quests, q, (m) => this.index(m), Object.keys(MAPS));
    if (to && c.guide && to.map === c.guide.map && to.x === c.guide.x && to.y === c.guide.y) return;
    c.guide = to ? { ...to, marker: null } : null;
    if (c.guide && next) this.led = { quest: next, guide: c.guide };
  }
  private isReady(id: string): boolean { const q = QUESTS[id]; return !!q && this.sim.quests.stage(q) === 'ready'; }

  /** Recompensas que o jogador deixou para depois. Voltam a ser oferecidas ao mudar de mapa ou reabrir o jogo. */
  private readonly postponed = new Set<string>();
  private calmMs = 0;
  private bagBlocks(id: string): boolean { return this.sim.inventory.full && this.sim.givesGear(id); }
  /** Abre o quadro da missão cumprida, mas nunca no meio de uma luta: espera um instante sem golpes nem perseguição. */
  private offerReward(dt: number): void {
    const w = this.sim, p = w.player, busy = (p.state !== 'idle' && p.state !== 'moving') || w.hunted || w.errands.hold !== null;
    this.calmMs = busy ? 0 : this.calmMs + dt;
    if (this.calmMs < REWARD_CALM_MS) return;
    const s = useUi.getState(), id = [...w.quests.active.keys()].find((x) => this.isReady(x) && !this.postponed.has(x) && !this.bagBlocks(x)), q = id && QUESTS[id];
    if (!q || s.panel || s.paused || s.dead || this.leaving) return;
    this.calmMs = 0;
    useUi.setState({ reward: { quest: questView(w, q), bagFull: false } });
    s.setPanel('reward');
    this.sfx.play('pickup');
  }

  /** Confere as dicas de quem está começando umas dez vezes por segundo. */
  private teach(dt: number): void {
    if (!useUi.getState().settings.hints) { this.lesson = null; return; }
    if ((this.sinceLesson += dt) < 100) return;
    const w = this.sim, p = w.player, near = (r: number) => this.inSight.filter((e) => e.actor.state !== 'dead' && Phaser.Math.Distance.BetweenPoints(e.actor.pos, p.pos) < r);
    this.lesson = this.lessons.update({
      ...this.lately, moving: p.state === 'moving', foe: near(460).length > 0, threat: this.lately.hurt || near(170).some((e) => e.actor.action?.phase === 'windup'),
      hp: p.hp / p.maxHp, potions: w.inventory.stacks['potion-health'] ?? 0, dtMs: this.sinceLesson,
    });
    this.lately = { attacked: false, dodged: false, drank: false, hurt: false };
    this.sinceLesson = 0;
  }

  private sizeOf(id: string): { width: number; height: number } { return id === this.sim.map.id ? this.sim.map : this.index(id); }
  private index(id: string): MapIndex { return this.cache.json.get(indexKey(id)) as MapIndex; }

  /** Sai deste mapa, por uma passagem ou por um marco: salva já do outro lado e carrega só o mapa de lá. */
  private travel(to: string, door: string): void {
    if (this.leaving || !isMap(to)) return;
    this.leaving = true;
    const hero = { ...this.sim.snapshot(), map: to, pos: null, door }, { session } = useUi.getState();
    useUi.setState({ session: this.keeper?.travel(hero) ?? (session && { ...session, hero }), panel: null });
    const cam = this.cameras.main;
    cam.fadeOut(260, 12, 16, 14);
    this.time.delayedCall(280, () => { useUi.setState({ screen: 'loading', loadingProgress: 0 }); this.scene.start('map'); });
  }

  /** Tecla G: fala com quem está perto, lê o papel do chão ou usa o marco. */
  private interact(): void {
    const s = useUi.getState();
    if (s.panel === 'talk' || s.panel === 'document') { s.setPanel(null); return; }
    if (s.panel === 'reward' && s.reward) { s.request({ type: 'finish', quest: s.reward.quest.id }); return; }
    const near = this.sim.nearby;
    if (s.paused || s.dead || s.panel || this.leaving || !near) return;
    if (near.kind === 'npc') { this.sim.quests.onTalk(near.spot.id); this.talkingTo = near.spot.id; this.chat.start(s.session?.id); this.refreshViews(); s.setPanel('talk'); }
    else if (near.kind === 'stone' && this.sim.errands.carrying) { this.sfx.play('denied'); return; }
    else if (near.kind === 'stone') { this.refreshViews(); s.setPanel('map'); }
    else if (near.kind === 'chest') this.sim.openChest(near.spot.id);
    else if (near.kind === 'spot') this.sim.errands.use(near.spot.id);
    else { this.sim.read(near.spot.id); this.keeper?.mark(); useUi.setState({ document: documentView(near.spot.id) }); s.setPanel('document'); }
    for (const e of this.sim.drainEvents()) this.onEvent(e);
    this.sfx.play('pickup');
  }
  private talkingTo: string | null = null;
  private readonly chat = new SmallTalk();

  /** Abre uma tela do personagem, pela tecla ou pelo HUD. */
  private openPanel(panel: Panel): void {
    const s = useUi.getState();
    if (s.paused || s.dead || this.leaving || this.sim.player.state === 'dead') return;
    this.refreshViews();
    s.setPanel(panel);
  }

  /** Pedidos das telas de mochila, atributos e habilidades. */
  private obey(r: HeroRequest): void {
    const w = this.sim;
    switch (r.type) {
      case 'skill': w.arsenal.equip(r.weapon, r.slot, r.skillId); break;
      case 'quick': w.setQuick(r.key, r.weapon); this.sfx.play('swing'); break;
      case 'ascend': w.ascend(); break;
      case 'equip': if (w.equipItem(r.uid, r.slot)) this.sfx.play('pickup'); else this.sfx.play('denied'); break;
      case 'unequip': if (w.unequipItem(r.slot)) this.sfx.play('pickup'); else this.sfx.play('denied'); break;
      case 'dismantle': { let coins = 0; for (const uid of r.uids) coins += w.inventory.dismantle(uid); this.sfx.play(coins > 0 ? 'coin' : 'denied'); break; }
      case 'spend': w.spend(r.attribute, r.points); break;
      case 'resetPoints': w.resetPoints(); break;
      case 'warp': {
        const known = isMap(r.map) && this.index(r.map).places.some((l) => l.stone && l.id === r.stone) && w.places.has(`${r.map}/${r.stone}`);
        if (!known || w.nearby?.kind !== 'stone') break;
        useUi.getState().setPanel(null);
        if (r.map === w.map.id) w.warp(r.stone); else this.travel(r.map, r.stone);
        break;
      }
      case 'addMarker': {
        if (!isMap(r.map)) break;
        const { width, height } = this.sizeOf(r.map), m = w.compass.add({ map: r.map, x: clamp(r.x, 0, 1) * width, y: clamp(r.y, 0, 1) * height, kind: r.kind, name: r.name });
        if (m && r.follow) w.compass.guide = { map: m.map, x: m.x, y: m.y, name: m.name, marker: m.id };
        this.sfx.play(m ? 'pickup' : 'denied');
        break;
      }
      case 'editMarker': w.compass.edit(r.id, r); break;
      case 'removeMarker': w.compass.remove(r.id); break;
      case 'guide': {
        if (!r.to) { w.compass.guide = null; break; }
        if (!isMap(r.to.map)) break;
        const { width, height } = this.sizeOf(r.to.map);
        w.compass.guide = { ...r.to, x: r.to.x * width, y: r.to.y * height, name: r.to.name.slice(0, 80) };
        this.sfx.play('pickup');
        break;
      }
      case 'accept': w.acceptQuest(r.quest); this.talkingTo = null; useUi.getState().setPanel(null); break; // Aceitou, a conversa acabou.
      case 'finish': {
        const done = w.finishQuest(r.quest);
        this.sfx.play(done ? 'levelUp' : 'denied');
        if (done) this.lead(r.quest, 'done');
        if (done) {
          // Sem a volta à vila, é aqui que se fica sabendo quem tem algo novo a pedir.
          const fresh = Object.values(QUESTS).filter((q) => q.requires?.includes(r.quest) && w.quests.stage(q) === 'open'), far = offered(w, (id) => this.index(id));
          const next = [...new Set(fresh.map((q) => NPCS[q.giver]?.name ?? ''))].filter(Boolean), how = fresh.some((q) => far.includes(q)) ? ' Aperte J para ver.' : '';
          const got = `Você recebeu ${done.item ? `${itemName(done.item)} e ` : ''}${done.quest.reward.coins} moedas.`;
          useUi.getState().notify(`${done.quest.title}: concluída`, next.length ? `${got} ${next.join(' e ')} ${next.length > 1 ? 'têm' : 'tem'} missão nova.${how}` : got);
          if (useUi.getState().panel === 'reward') useUi.getState().setPanel(null);
        }
        break;
      }
      case 'upgrade': this.sfx.play(w.upgradeItem(r.uid) ? 'anvil' : 'denied'); break;
      case 'buyItem': this.sfx.play(w.buyItem(r.uid) ? 'coin' : 'denied'); break;
      case 'buyStack': this.sfx.play(w.buyStack(r.id, r.amount) ? 'coin' : 'denied'); break;
      case 'sellStack': this.sfx.play(w.sellStack(r.id, r.amount) ? 'coin' : 'denied'); break;
    }
  }

  private lastSave(): void { this.keeper?.flush(); this.keeper = null; }

  /** O desenho acompanha o que está vestido. */
  private dressHero(): void { const { arsenal, inventory } = this.sim; HeroSkin.of(this.game).wear(heroId(), lookOf(inventory.gear), arsenal.current, arsenal.quick); }

  private refreshViews(): void { this.dressHero(); useUi.setState({ arsenal: this.arsenalView(), heroView: buildHeroView(this.sim), journal: journalView(this.sim, (id) => this.index(id)), maps: mapViews(this.sim, (id) => this.index(id)), talk: this.talkingTo ? talkView(this.sim, this.talkingTo, this.chat) : null }); }

  private footsteps(dt: number): void {
    const p = this.sim.player;
    if (p.state !== 'moving') { this.stepDust = 0; return; }
    if ((this.stepDust += dt) > (p.sprinting ? 130 : 260)) { this.stepDust = 0; this.fx.puff(p.pos.x, p.pos.y, 2); }
  }

  private shake(amount: number): void { if (useUi.getState().settings.screenShake) this.trauma = Math.min(1, Math.max(this.trauma, amount)); }

  private applyZoom(): void { this.cameras.main.setZoom(clamp(this.scale.height / this.tuning.viewHeight, 0.5, 3)); }

  private placeCamera(dt: number): void {
    const c = this.cameras.main, p = this.actors.get(this.sim.player.id), map = this.sim.map;
    const px = p?.x || this.sim.player.pos.x, py = (p?.y || this.sim.player.pos.y) - 32;
    // Olha um pouco para onde o jogador mira, para dar visão do que vem.
    const a = this.aim(), k = 1 - Math.exp(-dt / 130);
    const tx = px + clamp((a.x - px) * 0.1, -60, 60), ty = py + clamp((a.y - py) * 0.1, -45, 45);
    this.cam.x = lerp(this.cam.x, tx, k); this.cam.y = lerp(this.cam.y, ty, k);
    const hw = c.width / c.zoom / 2, hh = c.height / c.zoom / 2;
    const cx = map.width > hw * 2 ? clamp(this.cam.x, hw, map.width - hw) : map.width / 2;
    const cy = map.height > hh * 2 ? clamp(this.cam.y, hh, map.height - hh) : map.height / 2;
    this.trauma = Math.max(0, this.trauma - dt / 380);
    const s = this.trauma ** 2 * 15, t = this.sim.timeMs + this.accumulator;
    c.centerOn(cx + Math.sin(t * 0.083) * s, cy + Math.cos(t * 0.107) * s);
  }

  private pushHud(): void {
    const w = this.sim, p = w.player, c = w.controller;
    const skills = ([0, 1, 2, 3] as const).map((i): SkillSlot => {
      const d = w.arsenal.equipped(i);
      return {
        key: SLOT_KEYS[i], id: d?.id ?? null, name: d?.name ?? 'Vazia', description: d?.description ?? 'Suba a proficiência da arma para liberar.',
        icon: d?.icon ?? 'lock', manaCost: d ? w.costOf(d) : 0, cooldownMs: d?.cooldownMs ?? 0, cooldownLeftMs: d ? w.arsenal.cooldownOf(d.id) : 0,
        waiting: !!d?.needsBlock && c.afterBlockMs <= 0,
      };
    });
    const effects: HudState['effects'] = [];
    if (c.counterBuffMs > 0) effects.push({ id: 'counter', name: 'Contra-ataque pronto', icon: 'counter', leftMs: c.counterBuffMs, totalMs: w.block.counterBuffMs, harmful: false });
    if (w.shield) effects.push({ id: 'barrier', name: `Barreira: ${Math.ceil(w.shield.left)}`, icon: 'barrier', leftMs: w.shield.leftMs, totalMs: w.shield.totalMs, harmful: false });
    for (const [id, b] of w.buffs) effects.push({ id, name: b.def.name, icon: b.def.icon, leftMs: b.leftMs, totalMs: b.totalMs, harmful: false });
    if (w.masterMs > 0) effects.push({ id: 'master', name: 'Mestre de Armas', icon: 'cross', leftMs: w.masterMs, totalMs: WEAPON_MASTER.windowMs, harmful: false });
    effects.push(...harmView(p, this.harms));
    const held = w.arsenal.weapon, arm = w.inventory.gear[w.arsenal.current], prof = w.arsenal.proficiency[w.arsenal.current], next = proficiencyToNext(prof.level);
    useUi.setState({
      fps: Math.round(this.game.loop.actualFps), radar: radarView(w, (id) => this.index(id)),
      hud: {
        hp: Math.ceil(p.hp), maxHp: p.maxHp, mana: Math.floor(w.mana), maxMana: w.maxMana, level: p.level, xp: w.xp, xpToNext: Number.isFinite(w.xpToNext) ? w.xpToNext : 0,
        ascension: w.hero.ascension, coins: w.inventory.coins, freePoints: w.freePoints,
        potions: POTIONS.map((id, i) => ({ id, key: String(4 + i), name: STACKS[id]?.name ?? id, icon: id, amount: w.inventory.stacks[id] ?? 0, leftMs: w.potionLeftMs(id), totalMs: STACKS[id]?.potion?.cooldownMs ?? 1 })),
        weapon: { id: held.id, name: arm ? itemName(arm) : held.title, icon: arm ? baseOf(arm).icon : held.icon, level: prof.level, xp: prof.xp, xpToNext: Number.isFinite(next) ? next : 0 }, arms: w.arsenal.quick.map((id) => ({ id, icon: w.data.weapons[id].icon, art: artOf(w.inventory.gear[id]), held: id === w.arsenal.current })), skills, effects, mapName: w.map.name,
        lesson: this.lesson, boss: this.bossBar(), focus: this.focusText(),
        tracker: [...w.quests.active.keys()].flatMap((id) => { const q = QUESTS[id]; if (!q) return []; const v = questView(w, q); return [{ id, title: v.title, ready: v.stage !== 'ready' ? null : this.bagBlocks(id) ? 'Mochila cheia: abra espaço' : this.postponed.has(id) ? 'Recompensa no diário (J)' : 'Missão cumprida', goals: v.goals }]; }).slice(0, 4),
      },
    });
  }

  /** O que a música acompanha: mini boss ou chefe perseguindo o jogador por perto. Vencido ou despistado, acabou a luta. */
  private fight(): Fight {
    let found: Fight = 'none';
    if (this.sim.player.state === 'dead') return found;
    for (const e of this.sim.awake) {
      if (e.def.rank === 'normal' || !e.fighting || e.actor.state === 'dead' || !this.sim.enemies.has(e.actor.id) || Phaser.Math.Distance.BetweenPoints(e.actor.pos, this.sim.player.pos) > BOSS_BAR_RANGE) continue;
      // Quem muda de fase ganha a música dos chefes.
      if (e.def.rank === 'boss' || e.def.phases) return 'boss';
      found = 'elite';
    }
    return found;
  }

  /** Chefe em luta primeiro; senão, o elite mais ferido. */
  private bossBar(): HudState['boss'] {
    const h = this.sim.errands.hold, o = h && QUESTS[h.quest]?.objectives[h.i];
    if (h && o?.kind === 'hold') return { name: h.spot.name, level: 0, hp: Math.ceil(h.hp), maxHp: HOLD.hp, marks: [], elite: true, note: `onda ${Math.min(o.waves.length, (this.sim.quests.active.get(h.quest)?.[h.i] ?? 0) + 1)} de ${o.waves.length}` };
    const all = this.sim.awake.filter((e) => e.def.rank !== 'normal' && e.summoner === null && e.fighting && e.actor.state !== 'dead' && Phaser.Math.Distance.BetweenPoints(e.actor.pos, this.sim.player.pos) < BOSS_BAR_RANGE);
    const e = all.find((x) => x.def.rank === 'boss') ?? all.sort((a, b) => a.actor.hp / a.actor.maxHp - b.actor.hp / b.actor.maxHp)[0];
    return e ? { name: e.def.name, level: e.actor.level, hp: Math.ceil(e.actor.hp), maxHp: Math.round(e.actor.maxHp), marks: (e.def.phases ?? []).map((p) => p.below), elite: e.def.rank === 'elite' } : null;
  }

  private focusText(): string | null {
    const n = this.sim.nearby;
    return n ? (n.kind === 'npc' ? `Falar com ${NPCS[n.spot.id]?.name ?? 'morador'}` : n.kind === 'stone' ? (this.sim.errands.carrying ? 'O marco não leva este peso' : 'Viajar pelos marcos') : n.kind === 'chest' ? 'Abrir o baú' : n.kind === 'spot' ? n.spot.verb : `Ler: ${DOCUMENTS[n.spot.id]?.title ?? 'papel'}`) : null;
  }

  /** Retrato das armas para a tela de habilidades. */
  private arsenalView(): ArsenalView {
    const ar = this.sim.arsenal;
    return {
      current: ar.current,
      weapons: WEAPON_IDS.map((id) => {
        const w = this.sim.data.weapons[id], p = ar.proficiency[id], next = proficiencyToNext(p.level);
        return {
          id, name: w.name, icon: w.icon, level: p.level, xp: p.xp, xpToNext: Number.isFinite(next) ? next : 0, loadout: [...ar.loadouts[id]],
          skills: w.skills.map(({ unlock, action: d }) => ({ id: d.id, name: d.name, description: d.description, icon: d.icon, manaCost: d.manaCost, cooldownMs: d.cooldownMs, unlock, unlocked: unlock <= p.level })),
        };
      }),
    };
  }
}
