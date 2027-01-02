import { SPELL_WEAPONS, WEAPON_IDS } from '../../shared/types';
import { Compass } from './Compass';
import type { AttributeId, DocumentSpot, MapDef, Obstacle, NpcSpot, Place, SlotId, SpawnArea, Vec2, WeaponId, ItemKind } from '../../shared/types';
import type { GameData } from '../../data';
import type { ActionDef, EffectDef, EnemyDef, PlayerDef } from '../../data/schema';
import { Rng } from '../../shared/rng';
import { angleDiff, angleTo, dist, groundDist } from '../../shared/math';
import type { Actor, Area, BiteKind, Drop, DropContent, PlayerCommand, Projectile, SimEvent } from '../types';
import { CollisionWorld, segmentCircle } from './collision';
import { Navigator } from './Navigator';
import { setState } from '../combat/states';
import { rollDamage } from '../combat/damage';
import { PlayerController } from '../combat/PlayerController';
import { EnemyBrain } from '../ai/EnemyBrain';
import { Arsenal, weaponOf } from '../weapons/Arsenal';
import { xpToNext } from '../progression/levels';
import { derive, freePoints, heroPoints, newHero, zeroAttributes, type HeroState, type HeroStats } from '../progression/hero';
import { scaleEnemy } from '../progression/scaling';
import { Inventory } from '../items/Inventory';
import { rollLoot } from '../items/loot';
import { isStale, priceOf, rollStock, type ShopState } from '../items/shop';
import { kindOf, rollItem, type Item } from '../items/item';
import { QuestLog } from '../quests/QuestLog';
import { Errands } from '../quests/Errands';
import { BARRELS, CHESTS, type BarrelDef, type ChestDef, type SpotDef } from '../../data/world/finds';
import { BARREL, CHEST } from '../../data/balance/finds';
import { materialOf, UPGRADE } from '../../data/balance/upgrade';
import { DOCUMENTS } from '../../data/world/documents';
import { QUESTS, type QuestDef } from '../../data/world/quests';
import { MAX_LEVEL } from '../../data/balance/progression';
import { BAG_SIZE, CLOTH, DROP_LIFE_MS, ELEMENT } from '../../data/balance/items';
import { ASCENSION, ECHO, ECHO_POOL, EXTRA_BAG, hasPerk, WEAPON_MASTER, type AscensionPerk } from '../../data/balance/ascension';
import { STACKS, type PotionId } from '../../data/items/bases';
import { UNIQUE, type UniqueEffect } from '../../data/items/uniques';

export const STEP_MS = 1000 / 60;
const CORPSE_MS = 2600;
/** Distância mínima do jogador para um inimigo surgir quando o mapa abre. */
const SPAWN_CLEARANCE = 600;
/** Quem chega por uma missão pode aparecer mais perto: fora da tela na vertical, na beira dela nos lados. */
const RAID_CLEARANCE = 400;
/** Quem foi vencido só volta com o jogador a mais que isto da beira da área: a tela alcança 1142 no canto. */
const RETURN_CLEARANCE = 1250;
/** Folga visual entre corpos: os sprites são mais largos que o raio de colisão. */
const ENEMY_SPACING = 1.7;
const PLAYER_SPACING = 1.3;
/**
 * O corpo desenhado sobe a partir dos pés, e o projétil voa à altura do peito. Para acertar onde se vê o corpo,
 * o alvo do projétil é uma coluna em volta do peito: estes são os centros dela, em relação aos pés.
 */
const BODY_OFFSETS = [-22, -4, 14] as const;
/** Fração do empurrão perdida por segundo (decaimento exponencial). */
const KNOCK_DECAY = 9;
export const BURN_TICK_MS = 500, POISON_TICK_MS = 1000;
const BLEED_TICK_MS = 500, MAX_WOUNDS = 5;
/** Atacar de fora deste ângulo (para cada lado da frente do alvo) é atacar pelas costas. */
const BACK_ANGLE = 2;
/** Alcance do salto do raio, e velocidade da nuvem que persegue o alvo (unidades/s). */
const BOUNCE_RANGE = 250;
const FOLLOW_SPEED = 170;
/** Quem pisa nesta fração do raio aciona a armadilha. */
const TRAP_TRIGGER = 0.55;
/** Distância para falar com alguém ou ler algo, e espaço que cada morador ocupa. */
/** Além disto (bem fora da tela) ninguém age: um mapa grande custa o mesmo que um pequeno. Quem persegue continua acordado. */
const WAKE_RANGE = 2400;
const TALK_RANGE = 92, NPC_RADIUS = 18, CHEST_RADIUS = 18, BARREL_RADIUS = 15;
/** O que demora pelo menos isto para voltar (elites, chefes, guardas) é lembrado entre um mapa e outro. */
const REMEMBER_MS = 200000;
/** O que cai espera um instante no chão, depois vem até o jogador que chega perto. */
const DROP_REST_MS = 450, DROP_PULL_RANGE = 120, DROP_PULL_SPEED = 420, DROP_TAKE_RANGE = 24;

export interface WorldOptions { map: MapDef; data: GameData; seed: number; /** Sem personagem salvo, começa um novo com esta arma. */ weapon?: WeaponId; hero?: HeroState }

export class World {
  readonly map: MapDef;
  readonly data: GameData;
  readonly rng: Rng;
  readonly collision: CollisionWorld;
  readonly nav: Navigator;
  readonly player: Actor;
  readonly controller: PlayerController;
  readonly enemies = new Map<number, EnemyBrain>();
  /** Os que agem neste passo. */
  awake: EnemyBrain[] = [];
  /** Quantos caíram na luta atual, antes do último. */
  private felled = 0;
  readonly projectiles = new Map<number, Projectile>();
  readonly areas = new Map<number, Area>();
  readonly arsenal: Arsenal;
  readonly inventory: Inventory;
  readonly drops = new Map<number, Drop>();
  /** Números do personagem com cada arma na mão; `stats` é o da arma atual. */
  private statsBy!: Record<WeaponId, HeroStats>;
  readonly hero: HeroState;
  private readonly potionCooldown = new Map<PotionId, number>();
  private readonly healing: { restores: 'hp' | 'mana'; perMs: number; leftMs: number }[] = [];
  private vigilMs = 0;
  /** Acertos de ataque básico desde o último crítico garantido (Mãos do Oleiro). */
  private basicHits = 0;
  /** Reforços ativos, pelo identificador da habilidade. */
  readonly buffs = new Map<string, { def: ActionDef; leftMs: number; totalMs: number }>();
  /** Habilidades desde a última gratuita (Livro sem Nome), e o golpe reforçado da troca de arma. */
  private casts = 0;
  masterMs = 0;
  private masterRestMs = 0;
  shield: { left: number; max: number; leftMs: number; totalMs: number } | null = null;
  timeMs = 0;
  xp = 0;
  mana: number;
  kills = 0;
  private sinceHurtMs = 0;
  private sinceActMs = 1e9;
  /** Arma empunhada: desde o primeiro golpe até a luta acabar. O desenho guarda o livro quando é falso. */
  drawn = false;
  private events: SimEvent[] = [];
  private nextId = 1;
  private readonly spawnTimers: Map<string, number[]>;
  /** Áreas em que alguém já foi vencido: dali em diante, ninguém volta à vista do jogador. */
  private readonly thinned = new Set<string>();
  readonly quests: QuestLog;
  readonly errands: Errands;
  readonly opened: Set<string>;
  /** Barris ainda inteiros neste mapa, com o corpo de cada um. */
  readonly barrels = new Map<BarrelDef, Obstacle>();
  readonly documents: Set<string>;
  readonly places: Set<string>;
  readonly compass: Compass;
  private shopState: ShopState | null;
  /** Já saiu por uma passagem: nada mais acontece aqui. */
  left = false;

  constructor(o: WorldOptions) {
    // Morador ocupa lugar: ninguém passa por dentro.
    const solid = (p: Vec2, r: number, hard: boolean): Obstacle => ({ kind: 'circle', x: p.x, y: p.y, r, blocksProjectiles: hard, blocksSight: false }), clock = o.hero?.clock ?? 0;
    for (const b of BARRELS) if (b.map === o.map.id && (o.hero?.returns[`${b.map}/${b.id}`] ?? 0) <= clock) this.barrels.set(b, solid(b, BARREL_RADIUS, true));
    this.map = { ...o.map, spawnAreas: o.map.spawnAreas.map((a) => ({ ...a })), obstacles: [...o.map.obstacles, ...o.map.npcs.map((n) => solid(n, NPC_RADIUS, false)), ...CHESTS.filter((c) => c.map === o.map.id).map((c) => solid(c, CHEST_RADIUS, false)), ...this.barrels.values()] };
    this.data = o.data;
    this.rng = new Rng(o.seed);
    this.collision = new CollisionWorld(this.map);
    this.nav = new Navigator(this.map, this.collision);
    const h = this.hero = structuredClone(o.hero ?? newHero(o.weapon ?? 'sword'));
    this.inventory = new Inventory(h.inventory, BAG_SIZE + (hasPerk(h.ascension, 'satchel') ? EXTRA_BAG : 0));
    this.documents = new Set(h.documents); this.places = new Set(h.places); this.opened = new Set(h.opened); this.shopState = h.shop; this.compass = new Compass(h);
    this.quests = new QuestLog(h.quests, (e) => this.emit(e), (k) => (k.kind === 'read' ? this.documents.has(k.document) : k.kind === 'visit' && [...this.places].some((v) => v.endsWith(`/${k.place}`))));
    this.errands = new Errands(this);
    for (const id of this.quests.done) this.ease(id);
    this.arsenal = new Arsenal(o.data, h, (e) => this.emit(e));
    this.player = this.createPlayer(h.level);
    this.refreshStats();
    const p = this.player, at = h.pos ?? o.map.portals.find((d) => d.id === h.door)?.exit ?? o.map.places.find((l) => l.stone && l.id === h.door);
    if (at && at.x > 0 && at.y > 0 && at.x < o.map.width && at.y < o.map.height && !this.collision.overlaps(at, p.radius)) { p.pos = { x: at.x, y: at.y }; p.prev = { ...p.pos }; }
    p.hp = Math.min(p.maxHp, h.hp ?? p.maxHp);
    this.mana = Math.min(this.maxMana, h.mana ?? this.maxMana);
    this.xp = h.xp; this.kills = h.kills;
    this.controller = new PlayerController(this);
    this.spawnTimers = new Map(this.map.spawnAreas.map((a) => [a.id, Array.from({ length: a.maxAlive }, () => Math.max(0, (h.returns[`${o.map.id}/${a.id}`] ?? 0) - h.clock))]));
    this.updateSpawns();
  }

