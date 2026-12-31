import Phaser from 'phaser';
import { useUi } from '../ui/store';
import { music } from './effects/Music';
import { GameScene } from './scenes/GameScene';
import { MapScene } from './scenes/MapScene';
import { PreloadScene } from './scenes/PreloadScene';

/** Liga o ciclo de vida do Phaser às telas: existe um jogo só entre "loading" e a volta ao título. */
export function bootGame(parent: HTMLElement): void {
  let game: Phaser.Game | null = null;
  const start = () => {
    game = new Phaser.Game({
      type: Phaser.AUTO, parent, backgroundColor: '#1c2320', banner: false, disableContextMenu: true,
      scale: { mode: Phaser.Scale.RESIZE, width: '100%', height: '100%' },
      render: { powerPreference: 'high-performance', roundPixels: false },
      audio: { noAudio: true },
      input: { keyboard: false },
      scene: [PreloadScene, MapScene, GameScene],
    });
    if (import.meta.env.DEV || new URLSearchParams(location.search).has('teste')) Object.assign(window, { __game: game, __music: music });
  };
  useUi.subscribe((s, prev) => {
    if (s.screen === 'loading' && prev.screen !== 'loading' && !game) start();
    if (s.screen === 'title' && game) { game.scene.stop('game'); music.stop(); game.destroy(true); game = null; }
  });
  const fail = (e: unknown) => useUi.setState({ fatalError: e instanceof Error ? e.message : String(e) });
  window.addEventListener('error', (e) => fail(e.error ?? e.message));
  window.addEventListener('unhandledrejection', (e) => fail(e.reason));
}
