import { useEffect, useLayoutEffect, useRef, useState, type RefObject } from 'react';
import type { CharacterManifest, ClassId, ClipId, ClipMeta, Dir8, Gender, WeaponId } from '../shared/types';
import { DIRS } from '../shared/types';
import { CLASS_GEAR } from '../data/items/bases';
import { heroOf, lookKey, lookOf, type Look } from '../shared/wardrobe/names';
import { wear, type Outfit } from '../services/wardrobe';
import { Icon } from './pecas';
import { useReducedMotion } from './useReducedMotion';

/** O que se vê agora: fica o anterior até o novo estar pronto com a arma pedida. */
interface Shown { manifest: CharacterManifest; idle: ClipMeta; parts: Outfit['parts']; weapon: WeaponId }

const MANIFESTS: Partial<Record<Gender, Promise<CharacterManifest>>> = {};
const loadManifest = (gender: Gender): Promise<CharacterManifest> => (MANIFESTS[gender] ??= fetch(`assets/characters/${heroOf(gender)}.json`).then((r) => {
  if (!r.ok) throw new Error(`${r.url}: ${r.status}`);
  return r.json() as Promise<CharacterManifest>;
}).then((m) => (READ[gender] = m), (e: unknown) => { delete MANIFESTS[gender]; throw e; }));
/** Manifestos já lidos: reabrir a mochila mostra o personagem na hora. */
const READ: Partial<Record<Gender, CharacterManifest>> = {};

const mirrored: Partial<Record<Dir8, Dir8>> = { SW: 'SE', W: 'E', NW: 'NE' };
const facing: Record<Dir8, string> = {
  S: 'de frente', SW: 'de frente, virado para a esquerda', W: 'de lado, para a esquerda', NW: 'de costas, virado para a esquerda',
  N: 'de costas', NE: 'de costas, virado para a direita', E: 'de lado, para a direita', SE: 'de frente, virado para a direita',
};

const WEAPON_NAME: Record<WeaponId, string> = { sword: 'espada', dagger: 'par de adagas', hammer: 'martelo', spear: 'lança', bow: 'arco', crossbow: 'besta', staff: 'cajado', book: 'livro mágico' };

function drawHero(ctx: CanvasRenderingContext2D, { manifest, parts, weapon }: Shown, clip: ClipId, dir: Dir8, index: number): void {
  const size = manifest.frameSize, source = mirrored[dir] ?? dir, name = `${clip}/${source}/${String(index).padStart(2, '0')}`;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, size, size);
  if (source !== dir) ctx.setTransform(-1, 0, 0, 1, size, 0);
  for (const layer of [parts.legs, parts.body, parts[weapon]]) {
    const f = layer?.frames[name];
    if (layer && f) ctx.drawImage(layer.image, f.x, f.y, f.w, f.h, f.dx, f.dy, f.w, f.h);
  }
}

/** Arma, golpe de demonstração e lado em que ela melhor se vê. O arco, parado na mão, some de perfil: o arqueiro espera mirando. */
interface Show { look: WeaponId; clip: ClipId; from: Dir8; aimFrame?: number }
const SHOW: Record<ClassId, Show> = {
  warrior: { look: 'sword', clip: 'attack1', from: 'SE' },
  rogue: { look: 'dagger', clip: 'dagger2', from: 'SE' },
  archer: { look: 'bow', clip: 'shoot', from: 'E', aimFrame: 3 },
  mage: { look: 'staff', clip: 'staff2', from: 'SE' },
};
/** A roupa com que a classe começa: o mago já tem chapéu e túnica. */
const firstLook = (classId: ClassId): Look => lookOf(Object.fromEntries((CLASS_GEAR[classId] ?? []).map(([slot, base]) => [slot, { base, rarity: 'common' as const }])));
const STRIKE_FRAME_MS = 48, AIM_MS = 2600;

