import type { WeaponId } from '../shared/types';
import { lookKey, type HeroId, type Look } from '../shared/wardrobe/names';
import type { Cut } from '../shared/wardrobe/pack';
import { Tailor, type LayerId, type Order, type Part } from '../shared/wardrobe/tailor';
import { Workshop, type FromWorkshop, type ToWorkshop } from '../shared/wardrobe/workshop';
import { loadFrom } from './wardrobeFiles';

/** Uma camada pronta para desenhar: a mesma tela serve à mochila e ao jogo. */
export interface Layer { image: HTMLCanvasElement; frames: Record<string, Cut> }
export interface Outfit { key: string; parts: Partial<Record<LayerId, Layer>>; /** Todas as camadas chegaram. */ done: boolean }

interface Job { id: number; order: Order; outfit: Outfit; failed: boolean; wearers: Set<(o: Outfit | 'missing') => void> }
/** Aparências prontas que ficam guardadas sem ninguém usando (cerca de 25 MB cada). */
const SPARE = 2;
/** Na linha principal, trabalha só um pedaço de cada quadro do jogo. */
const MAIN_SLICE_MS = 8;

const jobs = new Map<string, Job>();
let nextId = 1;
let send: ((m: ToWorkshop) => void) | null = null;

function canvasOf(p: Part): Layer {
  const image = document.createElement('canvas');
  image.width = p.width; image.height = p.height;
  image.getContext('2d', { willReadFrequently: true })?.putImageData(new ImageData(p.rgba, p.width, p.height), 0, 0);
  return { image, frames: p.frames };
}

function receive(m: FromWorkshop): void {
  const job = [...jobs.values()].find((j) => j.id === m.id);
  if (!job) return;
  if ('part' in m) job.outfit.parts[m.part.layer] = canvasOf(m.part);
  else if ('done' in m) job.outfit.done = true;
  else { job.failed = true; jobs.delete(job.outfit.key); console.warn(`Vestuário: ${m.error}`); }
  for (const tell of [...job.wearers]) tell(job.failed ? 'missing' : job.outfit);
  sweep();
}

const busy = (j: Job) => !j.outfit.done && !j.failed;

/** Abre a oficina no worker; se ele não abrir ou cair, refaz na linha principal o que estava em andamento. */
function workshop(): (m: ToWorkshop) => void {
  const folder = new URL('assets/wardrobe/', document.baseURI).href;
  const here = () => {
    const shop = new Workshop(new Tailor(loadFrom(folder), (t) => console.warn(t)), receive, MAIN_SLICE_MS);
    return (m: ToWorkshop) => shop.receive(m);
  };
  try {
    const worker = new Worker(new URL('./wardrobe.worker.ts', import.meta.url), { type: 'module' });
    worker.onmessage = (e: MessageEvent<FromWorkshop>) => receive(e.data);
    worker.onerror = (e) => {
      e.preventDefault(); worker.terminate(); worker.onerror = null;
      console.warn('Vestuário: sem worker, montando na linha principal');
      const again = (send = here());
      for (const j of jobs.values()) if (busy(j)) again({ id: j.id, order: j.order });
    };
    worker.postMessage({ folder });
    return (m) => worker.postMessage(m);
  } catch { return here(); }
}

/** Solta o que ninguém mais espera: o que está a meio, se há outro na fila, e as aparências antigas. */
function sweep(): void {
  const wanted = [...jobs.values()].some((j) => busy(j) && j.wearers.size > 0);
  let spare = [...jobs.values()].filter((j) => !busy(j) && !j.wearers.size).length - SPARE;
  for (const [key, j] of jobs) {
    if (j.wearers.size) continue;
    if (busy(j)) { if (wanted) { jobs.delete(key); send?.({ cancel: j.id }); } } else if (spare-- > 0) jobs.delete(key);
  }
}

/** Pede a aparência. `tell` é chamado a cada camada que chega, e na hora com o que já existir. Devolve como parar de esperar. */
export function wear(hero: HeroId, look: Look, first: readonly WeaponId[], tell: (o: Outfit | 'missing') => void): () => void {
  const key = lookKey(hero, look);
  let job = jobs.get(key);
  jobs.delete(key);
  const fresh = !job;
  job ??= { id: nextId++, order: { hero, look, first }, outfit: { key, parts: {}, done: false }, failed: false, wearers: new Set() };
  jobs.set(key, job);
  const mine = (o: Outfit | 'missing') => tell(o);
  job.wearers.add(mine);
  sweep();
  if (fresh) (send ??= workshop())({ id: job.id, order: job.order });
  else if (Object.keys(job.outfit.parts).length) tell(job.outfit);
  return () => { job.wearers.delete(mine); sweep(); };
}
