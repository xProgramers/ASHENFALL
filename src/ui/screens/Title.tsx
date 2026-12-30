import { useEffect, useState } from 'react';
import { useUi } from '../store';
import { Scene } from '../Scene';
import { menuKeyDown } from '../menuKeys';
import { SettingsPanel } from './Settings';

export function Title() {
  const goTo = useUi((s) => s.goTo);
  const [view, setView] = useState<'menu' | 'settings'>('menu');
  const [returning, setReturning] = useState(false);
  const closeSettings = () => { setReturning(true); setView('menu'); };

  useEffect(() => {
    if (view !== 'settings') return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') { setReturning(true); setView('menu'); }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [view]);

  return (
    <main className="screen title">
      <Scene />
      <div className="title-block">
        <h1 className="wordmark">Ashenfall</h1>
        <p className="title-sub">Os Reinos das Cinzas, séculos depois da Ruptura</p>
        {view === 'menu' ? (
          <nav className="title-menu" aria-label="Menu principal" onKeyDown={menuKeyDown}>
            <button type="button" autoFocus={!returning} onClick={() => goTo('create')}>Novo personagem</button>
            <button type="button" autoFocus={returning} onClick={() => setView('settings')}>Configurações</button>
            {window.ashenfall?.quit && <button type="button" onClick={() => window.ashenfall?.quit()}>Sair</button>}
          </nav>
        ) : (
          <div className="slab title-settings" onKeyDown={menuKeyDown}><SettingsPanel onBack={closeSettings} /></div>
        )}
      </div>
    </main>
  );
}