  get stats(): HeroStats { return this.statsBy[this.arsenal.current]; }
  /** Defesa e esquiva do personagem com a arma que está na mão. */
  get block(): PlayerDef['block'] { return { ...this.data.player.block, ...this.arsenal.weapon.block }; }
  get dodge(): PlayerDef['dodge'] { return { ...this.data.player.dodge, ...this.arsenal.weapon.dodge }; }
  get maxMana(): number { return this.stats.maxMana; }
  get dodgeCooldownScale(): number { return (1 - this.stats.dodge) * (this.has('swiftDodge') ? 1 - UNIQUE.swiftDodge.cooldown : 1); }
  private has(e: UniqueEffect): boolean { return this.stats.effects.has(e); }
  perk(id: AscensionPerk): boolean { return hasPerk(this.hero.ascension, id); }
  /** Soma de um reforço entre os ativos. */
  boost(k: 'power' | 'haste' | 'speed' | 'guard' | 'thorns' | 'mana'): number {
    let n = 0;
    for (const b of this.buffs.values()) if (b.def.effect.kind === 'buff') n += b.def.effect[k] ?? 0;
    return n;
  }
  get speedBonus(): number { return this.stats.speed + this.boost('speed'); }
  costOf(def: ActionDef): number { return this.has('freeCast') && this.casts >= UNIQUE.freeCast.every ? 0 : def.manaCost; }
  pay(def: ActionDef): void {
    const cost = this.costOf(def);
    this.casts = cost < def.manaCost ? 0 : this.casts + 1;
    this.mana -= cost;
  }
  onSwitch(): void {
    this.refreshStats();
    if (!this.perk('weaponMaster') || this.masterRestMs > 0) return;
    this.masterMs = WEAPON_MASTER.windowMs; this.masterRestMs = WEAPON_MASTER.everyMs;
  }
  /** Ritmo da ação: a velocidade de ataque encurta só os golpes básicos. */
  paceOf(a: Actor): number {
    if (a.kind === 'enemy') return a.action?.phase === 'recovery' ? (this.enemies.get(a.id)?.recoveryPace ?? 1) : 1;
    return a.action && isBasic(a.action.def) ? 1 + this.stats.haste + this.boost('haste') : 1;
  }
  get xpToNext(): number { return xpToNext(this.player.level); }

  emit(e: SimEvent): void { this.events.push(e); }
  drainEvents(): SimEvent[] { const e = this.events; this.events = []; return e; }

  /** Refaz os números do personagem. Chamar sempre que nível, atributos, peças ou arma mudarem. */
  refreshStats(): void {
    const p = this.player, points = heroPoints(this.hero);
    this.statsBy = Object.fromEntries(WEAPON_IDS.map((w) => [w, derive(this.data.player, p.level, points, this.inventory.gear, w)])) as Record<WeaponId, HeroStats>;
    const s = this.stats;
    p.maxHp = s.maxHp; p.hp = Math.min(p.hp, p.maxHp); p.power = s.power; p.defense = s.defense;
    this.mana = Math.min(this.mana, s.maxMana);
  }

  /** Retrato para salvar. Quem fecha o jogo caído volta de pé, no ponto inicial. */
  snapshot(): HeroState {
    const p = this.player, dead = p.state === 'dead';
    return structuredClone({
      ...this.hero, level: p.level, xp: this.xp, kills: this.kills,
      hp: dead ? null : p.hp, mana: dead ? null : this.mana, map: this.map.id, pos: dead ? null : p.pos, door: null,
      quests: this.quests.snapshot(), documents: [...this.documents], places: [...this.places], opened: [...this.opened], shop: this.shopState, markers: this.compass.markers, guide: this.compass.guide,
      weapon: this.arsenal.current, quick: this.arsenal.quick, proficiency: this.arsenal.proficiency, loadouts: this.arsenal.loadouts, inventory: this.inventory.snapshot(),
    });
  }

  /* ---------- Escolhas do jogador fora do combate ---------- */

  get freePoints(): number { return freePoints(this.player.level, this.hero.spent); }
  spend(a: AttributeId, n = 1): boolean {
    if (n < 1 || n > this.freePoints) return false;
    this.hero.spent[a] += n;
    this.refreshStats();
    return true;
  }
  resetPoints(): void { this.hero.spent = zeroAttributes(); this.refreshStats(); }
  equipItem(uid: number, slot?: SlotId): boolean { const ok = this.inventory.equip(uid, this.hero.ascension > 0 ? MAX_LEVEL : this.player.level, slot); if (ok) this.refreshStats(); return ok; }
  unequipItem(slot: SlotId): boolean { const ok = this.inventory.unequip(slot); if (ok) this.refreshStats(); return ok; }

  setQuick(key: 0 | 1 | 2, id: WeaponId): void {
    const was = this.arsenal.current;
    this.arsenal.setQuick(key, id);
    if (this.arsenal.current === was) return;
    this.controller.endCombo();
    this.refreshStats();
  }

  get canAscend(): boolean { return this.player.level >= MAX_LEVEL && this.hero.ascension < ASCENSION.max && this.player.state !== 'dead'; }
  /** Volta ao nível 1 com um bônus permanente. Peças, materiais, missões, proficiência e habilidades ficam. */
  ascend(): boolean {
    if (!this.canAscend) return false;
    const p = this.player;
    this.hero.ascension++;
    this.hero.spent = zeroAttributes();
    p.level = 1; this.xp = 0; this.shopState = null;
    if (this.perk('satchel')) this.inventory.size = BAG_SIZE + EXTRA_BAG;
    this.refreshStats();
    p.hp = p.maxHp; this.mana = this.maxMana;
    this.emit({ type: 'ascend', ascension: this.hero.ascension });
    return true;
  }

  /* ---------- Moradores, papéis, missões e loja ---------- */

  /** O que está ao alcance da mão, do mais perto para o mais longe. */
  get nearby(): { kind: 'npc'; spot: NpcSpot } | { kind: 'document'; spot: DocumentSpot } | { kind: 'stone'; spot: Place } | { kind: 'chest'; spot: ChestDef } | { kind: 'spot'; spot: SpotDef } | null {
    const p = this.player;
    if (p.state === 'dead') return null;
    const all = [...this.map.npcs.map((spot) => ({ kind: 'npc' as const, spot })), ...this.map.documents.filter((d) => !this.documents.has(d.id)).map((spot) => ({ kind: 'document' as const, spot })), ...this.map.places.filter((l) => l.stone).map((spot) => ({ kind: 'stone' as const, spot })),
      ...CHESTS.filter((c) => c.map === this.map.id && !this.opened.has(`${c.map}/${c.id}`)).map((spot) => ({ kind: 'chest' as const, spot })), ...this.errands.usable().map((spot) => ({ kind: 'spot' as const, spot }))];
    const near = all.map((o) => ({ o, d: dist(p.pos, o.spot) })).filter((x) => x.d <= TALK_RANGE).sort((a, b) => a.d - b.d)[0];
    return near?.o ?? null;
  }

  read(id: string): boolean {
    if (!DOCUMENTS[id] || this.documents.has(id)) return false;
    this.documents.add(id);
    this.quests.onRead(id);
    return true;
  }

  openChest(id: string): boolean {
    const c = CHESTS.find((x) => x.map === this.map.id && x.id === id), key = `${this.map.id}/${id}`, inv = this.inventory;
    if (!c || this.opened.has(key)) return false;
    this.opened.add(key);
    const level = Math.max(c.level, Math.min(c.level + CHEST.span, this.player.level)), at = { x: c.x, y: c.y + 30 };
    const kinds: ItemKind[] = [...this.arsenal.quick, 'helmet', 'chest', 'gloves', 'pants', 'boots', 'ring', 'amulet'], kind = kinds[Math.floor(this.rng.next() * kinds.length)] ?? 'ring';
    this.dropAt(at, { kind: 'coins', amount: Math.round((CHEST.coins.base + CHEST.coins.perLevel * level) * this.rng.range(0.8, 1.2)) });
    this.dropAt(at, { kind: 'stack', id: 'potion-health', amount: CHEST.potions });
    this.dropAt(at, { kind: 'item', item: rollItem(this.rng, inv.newUid(), kind, level, c.rarity, this.clothShare) });
    this.emit({ type: 'chest', id, rarity: c.rarity, pos: { x: c.x, y: c.y } });
    return true;
  }

  /** Quebra os barris que `hit` alcança. */
  private smash(hit: (b: BarrelDef) => boolean): void {
    for (const [b, body] of this.barrels) {
      if (!hit(b)) continue;
      this.barrels.delete(b);
      this.collision.remove(body);
      this.hero.returns[`${this.map.id}/${b.id}`] = Math.round(this.hero.clock + BARREL.everyMs);
      if (this.rng.next() < BARREL.coins.chance) this.dropAt(b, { kind: 'coins', amount: Math.round(this.rng.range(BARREL.coins.min, BARREL.coins.max)) });
      if (this.rng.next() < BARREL.potion) this.dropAt(b, { kind: 'stack', id: 'potion-health', amount: 1 });
      this.emit({ type: 'barrel', id: b.id, pos: { x: b.x, y: b.y } });
    }
  }

  acceptQuest(id: string): boolean {
    if (!this.quests.accept(id)) return false;
    const d = QUESTS[id]?.duel;
    if (d) { delete this.hero.returns[`${QUESTS[id]?.where.map}/${d.area}`]; this.renew(d.area); }
    return true;
  }
  /** Uma missão concluída pode deixar uma área mais vazia. */
  private ease(id: string): void {
    const q = QUESTS[id], area = q?.eases && q.where.map === this.map.id && this.map.spawnAreas.find((a) => a.id === q.eases?.area);
    if (area && q.eases) { area.maxAlive = Math.max(1, area.maxAlive - q.eases.less); if (this.spawnTimers) this.renew(area.id); }
  }
  /** Recomeça uma área: quem está nela sai de cena e os novos já podem vir. */
  private renew(id: string): void {
    const area = this.map.spawnAreas.find((a) => a.id === id);
    if (!area) return;
    for (const e of [...this.enemies.values()]) if (e.area === area) this.banish(e.actor.id);
    this.spawnTimers.set(id, Array.from({ length: area.maxAlive }, () => 0));
  }
  banish(id: number): void {
    const e = this.enemies.get(id);
    if (!e || e.actor.state === 'dead') return;
    this.dismiss(id);
    this.enemies.delete(id);
    this.awake = this.awake.filter((x) => x !== e);
    this.emit({ type: 'despawn', actorId: id });
  }
  /** Inimigo que chega de longe, por missão: a uma distância entre as duas de `near`, num lugar de onde haja caminho até lá. */
  raider(enemy: string, level: number, near: Vec2, [min, max]: readonly [number, number]): EnemyBrain | null {
    const def = scaleEnemy(this.enemyDef(enemy), level, this.data.player);
    for (let i = 0; i < 24; i++) {
      const a = this.rng.range(0, Math.PI * 2), r = this.rng.range(min, max), at = { x: near.x + Math.cos(a) * r, y: near.y + Math.sin(a) * r };
      if (this.collision.overlaps(at, def.radius) || dist(at, this.player.pos) < RAID_CLEARANCE || !this.nav.next(at, near, def.radius)) continue;
      return this.spawnEnemy(def, at, { id: '', enemyId: enemy, x: near.x, y: near.y, radius: 80, maxAlive: 0, respawnMs: 0 });
    }
    return null;
  }

