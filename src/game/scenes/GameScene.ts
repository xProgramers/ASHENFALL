import Phaser from 'phaser';
import { CLASS_WEAPON, createGameData } from '../../data';
import { WEAPON_IDS } from '../../shared/types';
import { proficiencyToNext } from '../../sim/progression/levels';
import { clamp, lerp } from '../../shared/math';
import { STEP_MS, World } from '../../sim/world/World';
import type { SimEvent } from '../../sim/types';
import { useUi, type ArsenalView, type HudState, type SkillSlot } from '../../ui/store';
import { getManifest } from '../assets/characters';
import { TuningPanel } from '../dev/TuningPanel';
import { Effects } from '../effects/Effects';
import { Sfx } from '../effects/Sfx';
import { InputController } from '../input/InputController';
import { ActorView } from '../views/ActorView';
import { parseMap } from '../world/loadMap';
import { WorldView } from '../world/WorldView';
import { heroId, MAP_KEY } from './PreloadScene';

/** Após uma pausa longa (janela minimizada), o tempo perdido é descartado, não simulado de uma vez. */
const MAX_FRAME_MS = 100;
const HUD_INTERVAL_MS = 66;
const SLOT_KEYS = ['Q', 'E', 'R', 'F'] as const;

export class GameScene extends Phaser.Scene {
  sim!: World;
  private view!: WorldView;
  private controls!: InputController;
  private fx!: Effects;
  private sfx!: Sfx;
  private tuning!: TuningPanel;
  private readonly actors = new Map<number, ActorView>();
  private accumulator = 0;
  private sinceHud = 0;
  private stepDust = 0;
  private cam = { x: 0, y: 0 };
  private trauma = 0;

  constructor() { super('game'); }

  create(): void {
    this.actors.clear();
    this.accumulator = 0;
    this.trauma = 0;
    const raw: unknown = this.cache.json.get(MAP_KEY);
    this.sim = new World({ map: parseMap(raw), data: createGameData(), seed: (Date.now() ^ (Math.random() * 1e9)) >>> 0, weapon: CLASS_WEAPON[useUi.getState().character?.classId ?? 'warrior'] });
    this.view = new WorldView(this, raw);
    this.fx = new Effects(this);
    this.sfx = new Sfx();
    this.controls = new InputController(this.game.canvas);
    this.tuning = new TuningPanel(this.sim, () => this.applyZoom());
    // Entre morrer e a tela de morte aparecer, pausar deixaria as duas telas sobrepostas.
    const pause = () => { if (this.sim.player.state !== 'dead') useUi.getState().setPaused(true); };
    this.controls.onMenu = () => { const s = useUi.getState(); if (s.skillsOpen) s.setSkillsOpen(false); else if (s.paused) s.setPaused(false); else pause(); };
    this.controls.onSkills = () => {
      const s = useUi.getState();
      if (s.paused || s.dead || this.sim.player.state === 'dead') return;
      if (!s.skillsOpen) useUi.setState({ arsenal: this.arsenalView() });
      s.setSkillsOpen(!s.skillsOpen);
    };
    this.controls.onTuning = () => this.tuning.toggle();
    this.controls.onMetrics = () => useUi.setState({ devPanel: !useUi.getState().devPanel });

    this.addActor(this.sim.player.id);
    for (const id of this.sim.enemies.keys()) this.addActor(id);
    this.sim.drainEvents();

    this.cam = { ...this.sim.player.pos };
    this.applyZoom();
    this.scale.on('resize', this.applyZoom, this);
    this.placeCamera(0);

    const unsubscribe = useUi.subscribe((s, prev) => {
      if (s.settings !== prev.settings) this.sfx.setVolume(s.settings.volume);
      if (s.respawnRequest !== prev.respawnRequest) this.sim.respawnPlayer();
      if (s.equipRequest !== prev.equipRequest && s.equipRequest) {
        const { weapon, slot, skillId } = s.equipRequest;
        this.sim.arsenal.equip(weapon, slot, skillId);
        useUi.setState({ arsenal: this.arsenalView(), equipRequest: null });
        this.pushHud();
      }
      this.controls.enabled = !s.paused && !s.dead && !s.skillsOpen;
    });
    this.sfx.setVolume(useUi.getState().settings.volume);
    const onHide = () => { if (document.hidden) pause(); };
    document.addEventListener('visibilitychange', onHide);
    window.addEventListener('blur', pause);

    // Destruir o jogo inteiro só emite DESTROY; sair da cena emite SHUTDOWN. Vale o que vier primeiro.
    let cleaned = false;
    const cleanup = () => {
      if (cleaned) return;
      cleaned = true;
      unsubscribe();
      window.removeEventListener('blur', pause);
      document.removeEventListener('visibilitychange', onHide);
      this.scale.off('resize', this.applyZoom, this);
      this.controls.destroy(); this.tuning.destroy(); this.sfx.destroy(); this.view.destroy();
    };
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, cleanup);
    this.events.once(Phaser.Scenes.Events.DESTROY, cleanup);

