import Phaser from 'phaser';
import { FIRST_MAP } from '../../data/world/maps';
import { useUi } from '../../ui/store';
import { WorldView } from '../world/WorldView';
import { loadFailed } from './PreloadScene';

/** Entre um mapa e outro: solta o que ficou para trás e carrega só aquele em que o jogador vai entrar. */
export class MapScene extends Phaser.Scene {
  private from = 0;

  constructor() { super('map'); }

  init(data: { from?: number }): void { this.from = data.from ?? 0; }

  preload(): void {
    const map = useUi.getState().session?.hero?.map ?? FIRST_MAP;
    this.load.on('progress', (p: number) => useUi.setState((s) => ({ loadingProgress: Math.max(s.loadingProgress, this.from + p * (1 - this.from)) })));
    this.load.on('loaderror', loadFailed);
    WorldView.forget(this, map);
    WorldView.preload(this, map);
  }

  create(): void {
    if (!useUi.getState().fatalError) this.scene.start('game');
  }
}