  /** O que custa a próxima melhoria desta peça; nulo se ela já chegou ao fim. Dos materiais que servem, vale o que há de sobra. */
  upgradeCost(item: Item): { coins: number; material: string; amount: number; have: number } | null {
    const n = item.plus ?? 0, step = UPGRADE.coins.steps[n], amount = UPGRADE.material[n];
    if (step === undefined || amount === undefined) return null;
    const have = (id: string) => this.inventory.stacks[id] ?? 0, material = [...materialOf(kindOf(item))].sort((a, b) => have(b) - have(a))[0] ?? 'leather';
    return { coins: Math.round((UPGRADE.coins.base + UPGRADE.coins.perLevel * item.level) * step), material, amount, have: have(material) };
  }
  /** Melhora uma peça vestida. */
  upgradeItem(uid: number): boolean {
    const inv = this.inventory, item = Object.values(inv.gear).find((i) => i?.uid === uid), cost = item && this.upgradeCost(item);
    if (!item || !cost || inv.coins < cost.coins || cost.have < cost.amount) return false;
    inv.coins -= cost.coins;
    for (let i = 0; i < cost.amount; i++) inv.takeStack(cost.material);
    item.plus = (item.plus ?? 0) + 1;
    this.refreshStats();
    return true;
  }

  /** Entrega a missão e recebe a recompensa. Falso se não está pronta ou se falta lugar na mochila para a peça. */
  finishQuest(id: string): { quest: QuestDef; item: Item | null } | null {
    const inv = this.inventory, quest = inv.full && this.givesGear(id) ? null : this.quests.finish(id);
    if (!quest) return null;
    const r = quest.reward;
    inv.coins += r.coins;
    if (r.potions) { inv.addStack('potion-health', Math.ceil(r.potions * 0.6)); if (r.potions > 1) inv.addStack('potion-mana', Math.floor(r.potions * 0.4)); }
    let item: Item | null = null;
    if (r.gear) {
      // Arma de recompensa é sempre da família que está na mão.
      const kinds = r.gear.kinds === 'weapon' ? [this.arsenal.current] : r.gear.kinds, kind = kinds[Math.floor(this.rng.next() * kinds.length)] ?? 'ring';
      item = { ...rollItem(this.rng, inv.newUid(), kind, Math.max(quest.level, 1), r.gear.rarity, this.clothShare), ...(r.gear.unique ? { unique: r.gear.unique } : {}) };
      inv.add(item);
    }
    this.ease(quest.id);
    this.gainXp(Math.round(xpToNext(quest.level) * r.xp));
    return { quest, item };
  }
  /** Chance de um chapéu ou uma túnica no lugar de elmo e peitoral: alta para quem leva cajado ou livro nas teclas. */
  private get clothShare(): number { return this.arsenal.quick.some((q) => SPELL_WEAPONS.includes(q)) ? CLOTH.share.caster : CLOTH.share.other; }
  givesGear(id: string): boolean { return !!QUESTS[id]?.reward.gear; }

  /** Vitrine do ferreiro, renovada de tempos em tempos. */
  get stock(): ShopState {
    if (!this.shopState || isStale(this.shopState, this.player.level, this.hero.clock)) this.shopState = rollStock(this.rng, this.inventory, this.player.level, this.hero.clock, this.arsenal.quick, this.clothShare);
    return this.shopState;
  }
  buyItem(uid: number): boolean {
    const s = this.stock, i = s.items.findIndex((x) => x.uid === uid), item = s.items[i], inv = this.inventory;
    if (!item || inv.full || inv.coins < priceOf(item)) return false;
    inv.coins -= priceOf(item);
    s.items.splice(i, 1);
    return inv.add(item);
  }
  buyStack(id: string, n = 1): boolean {
    const price = STACKS[id]?.price, inv = this.inventory;
    if (!price || n < 1 || inv.coins < price * n) return false;
    inv.coins -= price * n;
    inv.addStack(id, n);
    return true;
  }
  sellItem(uid: number): number { return this.inventory.dismantle(uid); }
  sellStack(id: string, n: number): number {
    const def = STACKS[id];
    let coins = 0;
    for (let i = 0; def && i < n && this.inventory.takeStack(id); i++) coins += def.value;
    this.inventory.coins += coins;
    return coins;
  }

  private explore(): void {
    const p = this.player;
    if (p.state === 'dead') return;
    const there = this.compass.arrive(this.map.id, p.pos);
    if (there) this.emit({ type: 'arrived', name: there.name });
    for (const l of this.map.places) {
      // Um marco fica dentro de outros lugares: só importa a primeira vez.
      if (l.stone) {
        const key = `${this.map.id}/${l.id}`;
        if (dist(p.pos, l) <= l.radius && !this.places.has(key)) { this.places.add(key); this.emit({ type: 'place', id: l.id, name: l.name, first: true }); this.quests.onVisit(l.id); }
        continue;
      }
      const here = dist(p.pos, l) <= l.radius;
      if (here && this.at !== l.id) {
        const key = `${this.map.id}/${l.id}`, first = !this.places.has(key);
        this.at = l.id; this.places.add(key);
        this.emit({ type: 'place', id: l.id, name: l.name, first });
        if (first) this.quests.onVisit(l.id);
      } else if (!here && this.at === l.id) this.at = null;
    }
    for (const d of this.map.portals) {
      if (p.pos.x < d.x || p.pos.y < d.y || p.pos.x > d.x + d.w || p.pos.y > d.y + d.h) continue;
      this.left = true;
      this.emit({ type: 'portal', to: d.to, door: d.door });
      return;
    }
  }
  private at: string | null = null;

  potionLeftMs(id: PotionId): number { return this.potionCooldown.get(id) ?? 0; }
  drink(id: PotionId): boolean {
    const p = this.player, def = STACKS[id]?.potion;
    if (!def || p.state === 'dead') return false;
    const max = def.restores === 'hp' ? p.maxHp : this.maxMana;
    const deny = (reason: 'empty' | 'cooldown' | 'full') => { this.emit({ type: 'potionDenied', id, reason }); return false; };
    if (this.potionLeftMs(id) > 0) return deny('cooldown');
    if ((def.restores === 'hp' ? p.hp : this.mana) >= max) return deny('full');
    if (!this.inventory.takeStack(id)) return deny('empty');
    this.potionCooldown.set(id, def.cooldownMs);
    this.healing.push({ restores: def.restores, perMs: (max * def.share) / def.ms, leftMs: def.ms });
    if (def.restores === 'hp') p.poison = null;
    this.emit({ type: 'potion', id });
    return true;
  }

  private tickPotions(): void {
    for (const [id, ms] of this.potionCooldown) if (ms <= STEP_MS) this.potionCooldown.delete(id); else this.potionCooldown.set(id, ms - STEP_MS);
    this.vigilMs = Math.max(0, this.vigilMs - STEP_MS);
    if (this.player.state === 'dead') { this.healing.length = 0; return; }
    for (let i = this.healing.length - 1; i >= 0; i--) {
      const h = this.healing[i];
      if (!h) continue;
      const n = h.perMs * Math.min(STEP_MS, h.leftMs);
      if (h.restores === 'hp') this.heal(n); else this.mana = Math.min(this.maxMana, this.mana + n);
      if ((h.leftMs -= STEP_MS) <= 0) this.healing.splice(i, 1);
    }
  }

  /** Alguém vivo ainda está atrás do jogador. */
  get hunted(): boolean { return this.awake.some((e) => e.actor.state !== 'dead' && e.fighting); }

  private heal(n: number): void { const p = this.player; p.hp = Math.min(p.maxHp, p.hp + n); }

  /** Avança exatamente um passo de 1/60 s. */
  step(cmd: PlayerCommand): void {
    if (this.left) return;
    this.timeMs += STEP_MS; this.hero.clock += STEP_MS;
    this.mana = Math.min(this.maxMana, this.mana + ((this.stats.manaRegen + this.boost('mana')) * STEP_MS) / 1000);
    this.rest();
    this.tickPotions();
    for (const [id, b] of this.buffs) if ((b.leftMs -= STEP_MS) <= 0) this.endBuff(id);
    this.masterMs = Math.max(0, this.masterMs - STEP_MS); this.masterRestMs = Math.max(0, this.masterRestMs - STEP_MS);
    if (this.shield && (this.shield.leftMs -= STEP_MS) <= 0) this.dropShield();
    this.controller.readInput(cmd);
    this.tickStatus(this.player);
    if (this.tickActor(this.player)) this.controller.update(cmd);
    this.rouse();
    for (const e of this.awake) {
      this.tickStatus(e.actor);
      if (this.tickActor(e.actor)) e.update();
      if (e.actor.state === 'dead' && e.actor.stateMs > CORPSE_MS) {
        this.enemies.delete(e.actor.id);
        this.emit({ type: 'despawn', actorId: e.actor.id });
      }
    }
    this.moveActor(this.player);
    for (const e of this.awake) this.moveActor(e.actor);
    this.separateEnemies();
    this.updateProjectiles();
    this.updateAreas();
    this.updateDrops();
    this.updateSpawns();
    this.explore();
    this.errands.step();
  }

  /** Acorda quem está perto ou já se envolveu; os outros esperam parados. */
  private rouse(): void {
    const p = this.player.pos;
    this.awake = [...this.enemies.values()].filter((e) => e.mode !== 'patrol' || e.actor.state === 'dead' || dist(e.actor.pos, p) < WAKE_RANGE);
  }

  private rest(): void {
    const p = this.player, d = this.data.player;
    this.sinceHurtMs += STEP_MS; this.sinceActMs += STEP_MS;
    if (p.action || p.state === 'blocking') { this.sinceActMs = 0; this.drawn = true; }
    else if (this.drawn && Math.min(this.sinceActMs, this.sinceHurtMs) >= d.calmMs && !this.hunted) this.drawn = false;
    if (p.state === 'dead' || this.sinceHurtMs < d.restDelayMs) return;
    this.heal((p.maxHp * d.restHealPerSec * (this.has('steadyStep') ? 1 + UNIQUE.steadyStep.rest : 1) * STEP_MS) / 1000);
  }

  /** O marco descoberto mais próximo; sem nenhum, o começo do mapa. */
  private haven(from: Vec2): Vec2 {
    const known = this.map.places.filter((l) => l.stone && this.places.has(`${this.map.id}/${l.id}`)).sort((a, b) => dist(a, from) - dist(b, from))[0];
    return known ? { x: known.x, y: known.y } : { ...this.map.playerSpawn };
  }

