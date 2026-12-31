import { useCallback, useEffect, useState } from 'react';
import type { CharacterSummary } from '../../services/save';
import { saves, useUi } from '../store';
import { Scene } from '../Scene';
import { menuKeyDown } from '../menuKeys';
import { Characters, play } from './Characters';
import { SettingsPanel } from './Settings';

type View = 'menu' | 'settings' | 'characters';

export function Title() {
  const goTo = useUi((s) => s.goTo);
  const [view, setView] = useState<View>('menu');
  const [last, setLast] = useState<View>('menu');
  const [list, setList] = useState<CharacterSummary[] | null>(null);
  const open = (v: View) => { setLast(v); setView(v); };
  const back = () => setView('menu');

  // Sem acesso ao armazenamento, o jogo ainda abre: a lista só fica vazia.
  const reload = useCallback(() => saves.list().then(setList, () => setList([])), []);
  useEffect(() => { void reload(); }, [reload]);

  useEffect(() => {
    if (view === 'menu') return;
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') setView('menu'); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [view]);

  const recent = list?.[0]?.status === 'ok' ? list[0] : null;
  return (
    <main className="screen title">
      <Scene />
      <div className="title-block">
        <h1 className="wordmark">Ashenfall</h1>
        <p className="title-sub">Os Reinos das Cinzas, séculos depois da Ruptura</p>
        {view === 'menu' && list && (
          <nav className="title-menu" aria-label="Menu principal" onKeyDown={menuKeyDown}>
            {recent && <button type="button" autoFocus={last === 'menu'} onClick={() => { play(recent.id).then((ok) => { if (!ok) open('characters'); }, () => open('characters')); }}>Continuar<small>{recent.name}, nível {recent.level}</small></button>}
            <button type="button" autoFocus={!recent && last === 'menu'} onClick={() => goTo('create')}>Novo personagem</button>
            <button type="button" autoFocus={last === 'characters'} onClick={() => open('characters')}>Personagens</button>
            <button type="button" autoFocus={last === 'settings'} onClick={() => open('settings')}>Configurações</button>
            {window.ashenfall?.quit && <button type="button" onClick={() => window.ashenfall?.quit()}>Sair</button>}
          </nav>
        )}
        {view === 'settings' && <div className="slab title-settings" onKeyDown={menuKeyDown}><SettingsPanel onBack={back} /></div>}
        {view === 'characters' && list && <Characters list={list} reload={reload} onBack={back} />}
      </div>
    </main>
  );
}
