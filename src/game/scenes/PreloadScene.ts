import Phaser from 'phaser';
import { useUi } from '../../ui/store';
import { getManifest, preloadCharacter } from '../assets/characters';
import { ENEMIES } from '../../data';
import { MAPS } from '../../data/world/maps';
import { NPCS } from '../../data/world/npcs';
import { WEAPON_IDS } from '../../shared/types';
import { createEffectTextures } from '../effects/Effects';
import { createDropTextures } from '../views/DropsView';
import { FX } from '../effects/Sprites';
import { crispTexture, WorldView } from '../world/WorldView';

export const mapKey = (id: string): string => `map-${id}`;
const PEOPLE = [...new Set(Object.values(ENEMIES).map((e) => e.sprite)), ...Object.values(NPCS).map((n) => n.sprite)];

export class PreloadScene extends Phaser.Scene {
  constructor() { super('preload'); }

  preload(): void {
    this.load.on('progress', (p: number) => useUi.setState({ loadingProgress: p }));
    this.load.on('loaderror', (f: Phaser.Loader.File) => {
      useUi.setState({ fatalError: `Não foi possível carregar o arquivo "${f.url}". Reinstale o jogo se o problema continuar.` });
    });
    const maps = Object.keys(MAPS);
    for (const m of maps) this.load.json(mapKey(m), `assets/world/${m}.tmj`);
    WorldView.preload(this, maps);
    preloadCharacter(this, heroId());
    for (const id of PEOPLE) preloadCharacter(this, id);
    this.load.atlas(FX, 'assets/effects/fx.png', 'assets/effects/fx.json');
  }

  create(): void {
    if (useUi.getState().fatalError) return;
    for (const id of [heroId(), ...PEOPLE]) {
      getManifest(this, id);
      for (const layer of ['body', 'legs', ...WEAPON_IDS, 'dagger']) if (this.textures.exists(`${id}-${layer}`)) crispTexture(this, `${id}-${layer}`);
    }
    crispTexture(this, FX);
    createEffectTextures(this);
    createDropTextures(this);
    this.scene.start('game');
  }
}

export function heroId(): string {
  return useUi.getState().character?.gender === 'female' ? 'hero-f' : 'hero-m';
}