  /** Viaja até outro marco deste mapa. Só de pé, junto de um marco, e para um já descoberto. */
  warp(id: string): boolean {
    const to = this.map.places.find((l) => l.stone && l.id === id), p = this.player;
    if (!to || this.errands.carrying || this.nearby?.kind !== 'stone' || !this.places.has(`${this.map.id}/${id}`)) return false;
    const from = { ...p.pos };
    p.pos = { x: to.x, y: to.y }; p.prev = { ...p.pos }; p.knock = { x: 0, y: 0 };
    for (const e of this.enemies.values()) e.forget();
    this.emit({ type: 'warp', from, to: { ...p.pos } });
    return true;
  }

  /** Renasce no marco mais próximo, com o mundo sem ameaças pendentes. */
  respawnPlayer(): void {
    const p = this.player;
    if (p.state !== 'dead') return;
    for (const q of [...this.projectiles.values()]) this.endProjectile(q, 'cleared');
    for (const id of [...this.areas.keys()]) this.endArea(id);
    this.shield = null; this.masterMs = 0;
    for (const id of [...this.buffs.keys()]) this.endBuff(id);
    const at = this.haven(p.pos);
    Object.assign(p, { ...this.createPlayer(p.level), id: p.id, pos: at, prev: { ...at } });
    this.refreshStats();
    p.hp = p.maxHp;
    this.mana = this.maxMana;
    p.invulnerableMs = 1500;
    this.controller.reset();
    for (const e of this.enemies.values()) e.forget();
    this.emit({ type: 'respawn', actorId: p.id });
  }

  /* ---------- Ações e dano ---------- */

  startAction(a: Actor, def: ActionDef, angle: number): boolean {
    if (!setState(a, isMelee(def.effect) ? 'attacking' : 'casting')) return false;
    a.action = { def, phase: 'windup', phaseMs: 0, angle, hitIds: new Set(), fired: false, strike: 0 };
    a.facing = angle;
    this.emit({ type: 'actionStart', actorId: a.id, actionId: def.id, clip: def.clip });
    return true;
  }

  /** Avança as fases. Retorna false quando a ação terminou. */
  updateAction(a: Actor): boolean {
    const act = a.action;
    if (!act) return false;
    act.phaseMs += STEP_MS * this.paceOf(a);
    if (act.phase === 'windup' && act.phaseMs >= act.def.windupMs) {
      act.phase = 'active'; act.phaseMs -= act.def.windupMs;
      this.beginStrike(a);
    }
    if (act.phase === 'active') {
      if (isMelee(act.def.effect)) this.meleeSweep(a);
      else if (!act.fired && !landing(act.def)) { act.fired = true; this.release(a, act.def, act.angle); }
      if (act.phaseMs >= act.def.activeMs) {
        act.phaseMs -= act.def.activeMs;
        if (landing(act.def)) this.release(a, act.def, act.angle);
        if (act.strike + 1 < (act.def.strikes ?? 1) && !(a.kind === 'player' && this.controller.wantsOut())) {
          act.strike++; act.fired = false; act.hitIds.clear();
          // Cada golpe da sequência volta a procurar o alvo.
          const t = a.kind === 'player' ? this.controller.targeting.current : null;
          if (t) a.facing = act.angle = angleTo(a.pos, t.pos);
          this.beginStrike(a);
        } else act.phase = 'recovery';
      }
    }
    return !(act.phase === 'recovery' && act.phaseMs >= act.def.recoveryMs);
  }

  private beginStrike(a: Actor): void {
    const act = a.action;
    if (!act) return;
    if (act.def.shadow) this.shadowStep(a, act.def.shadow, act.strike);
    this.emit({ type: 'actionActive', actorId: a.id, actionId: act.def.id, angle: act.angle, strike: act.strike });
    if (a.kind === 'player') this.strikeProps(a, act.def, act.angle);
  }

  /** O que não é golpe corpo a corpo: projéteis, áreas no chão e escudo. */
  private release(a: Actor, def: ActionDef, angle: number): void {
    const e = def.effect;
    if (e.kind === 'projectile') {
      const n = e.count ?? 1, spread = ((e.spreadDeg ?? 0) * Math.PI) / 180;
      for (let i = 0; i < n; i++) this.fire(a, def, angle + (n > 1 ? (i / (n - 1) - 0.5) * spread : spread ? this.rng.range(-0.5, 0.5) * spread : 0));
    } else if (e.kind === 'area') this.openArea(a, def, angle);
    else if (e.kind === 'buff') {
      this.buffs.set(def.id, { def, leftMs: e.ms, totalMs: e.ms });
      this.emit({ type: 'buff', id: def.id, on: true });
    }
    else if (e.kind === 'summon') this.callAllies(a, e);
    else if (e.kind === 'shield') {
      const max = Math.round(a.maxHp * e.amount);
      this.shield = { left: max, max, leftMs: e.ms, totalMs: e.ms };
      this.emit({ type: 'shield', on: true });
    }
    if (def.blink) this.blink(a, def.blink);
  }

  private blink(a: Actor, distance: number): void {
    const from = { ...a.pos }, ang = this.controller.blinkAngle();
    const at = (d: number) => ({ x: from.x + Math.cos(ang) * d, y: from.y + Math.sin(ang) * d });
    const free = this.collision.sweep(from, at(distance), a.radius);
    let d = free === null ? distance : Math.max(0, distance * free - 2);
    while (d > 0 && (this.collision.overlaps(at(d), a.radius))) d -= 8;
    a.pos = at(Math.max(0, d)); a.prev = { ...a.pos };
    this.emit({ type: 'blink', actorId: a.id, from, to: { ...a.pos } });
  }

  private endBuff(id: string): void { if (this.buffs.delete(id)) this.emit({ type: 'buff', id, on: false }); }

  /** Surge às costas do alvo. Numa sequência, procura a cada golpe outro inimigo por perto. */
  private shadowStep(a: Actor, range: number, strike: number): void {
    const act = a.action, now = this.controller.targeting.current;
    if (!act) return;
    const near = this.targetsOf(a).filter((t) => dist(a.pos, t.pos) <= range && this.collision.lineOfSight(a.pos, t.pos)).sort((x, y) => x.id - y.id);
    const t = (act.def.strikes ?? 1) > 1 && near.length > 1 ? near[strike % near.length] : near.find((x) => x === now) ?? near[0];
    if (!t) return;
    const from = { ...a.pos }, gap = t.radius + a.radius + 12;
    for (const off of [0, 0.5, -0.5, 1, -1, 1.6, -1.6, 2.4, -2.4]) {
      const ang = t.facing + Math.PI + off, to = { x: t.pos.x + Math.cos(ang) * gap, y: t.pos.y + Math.sin(ang) * gap };
      if (this.collision.overlaps(to, a.radius) || !this.collision.lineOfSight(t.pos, to)) continue;
      a.pos = to; a.prev = { ...to };
      this.emit({ type: 'blink', actorId: a.id, from, to: { ...to } });
      break;
    }
    a.facing = act.angle = angleTo(a.pos, t.pos);
  }

  private dropShield(): void { this.shield = null; this.emit({ type: 'shield', on: false }); }

  /** Aliados vivos chamados por este ator. */
  summonedBy(id: number): number { let n = 0; for (const e of this.enemies.values()) if (e.summoner === id && e.actor.state !== 'dead') n++; return n; }

  private callAllies(a: Actor, e: Extract<EffectDef, { kind: 'summon' }>): void {
    const owner = this.enemies.get(a.id);
    if (!owner) return;
    const def = { ...scaleEnemy(this.enemyDef(e.enemy), a.level, this.data.player), xp: 0, loot: [] }, area = { ...owner.area, id: '' };
    for (let i = 0; i < e.count && this.summonedBy(a.id) < e.max; i++) {
      for (let k = 0; k < 12; k++) {
        const ang = this.rng.range(0, Math.PI * 2), r = a.radius + this.rng.range(50, 120), at = { x: a.pos.x + Math.cos(ang) * r, y: a.pos.y + Math.sin(ang) * r };
        if (this.collision.overlaps(at, def.radius) || !this.collision.lineOfSight(a.pos, at)) continue;
        const brain = this.spawnEnemy(def, at, area, a.id);
        this.emit({ type: 'summon', actorId: brain.actor.id, pos: at });
        brain.onHurt();
        break;
      }
    }
  }

  /** Quem foi chamado não sobrevive a quem chamou. */
  private dismiss(id: number): void {
    for (const e of this.enemies.values()) if (e.summoner === id && e.actor.state !== 'dead') { setState(e.actor, 'dead'); this.emit({ type: 'death', actorId: e.actor.id, pos: { ...e.actor.pos }, angle: 0 }); }
    for (const x of [...this.areas.values()]) if (x.ownerId === id) this.endArea(x.id);
  }

  crash(a: Actor, ms: number): void {
    const angle = (a.action?.angle ?? a.facing) + Math.PI;
    setState(a, 'idle');
    this.stagger(a, ms, angle, 160, true);
    this.enemies.get(a.id)?.staggered();
    this.emit({ type: 'crash', actorId: a.id, pos: { ...a.pos } });
  }

  private targetsOf(a: Actor): Actor[] {
    if (a.kind === 'enemy') return this.player.state === 'dead' ? [] : [this.player];
    return this.awake.map((e) => e.actor).filter((e) => e.state !== 'dead');
  }

  /** Golpe que encosta em pedra, árvore ou barril: só efeito, sem gastar o golpe. */
  private strikeProps(a: Actor, def: ActionDef, angle: number): void {
    const e = def.effect;
    if (!isMelee(e)) return;
    const reach = e.kind === 'arc' ? e.range : e.length, half = e.kind === 'arc' ? (e.angleDeg * Math.PI) / 360 : 0.35;
    this.smash((b) => dist(a.pos, b) <= reach + BARREL_RADIUS && Math.abs(angleDiff(angle, angleTo(a.pos, b))) <= half + 0.2);
    const at = e.kind === 'arc' ? this.collision.struck(a.pos, angle, e.range, (e.angleDeg * Math.PI) / 360) : this.collision.struck(a.pos, angle, e.length, 0.25);
    if (at) this.emit({ type: 'propHit', pos: at, angle: angleTo(a.pos, at) });
  }

  private meleeSweep(a: Actor): void {
    const act = a.action;
    if (!act) return;
    const e = act.def.effect;
    if (!isMelee(e)) return;
    for (const t of this.targetsOf(a)) {
      if (act.hitIds.has(t.id)) continue;
      const d = dist(a.pos, t.pos);
      let inside: boolean;
      if (e.kind === 'arc') {
        // Alvo colado conta mesmo de lado: a folga angular cresce com a proximidade.
        const slack = Math.asin(Math.min(1, t.radius / Math.max(d, t.radius)));
        inside = d <= e.range + t.radius && Math.abs(angleDiff(act.angle, angleTo(a.pos, t.pos))) <= (e.angleDeg * Math.PI) / 360 + slack;
      } else {
        const end = { x: a.pos.x + Math.cos(act.angle) * e.length, y: a.pos.y + Math.sin(act.angle) * e.length };
        inside = segmentCircle(a.pos, end, t.pos, e.width / 2 + t.radius) !== null;
      }
      if (!inside || !this.collision.lineOfSight(a.pos, t.pos)) continue;
      act.hitIds.add(t.id);
      this.applyHit(a, t, act.def, d > 1 ? angleTo(a.pos, t.pos) : act.angle, a);
    }
  }

