import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { bootGame } from './game/boot';
import { App } from './ui/App';

const root = document.getElementById('ui');
const stage = document.getElementById('game');
if (!root || !stage) throw new Error('index.html sem os elementos #game e #ui.');

createRoot(root).render(<StrictMode><App /></StrictMode>);

const mock = import.meta.env.DEV && new URLSearchParams(location.search).has('mock');
if (!mock) bootGame(stage);
if (mock) {
  void import('./ui/dev/mock').then((m) => m.startMock());
}
