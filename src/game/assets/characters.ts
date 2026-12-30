import type Phaser from 'phaser';
import type { CharacterManifest } from '../../shared/types';

const DIR = 'assets/characters';
export const manifestKey = (id: string) => `manifest-${id}`;

/** Lê o manifesto e, quando ele chega, enfileira as camadas que ele declara. */
export function preloadCharacter(scene: Phaser.Scene, id: string): void {
  const key = manifestKey(id);
  scene.load.json(key, `${DIR}/${id}.json`);
  scene.load.once(`filecomplete-json-${key}`, () => {
    const m = getManifest(scene, id);
    scene.load.atlas(`${id}-body`, `${DIR}/${m.body.image}`, `${DIR}/${m.body.atlas}`);
    if (m.legs) scene.load.atlas(`${id}-legs`, `${DIR}/${m.legs.image}`, `${DIR}/${m.legs.atlas}`);
    for (const [w, l] of Object.entries(m.weapons ?? {})) scene.load.atlas(`${id}-${w}`, `${DIR}/${l.image}`, `${DIR}/${l.atlas}`);
  });
}

export function getManifest(scene: Phaser.Scene, id: string): CharacterManifest {
  const m = scene.cache.json.get(manifestKey(id)) as CharacterManifest | undefined;
  if (!m?.clips?.idle || !m.body) throw new Error(`Manifesto do personagem "${id}" ausente ou inválido.`);
  return m;
}