  private fire(a: Actor, def: ActionDef, angle: number): void {
    const e = def.effect;
    if (e.kind !== 'projectile') return;
    // Nasce na borda do atirador; se houver parede ali, nasce no próprio corpo e colide em seguida.
    const tip = { x: a.pos.x + Math.cos(angle) * (a.radius + 14), y: a.pos.y + Math.sin(angle) * (a.radius + 14) };
    const pos = this.collision.sweep(a.pos, tip, e.radius * 0.5) === null ? tip : { ...a.pos };
    const p: Projectile = {
      id: this.nextId++, ownerId: a.id, visual: e.visual, pos, prev: { ...pos },
      vel: { x: Math.cos(angle) * e.speed, y: Math.sin(angle) * e.speed }, radius: e.radius, travelled: 0, def, hitIds: new Set(),
      targetId: a.kind === 'player' ? (this.controller.targeting.current?.id ?? null) : this.player.id, bouncesLeft: e.bounces ?? 0,
      ricochetsLeft: e.ricochets ?? 0, rehitMs: e.rehitMs ?? 0, back: false,
    };
    this.projectiles.set(p.id, p);
    this.emit({ type: 'projectileSpawn', id: p.id, visual: p.visual, pos: { ...pos }, angle });
  }

  applyHit(source: Actor, t: Actor, def: ActionDef, angle: number, melee: Actor | null, center: Vec2 = source.pos): void {
    const e = def.effect, pd = this.data.player, guard = this.block;
    const targetIsPlayer = t.kind === 'player';
    if (t.state === 'dead') return;
    if (t.invulnerableMs > 0) { if (t.state === 'dodging') this.emit({ type: 'evade', actorId: t.id, pos: { ...t.pos }, perfect: e.staggerMs > 0 && this.controller.gainEvade() }); return; }

    let blocked = false;
    if (targetIsPlayer && t.state === 'blocking') {
      const from = angleTo(t.pos, source.pos);
      blocked = Math.abs(angleDiff(t.facing, from)) <= (guard.arcDeg * Math.PI) / 360;
      if (blocked) this.controller.onBlocked();
      if (blocked && this.controller.canCounter()) {
        this.controller.gainCounter();
        this.emit({ type: 'counter', actorId: t.id, sourceId: source.id, pos: { ...t.pos }, angle: from });
        t.hitstopMs = Math.max(t.hitstopMs, 90);
        if (melee) { this.stagger(melee, guard.counterStunMs, from, 260, true); melee.hitstopMs = 90; }
        return;
      }
    }

    const opening = source.kind === 'player' ? this.controller.consumeOpening() : 1, boosted = opening > 1, weapon = source.kind === 'player' ? weaponOf(def) : null;
    // Vale a arma que fez o golpe, mesmo que a mão já esteja com outra.
    const mine = source.kind === 'player' ? this.statsBy[weapon ?? this.arsenal.current] : null, basic = mine !== null && isBasic(def);
    const sure = e.sureCrit || (basic && mine.effects.has('openHand') && this.basicHits >= UNIQUE.openHand.every);
    if (basic) this.basicHits = sure ? 0 : this.basicHits + 1;
    const foe = targetIsPlayer ? undefined : this.enemies.get(t.id);
    const edge = mine ? this.edge(t, e) * (1 + this.boost('power')) * (this.masterMs > 0 ? 1 + WEAPON_MASTER.damage : 1) : 1;
    if (mine) this.masterMs = 0;
    const { amount: raw, crit } = rollDamage({
      power: mine ? mine.power * this.uniqueDamage(mine, t) * edge : source.power * (1 - (source.weak?.damage ?? 0)), attackerLevel: source.level, defense: t.defense * (1 - (e.ignoreDefense ?? 0)),
      multiplier: e.damage * opening * (weapon ? this.arsenal.bonus(weapon) : 1) * (1 + (e.execute ?? 0) * (1 - t.hp / t.maxHp)),
      critChance: !mine ? 0 : sure ? 1 : mine.crit, critMultiplier: mine?.critDamage ?? 1, variance: pd.damageVariance,
    }, this.rng);
    // Escudo de inimigo e resistências.
    const guarded = !!foe && !e.stunMs && foe.guards(source.pos), poise = foe?.def.poise ?? 1;
    const spell = weapon !== null && SPELL_WEAPONS.includes(weapon), soft = foe ? (1 - (spell ? foe.def.resist.magic : foe.def.resist.physical)) * (guarded ? 1 - (foe.def.guard?.reduction ?? 0) : 1) * (1 + (t.exposed?.damage ?? 0)) : 1 - this.boost('guard');
    blocked ||= guarded;
    const thick = targetIsPlayer && this.has('thickSkin') && t.hp > t.maxHp * UNIQUE.thickSkin.above ? 1 - UNIQUE.thickSkin.reduction : targetIsPlayer && this.has('lastLink') && t.hp < t.maxHp * UNIQUE.lastLink.below ? 1 - UNIQUE.lastLink.reduction : 1;
    const amount = blocked || thick < 1 || soft !== 1 ? Math.max(1, Math.round(raw * (blocked && targetIsPlayer ? 1 - guard.reduction : 1) * thick * soft)) : raw;
    const soaked = targetIsPlayer && this.shield ? Math.min(this.shield.left, amount) : 0, absorbed = soaked === amount;
    if (this.shield && soaked > 0 && (this.shield.left -= soaked) <= 0) this.dropShield();
    this.hurt(t, amount - soaked, weapon);
    if (targetIsPlayer) { this.sinceHurtMs = 0; this.controller.breakSprint(); if (source.kind === 'enemy') this.controller.targeting.onHurtBy(source); }
    t.hitstopMs = Math.max(t.hitstopMs, e.hitstopMs);
    if (melee) melee.hitstopMs = Math.max(melee.hitstopMs, e.hitstopMs);
    if (mine && e.leech) this.heal(amount * e.leech);
    this.emit({
      type: 'hit', sourceId: source.id, targetId: t.id, amount, crit, blocked, countered: boosted, absorbed, angle,
      pos: { ...t.pos }, hitstopMs: e.hitstopMs, actionId: def.id,
    });
    // Só os golpes sem custo devolvem mana.
    if (source.kind === 'player' && def.manaCost === 0) this.mana = Math.min(this.maxMana, this.mana + pd.manaOnHit);

    if (t.hp === 0) {
      this.kill(t, angle, e.knockback);
      if (foe) this.killPause(t, foe, melee);
      return;
    }
    if (basic) { this.elements(t, mine, weapon); if (t.hp === 0) return; }
    if (mine && crit && mine.effects.has('critFreeze')) t.slow = { scale: 1 - (foe?.def.poise ?? 1), leftMs: UNIQUE.critFreeze.ms, by: 'staff.freeze' };
    if (targetIsPlayer) {
      if (melee && this.boost('thorns') > 0) this.bite(melee, 'thorns', this.stats.power * this.boost('thorns'), this.arsenal.current);
      if (absorbed) return;
      if (blocked) this.push(t, angle, e.knockback * 0.35);
      else {
        // Poça e nuvem ferem sem interromper, e sem dar o respiro que um golpe dá.
        if (e.staggerMs > 0) { this.stagger(t, pd.hitStaggerMs, angle, e.knockback, false); t.invulnerableMs = pd.hitGraceMs; }
        if (e.pull) this.drag(t, source.pos, e.pull, source.radius + t.radius + 14);
        if (e.slow) t.slow = { scale: e.slow.scale, leftMs: e.slow.ms, by: def.id };
        if (e.burn) this.ignite(t, source.power * e.burn.damage * (1 - this.stats.ward), e.burn.ms, null);
        if (e.poison && !this.has('antivenom')) this.dose(t, source.power * e.poison.damage * (1 - this.stats.ward), e.poison.ms, null);
      }
    } else {
      const brain = foe;
      brain?.onHurt();
      if (mine && (e.bleed || (crit && mine.effects.has('bloodCrit'))) && !guarded) this.cut(t, mine.power * (weapon ? this.arsenal.bonus(weapon) : 1) * (e.bleed?.damage ?? UNIQUE.bloodCrit.damage), e.bleed?.ms ?? UNIQUE.bloodCrit.ms, weapon);
      if (e.rend && t.bleed) {
        const left = t.bleed.wounds.reduce((s, x) => s + x.perTick * x.ticksLeft, 0);
        t.bleed = null;
        this.bite(t, 'rend', left * e.rend, weapon);
        if (t.hp === 0) return;
      }
      if (guarded) { this.push(t, angle, e.knockback * 0.2); return; }
      if (e.slow) t.slow = { scale: 1 - (1 - e.slow.scale) * poise, leftMs: e.slow.ms, by: def.id };
      if (e.expose) t.exposed = { damage: e.expose.damage, leftMs: e.expose.ms };
      if (e.weaken) t.weak = { damage: e.weaken.damage * (0.5 + 0.5 * poise), leftMs: e.weaken.ms };
      if (e.burn) this.ignite(t, (mine?.power ?? source.power) * e.burn.damage * (weapon ? this.arsenal.bonus(weapon) : 1), e.burn.ms, weapon);
      if (e.stunMs && (!brain || brain.canStun())) { this.stagger(t, e.stunMs * poise, angle, e.knockback * poise, true); brain?.staggered(); }
      else if ((boosted && poise >= 1) || !brain || brain.canStagger()) { this.stagger(t, e.staggerMs, angle, e.knockback, false); brain?.staggered(); }
      else this.push(t, angle, e.knockback * 0.3 * poise);
      if (e.pull) this.drag(t, center, e.pull * poise, center === source.pos ? source.radius + t.radius + 14 : 10);
    }
  }

  /** O que a arma carrega entra só pelos golpes básicos: não multiplica habilidades. */
  private elements(t: Actor, mine: HeroStats, weapon: WeaponId | null): void {
    const { power, effects } = mine;
    if (effects.has('emberHits')) this.ignite(t, power * UNIQUE.emberHits.damage, UNIQUE.emberHits.ms, weapon);
    if (effects.has('venomHits')) this.dose(t, power * UNIQUE.venomHits.damage, UNIQUE.venomHits.ms, weapon);
    if (mine.flame > 0) this.ignite(t, power * mine.flame, ELEMENT.flame.ms, weapon);
    if (mine.venom > 0) this.dose(t, power * mine.venom, ELEMENT.venom.ms, weapon);
    if (mine.frost > 0 && !(t.slow && t.slow.scale < 1 - mine.frost)) t.slow = { scale: 1 - mine.frost * (this.enemies.get(t.id)?.def.poise ?? 1), leftMs: ELEMENT.frost.ms, by: 'staff.edge' };
    if (mine.storm > 0 && this.rng.next() < ELEMENT.storm.chance) this.bite(t, 'shock', power * mine.storm, weapon);
  }

