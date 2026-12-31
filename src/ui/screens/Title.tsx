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
    <main className="screen tela-titulo">
      <Scene />
      {/* Com uma tela aberta, o nome do jogo dá lugar a ela, mas continua para leitor de tela. */}
      <header className={view === 'menu' ? 'nome-jogo' : 'sr-only'}>
        <h1 data-nome="Ashenfall">Ashenfall</h1>
        <p>Os Reinos das Cinzas, séculos depois da Ruptura</p>
      </header>
      {view === 'menu' && list && (
        <nav className="menu-titulo" aria-label="Menu principal" onKeyDown={menuKeyDown}>
          {recent && <button type="button" className="botao principal" autoFocus={last === 'menu'} onClick={() => { play(recent.id).then((ok) => { if (!ok) open('characters'); }, () => open('characters')); }}>Continuar<small>{recent.name}, nível {recent.level}</small></button>}
          <button type="button" className={recent ? 'botao' : 'botao principal'} autoFocus={!recent && last === 'menu'} onClick={() => goTo('create')}>Novo personagem</button>
          <button type="button" className="botao" autoFocus={last === 'characters'} onClick={() => open('characters')}>Personagens</button>
          <button type="button" className="botao" autoFocus={last === 'settings'} onClick={() => open('settings')}>Configurações</button>
          {window.ashenfall?.quit && <button type="button" className="botao" onClick={() => window.ashenfall?.quit()}>Sair</button>}
        </nav>
      )}
      {view === 'settings' && <section className="painel ajustes" aria-label="Configurações" onKeyDown={menuKeyDown}><SettingsPanel onBack={back} /></section>}
      {view === 'characters' && list && <Characters list={list} reload={reload} onBack={back} />}
    </main>
  );
}
