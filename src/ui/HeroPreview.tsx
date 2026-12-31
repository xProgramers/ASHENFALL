import { useEffect, useRef, useState, type RefObject } from 'react';
import type { CharacterManifest, ClassId, ClipId, ClipMeta, Dir8, Gender, WeaponId } from '../shared/types';
import { DIRS } from '../shared/types';
import { Icon } from './pecas';
import { useReducedMotion } from './useReducedMotion';

interface Rect { x: number; y: number; w: number; h: number }
interface AtlasFrame { frame: Rect; rotated?: boolean; spriteSourceSize?: Rect }
interface Layer { image: HTMLImageElement; frames: Record<string, AtlasFrame> }
interface Hero { manifest: CharacterManifest; idle: ClipMeta; layers: Layer[]; weapons: Partial<Record<WeaponId, Layer>> }

const FOLDER = 'assets/characters/';
const resolve = (path: string) => (path.startsWith(FOLDER) ? path : FOLDER + path.replace(/^\.?\//, ''));

async function loadJson<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url}: ${res.status}`);
  return (await res.json()) as T;
}

async function loadLayer(src: { image: string; atlas: string }): Promise<Layer> {
  const image = new Image();
  image.src = resolve(src.image);
  const [atlas] = await Promise.all([loadJson<{ frames: Record<string, AtlasFrame> }>(resolve(src.atlas)), image.decode()]);
  return { image, frames: atlas.frames };
}

async function loadHero(gender: Gender): Promise<Hero> {
  const manifest = await loadJson<CharacterManifest>(`${FOLDER}hero-${gender === 'male' ? 'm' : 'f'}.json`);
  const idle = manifest.clips.idle;
  if (!idle) throw new Error(`${manifest.id}: sem clipe idle`);
  const layers = manifest.legs ? [await loadLayer(manifest.legs)] : [];
  layers.push(await loadLayer(manifest.body));
  // A arma é um extra: se faltar, o corpo ainda aparece.
  const weapons: Hero['weapons'] = {};
  await Promise.all(Object.entries(manifest.weapons ?? {}).map(([id, l]) => loadLayer(l).then((layer) => { weapons[id as WeaponId] = layer; }, () => undefined)));
  return { manifest, idle, layers, weapons };
}

const mirrored: Partial<Record<Dir8, Dir8>> = { SW: 'SE', W: 'E', NW: 'NE' };
const facing: Record<Dir8, string> = {
  S: 'de frente', SW: 'de frente, virado para a esquerda', W: 'de lado, para a esquerda', NW: 'de costas, virado para a esquerda',
  N: 'de costas', NE: 'de costas, virado para a direita', E: 'de lado, para a direita', SE: 'de frente, virado para a direita',
};

const WEAPON_NAME: Record<WeaponId, string> = { sword: 'espada', dagger: 'par de adagas', hammer: 'martelo', spear: 'lança', bow: 'arco', crossbow: 'besta', staff: 'cajado', book: 'livro mágico' };

function drawHero(ctx: CanvasRenderingContext2D, hero: Hero, weapon: WeaponId, clip: ClipId, dir: Dir8, index: number): void {
  const size = hero.manifest.frameSize;
  const source = mirrored[dir] ?? dir;
  const name = `${clip}/${source}/${String(index).padStart(2, '0')}`;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, size, size);
  if (source !== dir) ctx.setTransform(-1, 0, 0, 1, size, 0);
  for (const { image, frames } of [...hero.layers, hero.weapons[weapon]].filter((l) => l !== undefined)) {
    const f = frames[name];
    if (!f) continue;
    const { x, y, w, h } = f.frame;
    const at = f.spriteSourceSize ?? { x: 0, y: 0 };
    if (f.rotated) {
      // Quadro guardado a 90° no sentido horário: desfaz o giro ao desenhar.
      ctx.save();
      ctx.translate(at.x, at.y + h);
      ctx.rotate(-Math.PI / 2);
      ctx.drawImage(image, x, y, h, w, 0, 0, h, w);
      ctx.restore();
    } else {
      ctx.drawImage(image, x, y, w, h, at.x, at.y, w, h);
    }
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
const STRIKE_FRAME_MS = 48, AIM_MS = 2600;

/** Folhas já abertas: reabrir a mochila mostra o personagem na hora. */
const LOADED: Partial<Record<Gender, Hero>> = {};

/** Folhas do personagem, carregadas uma vez por gênero. 'missing' se o arquivo não abrir. */
function useHero(gender: Gender): Hero | 'missing' | undefined {
  const [heroes, setHeroes] = useState<Partial<Record<Gender, Hero | 'missing'>>>({ ...LOADED });
  const loaded = heroes[gender];
  useEffect(() => {
    if (loaded) return;
    let alive = true;
    const store = (value: Hero | 'missing') => { if (value !== 'missing') LOADED[gender] = value; if (alive) setHeroes((all) => ({ ...all, [gender]: value })); };
    loadHero(gender).then(store, () => store('missing'));
    return () => { alive = false; };
  }, [gender, loaded]);
  return loaded;
}

function HeroCanvas({ hero, gender, weapon, dir, at }: { hero: Hero; gender: Gender; weapon: WeaponId; dir: Dir8; at: RefObject<HTMLCanvasElement | null> }) {
  const { frameSize, anchor } = hero.manifest;
  return <canvas ref={at} width={frameSize} height={frameSize} style={{ translate: `${-anchor.x * 100}% ${-anchor.y * 100}%` }} role="img" aria-label={`Personagem ${gender === 'male' ? 'masculino' : 'feminino'} com ${WEAPON_NAME[weapon]}, ${facing[dir]}`} />;
}

/** Personagem parado, respirando, com a arma na mão. `turn` conta oitavos de volta a partir da frente; o ponto do chão fica no canto de cima à esquerda do lugar dado pelo CSS. */
export function HeroFigure({ gender, weapon, turn }: { gender: Gender; weapon: WeaponId; turn: number }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const still = useReducedMotion();
  const loaded = useHero(gender);
  const hero = typeof loaded === 'object' ? loaded : null;
  const dir = DIRS[((turn % DIRS.length) + DIRS.length) % DIRS.length] ?? 'S';
  useEffect(() => {
    const ctx = canvas.current?.getContext('2d');
    if (!ctx || !hero) return;
    let i = 0;
    drawHero(ctx, hero, weapon, 'idle', dir, 0);
    if (still || hero.idle.frames < 2) return;
    const timer = window.setInterval(() => drawHero(ctx, hero, weapon, 'idle', dir, (i = (i + 1) % hero.idle.frames)), 1000 / hero.idle.fps);
    return () => clearInterval(timer);
  }, [hero, weapon, dir, still]);
  return hero ? <HeroCanvas hero={hero} gender={gender} weapon={weapon} dir={dir} at={canvas} /> : loaded === 'missing' ? <Silhouette female={gender === 'female'} /> : null;
}

export function HeroPreview({ gender, classId }: { gender: Gender; classId: ClassId }) {
  const [turn, setTurn] = useState(0);
  const canvas = useRef<HTMLCanvasElement>(null);
  const still = useReducedMotion();
  const loaded = useHero(gender);
  const hero = typeof loaded === 'object' ? loaded : null;
  const dir = DIRS[(DIRS.indexOf(SHOW[classId].from) + turn) % DIRS.length] ?? 'S';

  const shownClass = useRef(classId);
  useEffect(() => {
    const ctx = canvas.current?.getContext('2d');
    if (!ctx || !hero) return;
    const { look, clip, aimFrame } = SHOW[classId], attack = hero.manifest.clips[clip];
    // Escolher outra classe saca a arma e dá um golpe; girar ou trocar o gênero, não.
    let strike = !still && attack && shownClass.current !== classId ? attack.frames : 0;
    shownClass.current = classId;
    let i = 0, timer = 0;
    if (attack && aimFrame !== undefined) {
      const aim = () => {
        drawHero(ctx, hero, look, clip, dir, (aimFrame + i) % attack.frames);
        if (still) return;
        timer = window.setTimeout(aim, i === 0 ? AIM_MS : STRIKE_FRAME_MS);
        i = (i + 1) % attack.frames;
      };
      aim();
      return () => clearTimeout(timer);
    }
    drawHero(ctx, hero, look, 'idle', dir, 0);
    if (still || hero.idle.frames < 2) return;
    const next = () => {
      if (strike > 0 && attack) { drawHero(ctx, hero, look, clip, dir, attack.frames - strike--); timer = window.setTimeout(next, STRIKE_FRAME_MS); return; }
      drawHero(ctx, hero, look, 'idle', dir, (i = (i + 1) % hero.idle.frames));
      timer = window.setTimeout(next, 1000 / hero.idle.fps);
    };
    timer = window.setTimeout(next, strike ? 180 : 1000 / hero.idle.fps);
    return () => clearTimeout(timer);
  }, [hero, classId, dir, still]);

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