    this.pushHud();
    useUi.setState({ screen: 'game', loadingProgress: 1 });
  }

  override update(time: number, delta: number): void {
    const dt = Math.min(delta, MAX_FRAME_MS);
    const ui = useUi.getState();
    if (!ui.paused && !ui.skillsOpen) {
      this.accumulator += dt * this.tuning.timeScale;
      while (this.accumulator >= STEP_MS) {
        this.accumulator -= STEP_MS;
        this.sim.step(this.controls.consume(this.aim()));
        for (const e of this.sim.drainEvents()) this.onEvent(e);
      }
      const alpha = this.accumulator / STEP_MS;
      for (const v of this.actors.values()) v.update(alpha, dt);
      this.fx.update(alpha, dt, this.sim.enemies.values(), this.sim.controller.targeting.current, this.sim.shield ? this.sim.player : null);
      this.footsteps(dt);
      this.placeCamera(dt);
    }
    const p = this.actors.get(this.sim.player.id);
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
    this.actors.set(id, new ActorView(this, a, getManifest(this, a.kind === 'player' ? heroId() : a.sprite), () => this.sim.controller.targeting.current === a, () => (a.kind === 'player' ? this.sim.arsenal.current : 'sword'), this.fx));
  }

  private onEvent(e: SimEvent): void {
    const sim = this.sim, settings = useUi.getState().settings;
    const actor = (id: number) => (id === sim.player.id ? sim.player : sim.enemies.get(id)?.actor);
    switch (e.type) {
      case 'spawn': this.addActor(e.actorId); break;
      case 'despawn': this.actors.get(e.actorId)?.destroy(); this.actors.delete(e.actorId); break;
      case 'actionActive': {
        const a = actor(e.actorId);
        if (!a?.action) break;
        this.fx.slash(a, a.action.def, e.angle, e.strike, a.kind === 'player' ? sim.controller.targeting.current : null);
        const kind = a.action.def.effect.kind;
        if (kind === 'arc' || kind === 'line') this.sfx.play(a.kind === 'enemy' || a.action.def.clip === 'thrust' ? 'heavySwing' : 'swing');
        if (Math.abs(a.action.def.lunge) > 60) this.fx.puff(a.pos.x, a.pos.y, 7);
        if (a.action.def.fx === 'rupture' || a.action.def.fx === 'execution') { this.shake(0.6); this.sfx.play('impact'); }
        break;
      }
      case 'hit': {
        const mine = e.targetId === sim.player.id, v = this.actors.get(e.targetId);
        this.fx.impact(e.pos, e.angle, e.crit || e.countered, e.blocked);
        v?.flash(mine ? 0x7a1c12 : 0x6b6152);
        this.shake(mine ? (e.blocked ? 0.22 : 0.5) : e.crit || e.countered ? 0.38 : e.actionId === 'sword.thrust' ? 0.32 : 0.16);
        this.sfx.play(e.blocked ? 'block' : mine ? 'hurt' : e.crit || e.countered ? 'crit' : 'hit');
        if (settings.damageNumbers) this.fx.text(e.pos, e.absorbed ? 'Absorvido' : `${e.amount}${e.crit ? '!' : ''}`, mine ? '#ff9a80' : e.countered ? '#9fe3ff' : e.crit ? '#ffd75e' : '#fff6e2', e.crit || e.countered);
        break;
      }
      case 'propHit': this.fx.propHit(e.pos, e.angle); this.shake(0.12); this.sfx.play('block'); break;
      case 'counter':
        this.fx.counter(e.pos, e.angle); this.fx.text(e.pos, 'Contra-ataque!', '#9fe3ff', false);
        this.actors.get(e.actorId)?.flash(0x4a7f9f, 140); this.shake(0.3); this.sfx.play('counter');
        break;
      case 'evade': this.fx.text(e.pos, 'Esquivou', '#cfe6c4'); break;
      case 'dodge': this.fx.puff(sim.player.pos.x, sim.player.pos.y, 9); this.sfx.play('dodge'); break;
      case 'projectileSpawn': { const p = sim.projectiles.get(e.id); if (p) this.fx.boltSpawn(p); this.sfx.play(p?.visual.toLowerCase().includes('arrow') ? 'bow' : p?.visual === 'lightning' ? 'thunder' : 'cast'); break; }
      case 'projectileEnd': this.fx.boltEnd(e.id, e.pos, e.reason); if (e.reason === 'hit' || e.reason === 'wall') this.sfx.play('impact'); break;
      case 'death':
        this.fx.puff(e.pos.x, e.pos.y, 14); this.sfx.play('death');
        if (e.actorId === sim.player.id) { this.shake(0.8); this.time.delayedCall(900, () => { if (sim.player.state === 'dead') useUi.setState({ dead: true }); }); }
        break;
      case 'respawn': useUi.setState({ dead: false }); this.cam = { ...sim.player.pos }; break;
      case 'alert': { const a = actor(e.actorId); if (a) this.fx.text({ x: a.pos.x, y: a.pos.y - 8 }, '!', '#ffcf5c', true); this.sfx.play('alert'); break; }
      case 'denied': this.sfx.play('denied'); break;
      case 'levelUp': this.fx.levelUp(sim.player); this.fx.text(sim.player.pos, `Nível ${e.level}`, '#ffd75e', true); this.sfx.play('levelUp'); break;
      case 'actionStart': { const a = actor(e.actorId); if (a?.action && a.kind === 'player') this.fx.windup(a, a.action.def); break; }
      case 'blast': this.fx.blast(e.visual, e.pos, e.radius); this.shake(0.28); this.sfx.play(e.visual === 'frostArrow' ? 'ice' : 'impact'); break;
      case 'bounce': this.fx.chain(e.from, e.to); this.sfx.play('thunder'); break;
      case 'areaStart': this.fx.areaStart(e.area); break;
      case 'areaTick': {
        const { visual } = e;
        this.fx.areaTick(e.id, e.pos, e.first);
        if (visual === 'meteor') { this.shake(1); this.sfx.play('meteor'); }
        else if (visual === 'nova') { this.shake(0.3); this.sfx.play('ice'); }
        else if (visual === 'storm') { this.shake(0.14); this.sfx.play('thunder'); }
        else if (visual === 'arrowRain') this.sfx.play('bow');
        else if (visual === 'trap') { this.shake(0.3); this.sfx.play('counter'); }
        break;
      }
      case 'areaEnd': this.fx.areaEnd(e.id); break;
      case 'burn': this.fx.burn(e.pos); if (settings.damageNumbers) this.fx.text(e.pos, `${e.amount}`, '#ffab5e'); break;
      case 'blink': this.fx.blink(e.from, e.to); this.sfx.play('blink'); break;
      case 'shield': if (e.on) this.sfx.play('blink'); else this.fx.counter(sim.player.pos, -Math.PI / 2); break;
      case 'weapon': this.fx.puff(sim.player.pos.x, sim.player.pos.y, 4); this.sfx.play('swing'); break;
      case 'proficiency': {
        this.fx.levelUp(sim.player); this.sfx.play('levelUp');
        useUi.getState().notify(`${sim.data.weapons[e.weapon].name}: proficiência ${e.level}`, e.unlocked.length ? `Nova habilidade: ${e.unlocked.join(', ')}. Aperte K para escolher.` : 'Dano maior com esta arma.');
        break;
      }
      case 'blockStart': case 'xp': break;
    }
  }

  private footsteps(dt: number): void {
    const p = this.sim.player;
    if (p.state !== 'moving') { this.stepDust = 0; return; }
    if ((this.stepDust += dt) > 260) { this.stepDust = 0; this.fx.puff(p.pos.x, p.pos.y, 2); }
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
        icon: d?.icon ?? 'lock', manaCost: d?.manaCost ?? 0, cooldownMs: d?.cooldownMs ?? 0, cooldownLeftMs: d ? w.arsenal.cooldownOf(d.id) : 0,
        waiting: !!d?.needsBlock && c.afterBlockMs <= 0,
      };
    });
    const effects: HudState['effects'] = [];
    if (c.counterBuffMs > 0) effects.push({ id: 'counter', name: 'Contra-ataque pronto', icon: 'counter', leftMs: c.counterBuffMs, totalMs: w.data.player.block.counterBuffMs, harmful: false });
    if (w.shield) effects.push({ id: 'barrier', name: `Barreira: ${Math.ceil(w.shield.left)}`, icon: 'barrier', leftMs: w.shield.leftMs, totalMs: w.shield.totalMs, harmful: false });
    const held = w.arsenal.weapon, prof = w.arsenal.proficiency[w.arsenal.current], next = proficiencyToNext(prof.level);
    useUi.setState({
      fps: Math.round(this.game.loop.actualFps),
      hud: {
        hp: Math.ceil(p.hp), maxHp: p.maxHp, mana: Math.floor(w.mana), maxMana: w.maxMana, level: p.level, xp: w.xp, xpToNext: w.xpToNext,
        ascension: 0, coins: 0, weapon: { id: held.id, name: held.title, icon: held.icon, level: prof.level, xp: prof.xp, xpToNext: Number.isFinite(next) ? next : 0 }, skills, effects, kills: w.kills, mapName: w.map.name,
      },
    });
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