  /** Vantagem de posição: pelas costas, ou na ponta da arma. */
  private edge(t: Actor, e: EffectDef): number {
    const p = this.player, foe = this.enemies.get(t.id);
    let k = 1;
    if (e.behind && (t.stunned || !foe?.fighting || Math.abs(angleDiff(t.facing, angleTo(t.pos, p.pos))) > BACK_ANGLE)) k += e.behind;
    if (e.tip && dist(p.pos, t.pos) >= e.tip.from) k += e.tip.damage;
    return k;
  }

  /** Arrasta até `gap` do ponto, sem passar dele: a velocidade do empurrão some em exponencial, e a distância total é v / decaimento. */
  private drag(t: Actor, to: Vec2, speed: number, gap: number): void {
    const v = Math.min(speed, Math.max(0, dist(t.pos, to) - gap) * KNOCK_DECAY), ang = angleTo(t.pos, to);
    t.knock = { x: Math.cos(ang) * v, y: Math.sin(ang) * v };
  }

  /** Abre mais uma ferida; com cinco abertas, a mais antiga fecha. */
  private cut(t: Actor, total: number, ms: number, weapon: WeaponId | null): void {
    const ticks = Math.max(1, Math.round(ms / BLEED_TICK_MS));
    t.bleed ??= { wounds: [], nextMs: BLEED_TICK_MS, weapon };
    t.bleed.weapon = weapon;
    t.bleed.wounds.push({ perTick: total / ticks, ticksLeft: ticks });
    if (t.bleed.wounds.length > MAX_WOUNDS) t.bleed.wounds.shift();
  }

  /** Dano que não vem de um golpe: sangue, feridas rasgadas, espinhos. */
  private bite(t: Actor, kind: BiteKind, power: number, weapon: WeaponId | null): void {
    if (t.state === 'dead') return;
    const k = 50 + 10 * this.player.level, amount = Math.max(1, Math.round(power * (k / (k + t.defense)) * (1 + (t.exposed?.damage ?? 0))));
    this.hurt(t, amount, weapon);
    this.enemies.get(t.id)?.onHurt();
    this.emit({ type: 'bite', kind, targetId: t.id, amount, pos: { ...t.pos } });
    if (t.hp === 0) this.kill(t, t.facing + Math.PI, 0);
  }

  private uniqueDamage(s: HeroStats, t: Actor): number {
    const p = this.player;
    let k = 1;
    if (s.effects.has('farShot') && dist(p.pos, t.pos) > UNIQUE.farShot.distance) k += UNIQUE.farShot.damage;
    if (s.effects.has('stunPower') && t.stunned) k += UNIQUE.stunPower.damage;
    if (s.effects.has('opener') && t.hp > t.maxHp * UNIQUE.opener.above) k += UNIQUE.opener.damage;
    if (s.effects.has('crowdHeart')) k += Math.min(UNIQUE.crowdHeart.max, UNIQUE.crowdHeart.perFoe * this.targetsOf(p).filter((f) => dist(f.pos, p.pos) <= UNIQUE.crowdHeart.range).length);
    if (s.effects.has('predator') && (t.burn || t.poison || t.slow || t.bleed)) k += UNIQUE.predator.damage;
    if (s.effects.has('lastFlame') && p.hp < p.maxHp * UNIQUE.lastFlame.below) k += UNIQUE.lastFlame.damage;
    return k;
  }

  private hurt(t: Actor, amount: number, weapon: WeaponId | null): void {
    const dealt = Math.min(t.hp, amount);
    t.hp -= dealt;
    if (t.kind === 'player' && t.hp === 0 && this.vigilMs <= 0 && this.has('vigil')) {
      t.hp = Math.round(t.maxHp * UNIQUE.vigil.heal);
      this.vigilMs = UNIQUE.vigil.cooldownMs;
      this.emit({ type: 'saved', pos: { ...t.pos } });
    }
    if (weapon) this.enemies.get(t.id)?.credit(weapon, dealt);
  }

  private ignite(t: Actor, total: number, ms: number, weapon: WeaponId | null): void {
    const ticks = Math.max(1, Math.round(ms / BURN_TICK_MS)), perTick = total / ticks;
    // Reacender renova o tempo, sem somar: fica a queimadura mais forte.
    t.burn = { perTick: Math.max(perTick, t.burn?.perTick ?? 0), ticksLeft: ticks, nextMs: BURN_TICK_MS, weapon };
  }

  /** Mais uma dose; com cinco no corpo, a nova toma o lugar da mais antiga. */
  private dose(t: Actor, total: number, ms: number, weapon: WeaponId | null): void {
    const ticks = Math.max(1, Math.round(ms / POISON_TICK_MS));
    t.poison ??= { doses: [], nextMs: POISON_TICK_MS, weapon };
    t.poison.weapon = weapon;
    t.poison.doses.push({ perTick: total / ticks, ticksLeft: ticks });
    if (t.poison.doses.length > MAX_WOUNDS) t.poison.doses.shift();
  }

  private tickPoison(a: Actor): void {
    const b = a.poison;
    if (!b) return;
    if (a.state === 'dead') { a.poison = null; return; }
    if ((b.nextMs -= STEP_MS) > 0) return;
    b.nextMs += POISON_TICK_MS;
    const sum = b.doses.reduce((s, d) => s + d.perTick, 0);
    b.doses = b.doses.filter((d) => --d.ticksLeft > 0);
    if (!b.doses.length) a.poison = null;
    this.sting(a, 'poison', sum, b.weapon);
  }

  /** Dano que corre por dentro: fogo e veneno. */
  private sting(a: Actor, type: 'burn' | 'poison', perTick: number, weapon: WeaponId | null): void {
    const k = 50 + 10 * this.player.level, amount = Math.max(1, Math.round(perTick * (k / (k + a.defense))));
    this.hurt(a, amount, weapon);
    if (a.kind === 'player') this.sinceHurtMs = 0;
    this.enemies.get(a.id)?.onHurt();
    this.emit({ type, targetId: a.id, amount, pos: { ...a.pos } });
    if (a.hp === 0) this.kill(a, a.facing + Math.PI, 0);
  }

  private tickStatus(a: Actor): void {
    if (a.slow && (a.slow.leftMs -= STEP_MS) <= 0) a.slow = null;
    if (a.weak && (a.weak.leftMs -= STEP_MS) <= 0) a.weak = null;
    if (a.exposed && (a.exposed.leftMs -= STEP_MS) <= 0) a.exposed = null;
    this.tickBleed(a);
    this.tickPoison(a);
    const b = a.burn;
    if (!b) return;
    if (a.state === 'dead') { a.burn = null; return; }
    if ((b.nextMs -= STEP_MS) > 0) return;
    b.nextMs += BURN_TICK_MS;
    if (--b.ticksLeft <= 0) a.burn = null;
    this.sting(a, 'burn', b.perTick, b.weapon);
  }

  private tickBleed(a: Actor): void {
    const b = a.bleed;
    if (!b) return;
    if (a.state === 'dead') { a.bleed = null; return; }
    if ((b.nextMs -= STEP_MS) > 0) return;
    b.nextMs += BLEED_TICK_MS;
    const sum = b.wounds.reduce((s, w) => s + w.perTick, 0);
    b.wounds = b.wounds.filter((w) => --w.ticksLeft > 0);
    if (!b.wounds.length) a.bleed = null;
    this.bite(a, 'bleed', sum, b.weapon);
  }

  private push(a: Actor, angle: number, speed: number): void {
    a.knock = { x: Math.cos(angle) * speed, y: Math.sin(angle) * speed };
  }

  private stagger(a: Actor, ms: number, angle: number, speed: number, stunned: boolean): void {
    // Um golpe leve não encurta um atordoamento em curso.
    if (a.state === 'hit' && a.stunned) { this.push(a, angle, speed); return; }
    if (!setState(a, 'hit', ms)) return;
    a.stunned = stunned;
    this.push(a, angle, speed);
  }

  /** O abate pesa mais que um acerto: um instante parado, maior no último do grupo e no fim de um chefe. Não soma com outras mortes. */
  private killPause(a: Actor, foe: EnemyBrain, melee: Actor | null): void {
    const { each, last, boss } = this.data.player.killPause, more = this.hunted;
    const ms = foe.def.phases ? boss : !more && this.felled > 0 ? last : each;
    this.felled = more ? this.felled + 1 : 0;
    a.hitstopMs += ms;
    if (melee) melee.hitstopMs = Math.max(melee.hitstopMs, a.hitstopMs);
    if (ms !== each) this.emit({ type: 'finish', boss: ms === boss });
  }

  private kill(a: Actor, angle: number, knockback: number): void {
    setState(a, 'dead');
    this.push(a, angle, knockback * 1.2);
    this.emit({ type: 'death', actorId: a.id, pos: { ...a.pos }, angle });
    if (a.kind === 'player') return;
    const brain = this.enemies.get(a.id);
    if (!brain) return;
    this.dismiss(a.id);
    if (brain.summoner !== null) return;
    this.kills++;
    this.quests.onKill(brain.def);
    if (brain.area.respawnMs >= REMEMBER_MS) this.hero.returns[`${this.map.id}/${brain.area.id}`] = Math.round(this.hero.clock + brain.area.respawnMs);
    // A contagem do grupo recomeça a cada morte: ele volta junto, um tempo depois da última, e nunca no meio da luta.
    const timers = this.spawnTimers.get(brain.area.id);
    if (timers) { timers.push(0); timers.fill(brain.area.respawnMs); this.thinned.add(brain.area.id); }
    // Cada arma aprende na medida do dano que causou.
    for (const [id, share] of brain.shares()) this.arsenal.gainXp(id, brain.def.xp * share);
    this.gainXp(brain.def.xp);
    if (this.has('killMana')) this.mana = Math.min(this.maxMana, this.mana + this.maxMana * UNIQUE.killMana.mana);
    if (this.has('secondWind') && this.player.state !== 'dead') this.heal(this.player.maxHp * UNIQUE.secondWind.hp);
    for (const c of rollLoot(this.rng, brain.def, this.stats.find, this.inventory, this.clothShare, this.arsenal.quick)) this.dropAt(a.pos, c);
  }

  private gainXp(base: number): void {
    if (this.player.level >= MAX_LEVEL) return;
    const amount = base * (1 + ASCENSION.xp * this.hero.ascension);
    this.xp += amount;
    this.emit({ type: 'xp', amount });
    while (this.xp >= this.xpToNext) {
      this.xp -= this.xpToNext;
      const p = this.player;
      p.level++;
      this.refreshStats();
      if (p.state !== 'dead') p.hp = p.maxHp;
      this.mana = this.maxMana;
      this.emit({ type: 'levelUp', level: p.level });
    }
  }

