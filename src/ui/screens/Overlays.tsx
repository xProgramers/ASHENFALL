import type { ReactNode } from 'react';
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
      <div className={view === 'menu' ? 'slab dialog narrow' : 'slab dialog'}>
        {view === 'menu' && (
          <>
            <h2>Jogo pausado</h2>
            <nav className="list" aria-label="Pausa">
              <button type="button" autoFocus={last === 'menu'} onClick={() => setPaused(false)}>Continuar</button>
              <button type="button" autoFocus={last === 'settings'} onClick={() => open('settings')}>Configurações</button>
              <button type="button" autoFocus={last === 'controls'} onClick={() => open('controls')}>Controles</button>
              <button type="button" autoFocus={last === 'leave'} onClick={() => open('leave')}>Voltar ao título</button>
            </nav>
          </>
        )}
        {view === 'settings' && <SettingsPanel onBack={back} />}
        {view === 'controls' && <Controls onBack={back} />}
        {view === 'leave' && (
          <>
            <h2>Voltar ao título?</h2>
            <p>O personagem é salvo agora, e você continua deste ponto quando quiser.</p>
            <div className="form-actions">
              <button type="button" className="action primary" autoFocus onClick={quitToTitle}>Salvar e voltar</button>
              <button type="button" className="action" onClick={back}>Ficar no jogo</button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function Controls({ onBack }: { onBack(): void }) {
  // O jogo está pausado: basta ler as habilidades uma vez.
  const [skills] = useState(() => useUi.getState().hud?.skills.filter((s) => s.id !== null) ?? []);
  return (
    <>
      <h2>Controles</h2>
      <dl className="controls">
        <Row keys={moveKeys}>Andar</Row>
        <Row keys={<Mouse button="left" />}>Atacar. O golpe vai para o alvo marcado, mesmo com você andando para outro lado.</Row>
        <Row keys={<Key>Tab</Key>}>Trocar de alvo<small>Atacar com o cursor sobre um inimigo também o escolhe.</small></Row>
        <Row keys={<><Mouse button="right" /><i>ou</i><Key>Espaço</Key></>}>
          Bloquear. No instante do golpe, o bloqueio atordoa o inimigo.
        </Row>
        <Row keys={<Key>Shift</Key>}>Esquivar</Row>
        {skills.map((s) => (
          <Row key={s.key} keys={<Key>{s.key}</Key>}>{s.name}{s.description && <small>{s.description}</small>}</Row>
        ))}
        <Row keys={<><Key>1</Key><Key>2</Key><Key>3</Key></>}>Trocar entre as três armas escolhidas na mochila</Row>
        <Row keys={<><Key>4</Key><Key>5</Key></>}>Beber poção de vida ou de mana</Row>
        <Row keys={<Key>I</Key>}>Mochila e equipamento<small>O que cai dos inimigos é recolhido ao passar perto.</small></Row>
        <Row keys={<Key>C</Key>}>Atributos</Row>
        <Row keys={<Key>K</Key>}>Escolher as quatro habilidades da arma</Row>
        <Row keys={<Key>G</Key>}>Falar com moradores e ler papéis</Row>
        <Row keys={<Key>J</Key>}>Missões e papéis lidos</Row>
        <Row keys={<Key>M</Key>}>Mapa</Row>
        <Row keys={<Key>Esc</Key>}>Pausar e continuar</Row>
      </dl>
      <button type="button" className="action" autoFocus onClick={onBack}>Voltar</button>
    </>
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
    <div className="overlay death" role="dialog" aria-modal="true" aria-labelledby="death-title">
      <div className="death-band">
        <h2 id="death-title">Você caiu</h2>
        <p>A Ruptura não deixa ninguém descansar por muito tempo.</p>
        <button ref={button} type="button" className="action primary" disabled={!ready} onClick={requestRespawn}>
          Renascer <Key>Enter</Key>
        </button>
      </div>
    </div>
  );
}