/** O personagem vestido. 'missing' se nem a primeira aparência abrir; numa troca, continua a anterior. */
function useOutfit(gender: Gender, look: Look, weapon: WeaponId): Shown | 'missing' | undefined {
  const [shown, setShown] = useState<Shown | 'missing'>();
  const key = lookKey(heroOf(gender), look), asked = useRef(look);
  useLayoutEffect(() => { asked.current = look; });
  useLayoutEffect(() => {
    let alive = true, outfit: Outfit | null = null, manifest = READ[gender];
    const lost = () => { if (alive) setShown((s) => s ?? 'missing'); };
    const show = () => {
      if (!alive || !outfit || !manifest?.clips.idle) return;
      const { parts, done } = outfit;
      if (!done && !(parts.body && parts.legs && parts[weapon])) return;
      const next: Shown = { manifest, idle: manifest.clips.idle, parts, weapon };
      setShown((s) => (typeof s === 'object' && s.parts === parts && s.weapon === weapon ? s : next));
    };
    if (!manifest) loadManifest(gender).then((m) => { manifest = m; show(); }, lost);
    const stop = wear(heroOf(gender), asked.current, [weapon], (o) => { if (o === 'missing') lost(); else { outfit = o; show(); } });
    return () => { alive = false; stop(); };
  }, [gender, key, weapon]);
  return shown;
}

function HeroCanvas({ hero, gender, weapon, dir, at }: { hero: Shown; gender: Gender; weapon: WeaponId; dir: Dir8; at: RefObject<HTMLCanvasElement | null> }) {
  const { frameSize, anchor } = hero.manifest;
  return <canvas ref={at} width={frameSize} height={frameSize} style={{ translate: `${-anchor.x * 100}% ${-anchor.y * 100}%` }} role="img" aria-label={`Personagem ${gender === 'male' ? 'masculino' : 'feminino'} com ${WEAPON_NAME[weapon]}, ${facing[dir]}`} />;
}

/** Personagem parado, respirando, com a roupa e a arma que usa. `turn` conta oitavos de volta a partir da frente; o ponto do chão fica no canto de cima à esquerda do lugar dado pelo CSS. */
export function HeroFigure({ gender, look, weapon, turn }: { gender: Gender; look: Look; weapon: WeaponId; turn: number }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  /** A respiração não recomeça ao trocar de peça. */
  const breath = useRef(0);
  const still = useReducedMotion();
  const loaded = useOutfit(gender, look, weapon);
  const hero = typeof loaded === 'object' ? loaded : null;
  const dir = DIRS[((turn % DIRS.length) + DIRS.length) % DIRS.length] ?? 'S';
  useEffect(() => {
    const ctx = canvas.current?.getContext('2d');
    if (!ctx || !hero) return;
    let i = breath.current % hero.idle.frames;
    drawHero(ctx, hero, 'idle', dir, still ? 0 : i);
    if (still || hero.idle.frames < 2) return;
    const timer = window.setInterval(() => drawHero(ctx, hero, 'idle', dir, (breath.current = i = (i + 1) % hero.idle.frames)), 1000 / hero.idle.fps);
    return () => clearInterval(timer);
  }, [hero, dir, still]);
  return hero ? <HeroCanvas hero={hero} gender={gender} weapon={weapon} dir={dir} at={canvas} /> : loaded === 'missing' ? <Silhouette female={gender === 'female'} /> : null;
}