  /* ---------- No chão ---------- */

  dropAt(pos: Vec2, content: DropContent): void {
    const a = this.rng.range(0, Math.PI * 2), r = this.rng.range(14, 44);
    const at = this.collision.move(pos, Math.cos(a) * r, Math.sin(a) * r, 10), id = this.nextId++;
    this.drops.set(id, { id, from: { ...pos }, pos: { ...at }, prev: { ...at }, ageMs: 0, content, refused: false });
    this.emit({ type: 'drop', id });
  }

  private updateDrops(): void {
    const p = this.player;
    for (const d of [...this.drops.values()]) {
      d.prev = { ...d.pos };
      if ((d.ageMs += STEP_MS) > DROP_LIFE_MS) { this.drops.delete(d.id); this.emit({ type: 'dropEnd', id: d.id, taken: false }); continue; }
      if (d.ageMs < DROP_REST_MS || p.state === 'dead') continue;
      const gap = dist(d.pos, p.pos);
      if (gap > DROP_PULL_RANGE) { d.refused = false; continue; }
      if (d.content.kind === 'item' && this.inventory.full) { if (!d.refused) { d.refused = true; this.emit({ type: 'bagFull' }); } continue; }
      const go = (DROP_PULL_SPEED * STEP_MS) / 1000;
      if (gap > DROP_TAKE_RANGE + go) { d.pos = along(d.pos, p.pos, go / gap); continue; }
      this.take(d);
    }
  }

  private take(d: Drop): void {
    const c = d.content;
    if (c.kind === 'coins') this.inventory.coins += c.amount;
    else if (c.kind === 'stack') this.inventory.addStack(c.id, c.amount);
    else if (!this.inventory.add(c.item)) return;
    this.drops.delete(d.id);
    this.emit({ type: 'dropEnd', id: d.id, taken: true });
    this.emit({ type: 'pickup', content: c, pos: { ...d.pos } });
  }

  /* ---------- Movimento ---------- */

  /** Relógios do ator. Retorna false enquanto ele está congelado pelo impacto. */
  private tickActor(a: Actor): boolean {
    a.prev = { ...a.pos };
    if (a.hitstopMs > 0) { a.hitstopMs = Math.max(0, a.hitstopMs - STEP_MS); return false; }
    a.stateMs += STEP_MS;
    a.invulnerableMs = Math.max(0, a.invulnerableMs - STEP_MS);
    return true;
  }

  private moveActor(a: Actor): void {
    if (a.hitstopMs > 0) return;
    const dt = STEP_MS / 1000;
    const k0 = a.slow?.scale ?? 1, vx = a.vel.x * k0 + a.knock.x, vy = a.vel.y * k0 + a.knock.y;
    if (vx || vy) a.pos = this.collision.move(a.pos, vx * dt, vy * dt, a.radius);
    const k = Math.exp(-KNOCK_DECAY * dt);
    a.knock = Math.hypot(a.knock.x, a.knock.y) < 4 ? { x: 0, y: 0 } : { x: a.knock.x * k, y: a.knock.y * k };
  }

  private separateEnemies(): void {
    const list = this.awake.map((e) => e.actor).filter((a) => a.state !== 'dead');
    const p = this.player;
    const apart = (a: Actor, b: Actor, spacing: number, share: number) => {
      const d = dist(a.pos, b.pos), min = (a.radius + b.radius) * spacing;
      if (d >= min) return;
      const ang = d > 0.01 ? angleTo(b.pos, a.pos) : 0, push = Math.min(3, (min - d) * share);
      a.pos = this.collision.move(a.pos, Math.cos(ang) * push, Math.sin(ang) * push, a.radius);
    };
    for (let i = 0; i < list.length; i++) {
      const a = list[i] as Actor;
      for (let j = i + 1; j < list.length; j++) { const b = list[j] as Actor; apart(a, b, ENEMY_SPACING, 0.25); apart(b, a, ENEMY_SPACING, 0.25); }
      // A esquiva atravessa inimigos; fora dela, eles cedem o espaço ao jogador.
      if (p.state !== 'dead' && p.state !== 'dodging') apart(a, p, PLAYER_SPACING, 0.6);
    }
  }

  private updateProjectiles(): void {
    const dt = STEP_MS / 1000;
    for (const p of [...this.projectiles.values()]) {
      const e = p.def.effect;
      if (e.kind !== 'projectile') continue;
      p.prev = { ...p.pos };
      if (e.rehitMs && (p.rehitMs -= STEP_MS) <= 0) { p.rehitMs = e.rehitMs; p.hitIds.clear(); }
      if (p.back) {
        // Volta direto para a mão, por cima de tudo.
        const home = this.ownerOf(p.ownerId), d = home ? dist(p.pos, home.pos) : 0;
        if (!home || home.state === 'dead' || d <= home.radius + e.speed * dt) { this.endProjectile(p, 'cleared'); continue; }
        const ang = angleTo(p.pos, home.pos);
        p.vel = { x: Math.cos(ang) * e.speed, y: Math.sin(ang) * e.speed };
      }
      if (e.homing) this.steer(p, (e.homing * Math.PI * dt) / 180);
      const next = { x: p.pos.x + p.vel.x * dt, y: p.pos.y + p.vel.y * dt };
      const wall = p.back ? null : this.collision.sweep(p.pos, next, p.radius * 0.5);
      const owner = this.ownerOf(p.ownerId);
      const hits: { t: number; target: Actor }[] = [];
      if (owner) for (const t of this.targetsOf(owner)) {
        if (p.hitIds.has(t.id)) continue;
        const at = this.bodyHit(p, next, t);
        if (at !== null && (wall === null || at <= wall)) hits.push({ t: at, target: t });
      }
      hits.sort((a, b) => a.t - b.t);
      let ended = false;
      for (const h of hits) {
        p.hitIds.add(h.target.id);
        const angle = Math.atan2(p.vel.y, p.vel.x);
        if (owner && !e.blast) this.applyHit(owner, h.target, p.def, angle, null);
        if (p.bouncesLeft > 0 && this.bounce(p, h.target)) { ended = true; break; }
        if (p.hitIds.size > e.pierce) {
          p.pos = along(p.pos, next, h.t);
          this.endProjectile(p, 'hit');
          ended = true;
          break;
        }
      }
      if (ended) continue;
      if (wall !== null && p.ricochetsLeft > 0 && this.ricochet(p, along(p.pos, next, Math.max(0, wall - 0.05)))) continue;
      if (wall !== null && e.returns) { this.turnBack(p); continue; }
      if (wall !== null) { p.pos = along(p.pos, next, wall); this.endProjectile(p, 'wall'); continue; }
      p.pos = next;
      p.travelled += e.speed * dt;
      if (e.returns && !p.back && p.travelled >= e.range) { this.turnBack(p); continue; }
      if (p.back) continue;
      if (p.travelled >= e.range || next.x < 0 || next.y < 0 || next.x > this.map.width || next.y > this.map.height) this.endProjectile(p, 'range');
    }
  }

  private steer(p: Projectile, max: number): void {
    const t = p.targetId === null ? null : p.targetId === this.player.id ? this.player : this.enemies.get(p.targetId)?.actor;
    if (!t || t.state === 'dead' || p.hitIds.has(t.id)) return;
    const now = Math.atan2(p.vel.y, p.vel.x), d = angleDiff(now, angleTo(p.pos, t.pos)), to = now + Math.max(-max, Math.min(max, d)), s = Math.hypot(p.vel.x, p.vel.y);
    p.vel = { x: Math.cos(to) * s, y: Math.sin(to) * s };
  }

  private turnBack(p: Projectile): void { p.back = true; p.hitIds.clear(); }

  /** Rebate na parede: inverte o eixo que deixa o caminho livre. Quem já foi atingido pode ser de novo. */
  private ricochet(p: Projectile, at: Vec2): boolean {
    const { x, y } = p.vel, step = 24 / Math.hypot(x, y);
    for (const v of [{ x: -x, y }, { x, y: -y }, { x: -x, y: -y }]) {
      if (this.collision.sweep(at, { x: at.x + v.x * step, y: at.y + v.y * step }, p.radius * 0.5) !== null) continue;
      p.pos = { ...at }; p.vel = v; p.ricochetsLeft--; p.hitIds.clear();
      this.emit({ type: 'propHit', pos: { ...at }, angle: Math.atan2(y, x) });
      return true;
    }
    return false;
  }

  /** Salta do alvo atingido para o mais próximo ainda não atingido. */
  private bounce(p: Projectile, hit: Actor): boolean {
    let next: Actor | null = null, best = BOUNCE_RANGE;
    for (const t of this.targetsOf(this.player)) {
      const d = dist(hit.pos, t.pos);
      if (!p.hitIds.has(t.id) && d < best && this.collision.lineOfSight(hit.pos, t.pos)) { best = d; next = t; }
    }
    if (!next) return false;
    const ang = angleTo(hit.pos, next.pos), s = Math.hypot(p.vel.x, p.vel.y);
    p.bouncesLeft--; p.travelled = 0; p.targetId = next.id;
    p.pos = { ...hit.pos }; p.vel = { x: Math.cos(ang) * s, y: Math.sin(ang) * s };
    this.emit({ type: 'bounce', id: p.id, from: { ...hit.pos }, to: { ...next.pos } });
    return true;
  }

  private bodyHit(p: Projectile, next: Vec2, t: Actor): number | null {
    let first: number | null = null;
    for (const off of BODY_OFFSETS) {
      const at = segmentCircle(p.pos, next, { x: t.pos.x, y: t.pos.y + off }, t.radius + p.radius);
      if (at !== null && (first === null || at < first)) first = at;
    }
    return first;
  }

  private endProjectile(p: Projectile, reason: 'hit' | 'wall' | 'range' | 'cleared'): void {
    this.projectiles.delete(p.id);
    const e = p.def.effect;
    if (reason === 'wall' && p.ownerId === this.player.id) this.smash((b) => dist(p.pos, b) <= BARREL_RADIUS + p.radius + 8);
    if (e.kind === 'projectile' && e.blast && reason !== 'cleared') {
      this.emit({ type: 'blast', visual: p.visual, pos: { ...p.pos }, radius: e.blast });
      const owner = this.ownerOf(p.ownerId);
      if (owner) this.strikeCircle(owner, p.pos, e.blast, p.def, p.hitIds);
    }
    this.emit({ type: 'projectileEnd', id: p.id, visual: p.visual, pos: { ...p.pos }, angle: Math.atan2(p.vel.y, p.vel.x), reason });
  }

  /* ---------- Áreas no chão ---------- */

