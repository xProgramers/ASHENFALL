import Phaser from 'phaser';
import { useUi } from '../../ui/store';
import { getManifest, preloadCharacter } from '../assets/characters';
import { createEffectTextures } from '../effects/Effects';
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
  }

  create(): void {
    if (useUi.getState().fatalError) return;
    for (const id of [heroId(), 'goblin']) {
      getManifest(this, id);
      for (const layer of ['body', 'legs', 'weapon']) if (this.textures.exists(`${id}-${layer}`)) crispTexture(this, `${id}-${layer}`);
    }
    createEffectTextures(this);
    this.scene.start('game');
  }
}

export function heroId(): string {
  return useUi.getState().character?.gender === 'female' ? 'hero-f' : 'hero-m';
}