export function HeroPreview({ gender, classId }: { gender: Gender; classId: ClassId }) {
  const [turn, setTurn] = useState(0);
  const canvas = useRef<HTMLCanvasElement>(null);
  const still = useReducedMotion();
  const loaded = useOutfit(gender, firstLook(classId), SHOW[classId].look);
  const hero = typeof loaded === 'object' ? loaded : null;
  const dir = DIRS[(DIRS.indexOf(SHOW[classId].from) + turn) % DIRS.length] ?? 'S';

  // A classe muda no desenho quando a arma dela está pronta.
  const ready = hero && hero.weapon === SHOW[classId].look ? classId : null;
  const shownClass = useRef(classId);
  useEffect(() => {
    const ctx = canvas.current?.getContext('2d');
    if (!ctx || !hero || !ready) return;
    const { clip, aimFrame } = SHOW[ready], attack = hero.manifest.clips[clip];
    // Escolher outra classe saca a arma e dá um golpe; girar ou trocar o gênero, não.
    let strike = !still && attack && shownClass.current !== ready ? attack.frames : 0;
    shownClass.current = ready;
    let i = 0, timer = 0;
    if (attack && aimFrame !== undefined) {
      const aim = () => {
        drawHero(ctx, hero, clip, dir, (aimFrame + i) % attack.frames);
        if (still) return;
        timer = window.setTimeout(aim, i === 0 ? AIM_MS : STRIKE_FRAME_MS);
        i = (i + 1) % attack.frames;
      };
      aim();
      return () => clearTimeout(timer);
    }
    drawHero(ctx, hero, 'idle', dir, 0);
    if (still || hero.idle.frames < 2) return;
    const next = () => {
      if (strike > 0 && attack) { drawHero(ctx, hero, clip, dir, attack.frames - strike--); timer = window.setTimeout(next, STRIKE_FRAME_MS); return; }
      drawHero(ctx, hero, 'idle', dir, (i = (i + 1) % hero.idle.frames));
      timer = window.setTimeout(next, 1000 / hero.idle.fps);
    };
    timer = window.setTimeout(next, strike ? 180 : 1000 / hero.idle.fps);
    return () => clearTimeout(timer);
  }, [hero, ready, dir, still]);

  const rotate = (step: number) => setTurn((t) => (t + step + DIRS.length) % DIRS.length);

  return (
    <section
      className="hero"
      aria-label="Prévia do personagem"
      onKeyDown={(e) => {
        if (e.key === 'ArrowLeft') rotate(1);
        else if (e.key === 'ArrowRight') rotate(-1);
      }}
    >
      <div className="hero-stage">
        {hero && <HeroCanvas hero={hero} gender={gender} weapon={SHOW[classId].look} dir={dir} at={canvas} />}
        {loaded === 'missing' && <Silhouette female={gender === 'female'} />}
        <svg className="hero-plinth" viewBox="0 0 320 70" aria-hidden="true">
          <path d="M22 22 60 8 262 6 300 20 296 52 250 66 66 66 24 54Z" fill="#3d4d45" />
          <path d="M22 22 60 8 262 6 300 20 258 34 66 35Z" fill="#7d8d82" />
          <path d="m172 35 6 11-7 8 5 12" stroke="#24322c" strokeWidth="2" fill="none" />
          <ellipse cx="160" cy="20" rx="46" ry="8" fill="#24322c" opacity=".45" />
        </svg>
      </div>
      <div className="hero-turn">
        <button type="button" className="botao quadrado" aria-label="Girar para a esquerda" onClick={() => rotate(1)}><Icon id="turnLeft" /></button>
        <span>{loaded === 'missing' ? 'A prévia não pôde ser carregada' : 'Girar'}</span>
        <button type="button" className="botao quadrado" aria-label="Girar para a direita" onClick={() => rotate(-1)}><Icon id="turnRight" /></button>
      </div>
    </section>
  );
}

function Silhouette({ female }: { female: boolean }) {
  return (
    <svg className="hero-silhouette" viewBox="0 0 100 200" aria-hidden="true">
      <path
        d={female
          ? 'M50 14c10 0 15 7 15 16 0 7 3 14 5 22l-9-3 14 12 5 40-7 2-7-28-2 24 14 52-16 4 2 37H52l-2-34-2 34H36l2-37-16-4 14-52-2-24-7 28-7-2 5-40 14-12-9 3c2-8 5-15 5-22 0-9 5-16 15-16z'
          : 'M50 12c9 0 14 7 14 16 0 8-3 13-7 16l22 10 7 46-8 2-9-32 2 34-4 88H54l-4-60-4 60H33l-4-88 2-34-9 32-8-2 7-46 22-10c-4-3-7-8-7-16 0-9 5-16 14-16z'}
      />
    </svg>
  );
}
