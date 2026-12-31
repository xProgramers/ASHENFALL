import Phaser from 'phaser';
import { useUi } from '../../ui/store';
import { getManifest, preloadCharacter } from '../assets/characters';
import { WEAPON_IDS } from '../../shared/types';
import { createEffectTextures } from '../effects/Effects';
import { createDropTextures } from '../views/DropsView';
import { FX } from '../effects/Sprites';
import { crispTexture, WorldView } from '../world/WorldView';

export const MAP_KEY = 'map-greenfall-01';

export class PreloadScene extends Phaser.Scene {
  constructor() { super('preload'); }

  preload(): void {
    this.load.on('progress', (p: number) => useUi.setState({ loadingProgress: p }));
    this.load.on('loaderror', (f: Phaser.Loader.File) => {
      useUi.setState({ fatalError: `Não foi possível carregar o arquivo "${f.url}". Reinstale o jogo se o problema continuar.` });
    });
    this.load.json(MAP_KEY, 'assets/world/greenfall-01.tmj');
    WorldView.preload(this);
    preloadCharacter(this, heroId());
    preloadCharacter(this, 'goblin');
    this.load.atlas(FX, 'assets/effects/fx.png', 'assets/effects/fx.json');
  }

  create(): void {
    if (useUi.getState().fatalError) return;
    for (const id of [heroId(), 'goblin']) {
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
