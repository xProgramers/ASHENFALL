import type Phaser from 'phaser';
import type { CharacterManifest } from '../../shared/types';
import type { HeroId } from '../../shared/wardrobe/names';

/** Veste o que o jogador equipa: camadas compostas na hora, sem atlas próprio. */
export const isHero = (id: string): id is HeroId => id === 'hero-m' || id === 'hero-f';

const DIR = 'assets/characters';
export const manifestKey = (id: string) => `manifest-${id}`;

/** Lê o manifesto e, quando ele chega, enfileira o desenho que ele declara. O do herói é montado pelo `HeroSkin`. */
export function preloadCharacter(scene: Phaser.Scene, id: string): void {
  const key = manifestKey(id);
  scene.load.json(key, `${DIR}/${id}.json`);
  if (isHero(id)) return;
  scene.load.once(`filecomplete-json-${key}`, () => {
    const m = getManifest(scene, id);
    if (m.body) scene.load.atlas(`${id}-body`, `${DIR}/${m.body.image}`, `${DIR}/${m.body.atlas}`);
  });
}

export function getManifest(scene: Phaser.Scene, id: string): CharacterManifest {
  const m = scene.cache.json.get(manifestKey(id)) as CharacterManifest | undefined;
  if (!m?.clips?.idle || (!m.body && !isHero(id))) throw new Error(`Manifesto do personagem "${id}" ausente ou inválido.`);
  return m;
}
