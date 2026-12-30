import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { App } from './ui/App';

const root = document.getElementById('ui');
if (!root) throw new Error('Elemento #ui não encontrado no index.html.');

createRoot(root).render(<StrictMode><App /></StrictMode>);

if (import.meta.env.DEV && new URLSearchParams(location.search).has('mock')) {
  void import('./ui/dev/mock').then((m) => m.startMock());
}