  /** Atinge todos no círculo. `sure`: quem já foi tocado em cheio não depende de linha de visão. */
  private strikeCircle(owner: Actor, at: Vec2, radius: number, def: ActionDef, sure?: Set<number>, once?: Set<number>): void {
    const far = def.effect.kind === 'area' ? groundDist : dist;
    if (owner === this.player) this.smash((b) => far(at, b) <= radius + BARREL_RADIUS);
    for (const t of this.targetsOf(owner)) {
      if (once?.has(t.id)) continue;
      if (far(at, t.pos) > radius + t.radius && !sure?.has(t.id)) continue;
      if (!sure?.has(t.id) && !this.collision.lineOfSight(at, t.pos)) continue;
      once?.add(t.id);
      this.applyHit(owner, t, def, dist(at, t.pos) > 1 ? angleTo(at, t.pos) : 0, null, at);
    }
  }

  private ownerOf(id: number): Actor | undefined { return id === this.player.id ? this.player : this.enemies.get(id)?.actor; }

  /** Fulmina só o inimigo mais próximo. */
  private strikeNearest(owner: Actor, at: Vec2, radius: number, def: ActionDef, visual: string): void {
    let best: Actor | null = null, low = radius;
    for (const t of this.targetsOf(owner)) { const d = dist(at, t.pos) - t.radius; if (d <= low && this.collision.lineOfSight(at, t.pos)) { low = d; best = t; } }
    if (!best) return;
    this.emit({ type: 'beam', visual, from: { ...at }, to: { ...best.pos } });
    this.applyHit(owner, best, def, angleTo(at, best.pos), null, at);
  }

  private openArea(a: Actor, def: ActionDef, angle: number): void {
    const e = def.effect, mine = a.kind === 'player';
    if (e.kind !== 'area') return;
    const center = e.at === 'self' ? { x: a.pos.x + Math.cos(a.facing) * e.reach, y: a.pos.y + Math.sin(a.facing) * e.reach } : mine ? this.controller.castPoint(e.reach) : { ...this.player.pos };
    const once = e.row ? new Set<number>() : undefined;
    for (let i = 0; i < (e.count ?? 1); i++) {
      const inRow = e.row && { x: center.x + Math.cos(angle) * e.row.gap * (i + 1), y: center.y + Math.sin(angle) * e.row.gap * (i + 1) };
      if (inRow && !this.collision.lineOfSight(center, inRow)) break;
      // As demais caem espalhadas, em volta da primeira.
      const ang = this.rng.range(0, Math.PI * 2), r = i ? this.rng.range(e.radius, e.scatter ?? 0) : 0;
      const area: Area = {
        id: this.nextId++, ownerId: a.id, def, visual: e.visual, pos: inRow ? inRow : i ? { x: center.x + Math.cos(ang) * r, y: center.y + Math.sin(ang) * r } : center, radius: e.radius,
        ageMs: 0, ticksDone: 0, nextMs: e.delayMs + i * (e.row?.everyMs ?? 0), waiting: e.trapMs !== undefined, targetId: mine ? (this.controller.targeting.current?.id ?? null) : null,
        ...(once ? { hit: once } : {}),
      };
      this.areas.set(area.id, area);
      this.emit({ type: 'areaStart', area });
      if (e.delayMs === 0) this.tickArea(area);
    }
  }

  private updateAreas(): void {
    for (const a of [...this.areas.values()]) {
      const e = a.def.effect;
      if (e.kind !== 'area') continue;
      a.ageMs += STEP_MS;
      const t = e.follows && a.targetId !== null ? this.enemies.get(a.targetId)?.actor : null;
      const host = e.attached ? this.ownerOf(a.ownerId) : undefined;
      if (host) a.pos = { ...host.pos };
      // O que só explode uma vez está grudado no alvo; o que dura o persegue.
      if (t && t.state !== 'dead' && e.ticks === 1) a.pos = { ...t.pos };
      else if (t && t.state !== 'dead') {
        const d = dist(a.pos, t.pos), k = d > 1 ? Math.min(1, (FOLLOW_SPEED * STEP_MS) / 1000 / d) : 0;
        a.pos = { x: a.pos.x + (t.pos.x - a.pos.x) * k, y: a.pos.y + (t.pos.y - a.pos.y) * k };
      }
      if (a.waiting) {
        if (a.ageMs >= (e.trapMs ?? 0)) { this.endArea(a.id); continue; }
        if (a.ageMs < e.delayMs || !this.targetsOf(this.player).some((q) => groundDist(a.pos, q.pos) <= a.radius * TRAP_TRIGGER + q.radius)) continue;
        a.waiting = false; a.nextMs = 0;
      }
      if ((a.nextMs -= STEP_MS) <= 0) this.tickArea(a);
    }
  }

  private tickArea(a: Area): void {
    const e = a.def.effect;
    if (e.kind !== 'area') return;
    a.nextMs += e.everyMs;
    this.emit({ type: 'areaTick', id: a.id, visual: a.visual, pos: { ...a.pos }, first: a.ticksDone === 0 });
    const owner = this.ownerOf(a.ownerId);
    if (owner && e.single) this.strikeNearest(owner, a.pos, a.radius, a.def, a.visual);
    else if (owner) this.strikeCircle(owner, a.pos, a.radius, a.def, undefined, a.hit);
    if (++a.ticksDone >= e.ticks) this.endArea(a.id);
  }

  private endArea(id: number): void { if (this.areas.delete(id)) this.emit({ type: 'areaEnd', id }); }

  /* ---------- Criação ---------- */

  private createPlayer(level: number): Actor {
    const d = this.data.player;
    return {
      ...blankActor(this.map.playerSpawn), id: 0, kind: 'player', sprite: 'hero', name: 'Jogador', level, radius: d.radius,
      // Vida, poder e defesa vêm de refreshStats.
      hp: 1, maxHp: 1, power: 0, defense: 0,
    };
  }

  spawnEnemy(def: EnemyDef, pos: Vec2, area = this.map.spawnAreas[0], summoner: number | null = null): EnemyBrain {
    const actor: Actor = {
      ...blankActor(pos), id: this.nextId++, kind: 'enemy', sprite: def.sprite, name: def.name, level: def.level, radius: def.radius,
      hp: def.hp, maxHp: def.hp, power: def.power, defense: def.defense, facing: this.rng.range(-Math.PI, Math.PI),
    };
    const home = area ?? { id: '', enemyId: def.id, x: pos.x, y: pos.y, radius: 100, maxAlive: 0, respawnMs: 0 };
    const brain = new EnemyBrain(this, actor, def, home, summoner);
    this.enemies.set(actor.id, brain);
    this.awake.push(brain);
    this.emit({ type: 'spawn', actorId: actor.id });
    return brain;
  }

  private updateSpawns(): void {
    for (const area of this.map.spawnAreas) {
      const timers = this.spawnTimers.get(area.id);
      if (!timers) continue;
      const inSight = this.thinned.has(area.id) && dist(area, this.player.pos) < area.radius + RETURN_CLEARANCE;
      for (let i = timers.length - 1; i >= 0; i--) {
        timers[i] = (timers[i] ?? 0) - STEP_MS;
        if ((timers[i] ?? 0) > 0) continue;
        const pos = inSight ? null : this.findSpawnPoint(area.x, area.y, area.radius, area.enemyId);
        if (pos) { timers.splice(i, 1); this.spawnEnemy(this.born(area), pos, area); }
        else timers[i] = 500; // Jogador perto demais ou sem espaço: tenta de novo em meio segundo.
      }
    }
  }

  private born(area: SpawnArea): EnemyDef {
    const base = this.enemyDef(area.enemyId);
    for (const id of this.quests.active.keys()) {
      const q = QUESTS[id], d = q?.duel;
      if (d?.area === area.id && q?.where.map === this.map.id) { const e = scaleEnemy(base, d.level, this.data.player); return { ...e, hp: Math.round(e.hp * d.hp) }; }
    }
    return this.maybeEcho(scaleEnemy(base, this.levelIn(area), this.data.player));
  }

  /** Acompanha o jogador, mas só dentro da faixa da área: lugar perigoso continua perigoso, lugar fácil fica para trás. */
  private levelIn(area: SpawnArea): number {
    const own = this.enemyDef(area.enemyId).level, r = area.levels;
    return r ? Math.max(r.min, Math.min(r.max, this.player.level)) : own;
  }

  /** Depois de ascender, alguns inimigos voltam mais fortes e deixam mais. */
  private maybeEcho(d: EnemyDef): EnemyDef {
    const elite = d.rank === 'elite';
    if (d.rank === 'boss' || !this.perk(elite ? 'greatEchoes' : 'echoes') || this.rng.next() >= (elite ? ECHO.eliteChance : ECHO.chance)) return d;
    return {
      ...d, name: `Eco de ${d.name}`, hp: Math.round(d.hp * (elite ? 1 + (ECHO.hp - 1) / 2 : ECHO.hp)), power: d.power * ECHO.power, xp: d.xp * ECHO.xp,
      look: { scale: (d.look?.scale ?? 1) * ECHO.scale, tint: ECHO.tint },
      loot: [...d.loot, { id: `${d.id}.eco`, chance: 1, min: 1, max: 1, drop: { kind: 'gear', pool: ECHO_POOL, rarity: elite ? 'rare' : 'uncommon' } }],
    };
  }

  private enemyDef(id: string): EnemyDef {
    const d = this.data.enemies[id];
    if (!d) throw new Error(`O mapa "${this.map.id}" usa o inimigo desconhecido "${id}".`);
    return d;
  }

  private findSpawnPoint(x: number, y: number, radius: number, enemyId: string): Vec2 | null {
    const r = this.enemyDef(enemyId).radius;
    for (let i = 0; i < 12; i++) {
      const a = this.rng.range(0, Math.PI * 2), d = Math.sqrt(this.rng.next()) * radius;
      const p = { x: x + Math.cos(a) * d, y: y + Math.sin(a) * d };
      if (dist(p, this.player.pos) < SPAWN_CLEARANCE || this.collision.overlaps(p, r)) continue;
      if ([...this.enemies.values()].some((e) => dist(e.actor.pos, p) < 60)) continue;
      return p;
    }
    return null;
  }
}

/** Golpe sem custo nem recarga: a sequência básica da arma. */
function isBasic(d: ActionDef): boolean { return d.manaCost === 0 && d.cooldownMs === 0; }

/** O efeito sai no fim do golpe, onde o corpo cair. */
function landing(d: ActionDef): boolean { return d.effect.kind === 'area' && !!d.effect.lands; }

function isMelee(e: EffectDef): e is Extract<EffectDef, { kind: 'arc' | 'line' }> { return e.kind === 'arc' || e.kind === 'line'; }

function along(a: Vec2, b: Vec2, t: number): Vec2 { return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t }; }

function blankActor(pos: Vec2) {
  return {
    pos: { ...pos }, prev: { ...pos }, vel: { x: 0, y: 0 }, knock: { x: 0, y: 0 }, facing: Math.PI / 2,
    state: 'idle' as const, stateMs: 0, stateDurationMs: 0, action: null, invulnerableMs: 0, hitstopMs: 0, stunned: false, running: false,
    slow: null, burn: null, poison: null, bleed: null, weak: null, exposed: null,
  };
}
