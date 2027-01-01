import type { KeyboardEvent as ReactKeyboardEvent, ReactNode } from 'react';
import { useEffect, useRef, useState } from 'react';
import { useUi } from '../store';
import { menuKeyDown } from '../menuKeys';
import { Key, Mouse, moveKeys } from '../controls';
import { SettingsPanel } from './Settings';

type View = 'menu' | 'settings' | 'controls' | 'leave';

export function PauseMenu() {
  const setPaused = useUi((s) => s.setPaused);
  const quitToTitle = useUi((s) => s.quitToTitle);
  const [view, setView] = useState<View>('menu');
  const [last, setLast] = useState<View>('menu');
  const open = (v: View) => { setLast(v); setView(v); };
  const back = () => setView('menu');
  const heading = { menu: 'Jogo pausado', settings: 'Configurações', controls: 'Controles', leave: 'Voltar ao título' }[view];

  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-label={heading} onKeyDown={(e) => menuKeyDown(e, true)}>
      <div className={`pausa ${view === 'menu' ? 'inicial' : view}`}>
        <div className="correntes" aria-hidden="true"><i className="corrente" /><i className="corrente" /></div>
        <div className={view === 'settings' ? 'painel ajustes' : 'painel'}>
          {view === 'menu' && (
            <>
              <h2>Jogo pausado</h2>
              <nav aria-label="Pausa">
                <button type="button" className="botao principal" autoFocus={last === 'menu'} onClick={() => setPaused(false)}>Continuar</button>
                <button type="button" className="botao" autoFocus={last === 'settings'} onClick={() => open('settings')}>Configurações</button>
                <button type="button" className="botao" autoFocus={last === 'controls'} onClick={() => open('controls')}>Controles</button>
                <button type="button" className="botao" autoFocus={last === 'leave'} onClick={() => open('leave')}>Voltar ao título</button>
              </nav>
            </>
          )}
          {view === 'settings' && <SettingsPanel onBack={back} />}
          {view === 'controls' && <Controls onBack={back} />}
          {view === 'leave' && (
            <>
              <h2>Voltar ao título?</h2>
              <p>O personagem é salvo agora, e você continua deste ponto quando quiser.</p>
              <div className="acoes">
                <button type="button" className="botao principal" autoFocus onClick={quitToTitle}>Salvar e voltar</button>
                <button type="button" className="botao" onClick={back}>Ficar no jogo</button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

const SCROLL: Record<string, number> = { ArrowDown: 80, ArrowUp: -80, PageDown: 320, PageUp: -320 };

function Controls({ onBack }: { onBack(): void }) {
  // O jogo está pausado: basta ler as habilidades uma vez.
  const [skills] = useState(() => useUi.getState().hud?.skills.filter((s) => s.id !== null) ?? []);
  const list = useRef<HTMLDivElement>(null);
  // Só há um botão aqui: as setas rolam a lista em vez de trocar o foco.
  const onKeyDown = (e: ReactKeyboardEvent) => {
    const by = SCROLL[e.key];
    if (by === undefined) return;
    e.preventDefault(); e.stopPropagation();
    list.current?.scrollBy({ top: by });
  };
  return (
    <div className="lista-teclas" onKeyDown={onKeyDown}>
      <h2>Controles</h2>
      <div ref={list} className="recuo">
        <h3>Andar e lutar</h3>
        <dl>
          <Row keys={moveKeys}>Andar</Row>
          <Row keys={<Mouse button="left" />}>Atacar<small>O golpe vai para o alvo marcado, mesmo com você andando para outro lado.</small></Row>
          <Row keys={<Key>Tab</Key>}>Trocar de alvo<small>Atacar com o cursor sobre um inimigo também o escolhe.</small></Row>
          <Row keys={<><Mouse button="right" /><span>ou</span><Key>Espaço</Key></>}>Bloquear<small>No instante do golpe, o bloqueio atordoa o inimigo.</small></Row>
          <Row keys={<Key>Shift</Key>}>Esquivar<small>Segure a tecla para sair correndo da esquiva.</small></Row>
          <Row keys={<Key>X</Key>}>Correr<small>Liga e desliga. Atacar, bloquear ou levar um golpe interrompe a corrida por um instante.</small></Row>
          <Row keys={<><Key>1</Key><Key>2</Key><Key>3</Key></>}>Trocar entre as três armas escolhidas na mochila</Row>
          <Row keys={<><Key>4</Key><Key>5</Key></>}>Beber poção de vida ou de mana</Row>
        </dl>
        {skills.length > 0 && <h3>Habilidades da arma na mão</h3>}
        {skills.length > 0 && <dl>{skills.map((s) => <Row key={s.key} keys={<Key>{s.key}</Key>}>{s.name}{s.description && <small>{s.description}</small>}</Row>)}</dl>}
        <h3>Mundo e telas</h3>
        <dl>
          <Row keys={<Key>G</Key>}>Falar com moradores e ler papéis</Row>
          <Row keys={<Key>I</Key>}>Mochila<small>Compare e vista equipamento, e escolha as armas das teclas. O que cai dos inimigos é recolhido ao passar perto.</small></Row>
          <Row keys={<Key>C</Key>}>Atributos</Row>
          <Row keys={<Key>K</Key>}>Habilidades<small>Escolha as quatro de cada arma.</small></Row>
          <Row keys={<Key>J</Key>}>Missões e papéis lidos</Row>
          <Row keys={<Key>M</Key>}>Mapa<small>Marque pontos e escolha um destino.</small></Row>
          <Row keys={<><Key>+</Key><Key>-</Key></>}>Aproximar e afastar o minimapa<small>A roda do mouse sobre ele faz o mesmo.</small></Row>
          <Row keys={<Key>Esc</Key>}>Pausar e continuar</Row>
        </dl>
      </div>
      <button type="button" className="botao" autoFocus onClick={onBack}>Voltar</button>
    </div>
  );
}

function Row({ keys, children }: { keys: ReactNode; children: ReactNode }) {
  return <div><dt>{keys}</dt><dd>{children}</dd></div>;
}

/** Tempo até aceitar o renascimento, para cliques e teclas do combate não pularem a tela. */
const RESPAWN_GUARD_MS = 900;

export function DeathOverlay() {
  const requestRespawn = useUi((s) => s.requestRespawn);
  const [ready, setReady] = useState(false);
  const button = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    const timer = setTimeout(() => setReady(true), RESPAWN_GUARD_MS);
    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    if (!ready) return;
    button.current?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== 'Enter' || e.repeat) return;
      e.preventDefault(); // senão o botão com foco pediria uma segunda vez
      requestRespawn();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [ready, requestRespawn]);

  return (
    <div className="overlay morte" role="dialog" aria-modal="true" aria-labelledby="death-title">
      <div className="caiu">
        <h2 id="death-title">Você caiu</h2>
        <p>A Ruptura não deixa ninguém descansar por muito tempo.</p>
        <button ref={button} type="button" className="botao principal" disabled={!ready} onClick={requestRespawn}>
          Renascer <Key>Enter</Key>
        </button>
      </div>
    </div>
  );
}
