import type { KeyboardEvent } from 'react';
import { useRef, useState } from 'react';
import { QUESTS } from '../../data/world/quests';
import type { DocumentView, QuestView } from '../store';
import { useUi } from '../store';
import { Key } from '../controls';
import { Gem, Icon, Mini, PanelScreen } from '../pecas';
import { menuKeyDown } from '../menuKeys';
import { useKeepFocus } from '../useKeepFocus';
import { Collect } from './Reward';

export function Goals({ quest }: { quest: QuestView }) {
  return (
    <ul className="objetivos" aria-label="Objetivos">
      {quest.goals.map((g) => <li key={g.text} className={g.done ? 'feito' : undefined}>{g.done ? <Mini id="certo" /> : <i className="falta" />}<span>{g.text}</span>{g.need > 1 ? <b>{g.have} de {g.need}</b> : g.done && <b>Feito</b>}</li>)}
    </ul>
  );
}

/** Cada recompensa numa casa. O texto vem pronto do jogo, na ordem moedas, experiência, poções e peça; daqui saem só os desenhos. */
export function Rewards({ quest }: { quest: QuestView }) {
  const r = QUESTS[quest.id]?.reward, gear = r?.gear;
  const icons = r ? ['coin', 'scroll', ...(r.potions ? ['potion-health'] : []), ...(gear ? [gear.kinds === 'weapon' ? 'sword' : (gear.kinds[0] ?? 'chest')] : [])] : [];
  return (
    <ul className="recompensas" aria-label="Recompensa">
      {quest.rewards.map((text, i) => {
        const piece = gear && i === quest.rewards.length - 1, name = piece ? text.replace(/ \(.*\)$/, '') : text;
        return (
          <li key={text}>
            <span className={piece ? `casa item ${gear.rarity}` : 'casa'}><Icon id={icons[i] ?? 'scroll'} />{piece && <Gem rarity={gear.rarity} />}</span>
            <span>{name}{piece && <small className={gear.rarity}>{text.slice(name.length + 2, -1)}</small>}</span>
          </li>
        );
      })}
    </ul>
  );
}

/** O que a missão muda além da recompensa: outra que se perde, ou o mundo depois dela. */
export const Price = ({ quest }: { quest: QuestView }) => <>{quest.effect && <p className="melhor">Depois: {quest.effect.charAt(0).toLowerCase() + quest.effect.slice(1)}.</p>}{quest.closes && <p className="pior">Aceitar esta fecha “{quest.closes}”.</p>}</>;

/** Missões aceitas, concluídas e papéis já lidos. */
export function JournalScreen() {
  const journal = useUi((s) => s.journal);
  const request = useUi((s) => s.request);
  const [picked, setPicked] = useState<string | null>(null);
  const area = useRef<HTMLDivElement>(null);
  useKeepFocus(area, '.linha[aria-pressed="true"]', '.linha');
  if (!journal) return null;
  const active = journal.quests.filter((q) => q.stage === 'active' || q.stage === 'ready'), open = journal.quests.filter((q) => q.stage === 'open'), done = journal.quests.filter((q) => q.stage === 'done');
  const quest = journal.quests.find((q) => q.id === picked), doc = journal.documents.find((d) => d.id === picked);
  const shown = quest ?? (doc ? undefined : active[0] ?? open[0]);
  const row = (q: QuestView) => (
    <li key={q.id}><button type="button" className={`linha ${q.stage}`} aria-pressed={shown?.id === q.id} onClick={() => setPicked(q.id)}>
      {q.stage !== 'active' && <Mini id={q.stage === 'done' ? 'certo' : 'missao'} />}<span>{q.title}</span><small>{q.stage === 'ready' ? 'Recompensa a recolher' : q.stage === 'done' ? 'Concluída' : q.stage === 'open' ? `${q.giver}, nível ${q.level}` : q.where}</small>
    </button></li>
  );
  return (
    <PanelScreen panel="quests" titleId="journal-title" className="missoes">
      <div className="colunas" ref={area}>
        <section className="recuo lista" aria-label="Lista">
          <h3>Em andamento</h3>
          {active.length ? <ul>{active.map(row)}</ul> : <p className="sub">Nenhuma missão aceita.</p>}
          {open.length > 0 && <><h3>Missões novas</h3><ul>{open.map(row)}</ul></>}
          {done.length > 0 && <><h3>Concluídas</h3><ul>{done.map(row)}</ul></>}
          <h3>Papéis encontrados <small>{journal.documents.length} de {journal.documentsTotal}</small></h3>
          {journal.documents.length ? <ul>{journal.documents.map((d) => <li key={d.id}><button type="button" className="linha" aria-pressed={doc?.id === d.id} onClick={() => setPicked(d.id)}><span>{d.title}</span><small>{d.author}</small></button></li>)}</ul> : <p className="sub">Nenhum ainda. Eles ficam pelo chão, longe das estradas.</p>}
        </section>
        {doc ? <Paper key={doc.id} doc={doc} /> : shown ? (
          <article className="missao" key={shown.id}>
            <header>
              <h2>{shown.title}</h2>
              <p className="sub">Nível {shown.level}. Pedida por {shown.giver}{shown.where && `. ${shown.where}`}.</p>
            </header>
            <p className="fala">{shown.text}</p>
            <div><h3>Objetivos</h3><Goals quest={shown} /></div>
            <div><h3>{shown.stage === 'done' ? 'Recompensa recebida' : 'Recompensa'}</h3><Rewards quest={shown} /></div>
            {shown.stage === 'open' ? <><Price quest={shown} /><div className="seguir"><button type="button" className="botao principal" onClick={() => request({ type: 'accept', quest: shown.id })}>Aceitar missão</button></div></> : shown.stage === 'ready' ? <div className="seguir"><Collect quest={shown} bagFull={journal.bagFull} /></div> : <Follow quest={shown} />}
          </article>
        ) : <p className="nada">Escolha uma missão ou um papel para ler.</p>}
      </div>
    </PanelScreen>
  );
}

/** Usa o destino do mapa. Só aparece quando a missão tem um sinal num mapa já visitado. */
function Follow({ quest }: { quest: QuestView }) {
  const maps = useUi((s) => s.maps);
  const request = useUi((s) => s.request);
  if (quest.stage === 'done') return null;
  const map = [...maps].sort((a, b) => Number(b.here) - Number(a.here)).find((m) => m.pins.some((p) => p.kind === 'quest' && p.name === quest.title));
  const pin = map?.pins.find((p) => p.kind === 'quest' && p.name === quest.title);
  if (!map || !pin) return <p className="sub">{quest.where} ainda não está no seu mapa.</p>;
  // Ao avançar, a missão pode mudar de lugar: o destino antigo não conta como seguido.
  const g = map.guide, followed = !!g && g.name === quest.title && Math.hypot(g.x - pin.x, g.y - pin.y) < 0.002;
  return (
    <div className="seguir">
      <button type="button" className={followed ? 'botao' : 'botao principal'} onClick={() => request({ type: 'guide', to: followed ? null : { map: map.id, x: pin.x, y: pin.y, name: quest.title, marker: null } })}>{followed && <Mini id="fechar" />}{followed ? 'Parar de seguir' : 'Seguir no mapa'}</button>
      {followed && <p className="sub" role="status">Uma seta aponta o caminho.</p>}
    </div>
  );
}

function Paper({ doc }: { doc: DocumentView }) {
  return <article className="papel escrito"><div><h2>{doc.title}</h2><p className="autor">{doc.author}</p>{doc.text.map((t) => <p key={t}>{t}</p>)}</div></article>;
}

export function DocumentScreen() {
  const doc = useUi((s) => s.document);
  const setPanel = useUi((s) => s.setPanel);
  if (!doc) return null;
  // Só há um botão: as setas rolam o papel, se ele for longo.
  const onKeyDown = (e: KeyboardEvent<HTMLElement>) => {
    const step = { ArrowDown: 0.2, ArrowUp: -0.2, PageDown: 0.9, PageUp: -0.9 }[e.key], text = e.currentTarget.querySelector('.escrito > div');
    if (!step || !text) { menuKeyDown(e, true); return; }
    e.preventDefault();
    text.scrollBy({ top: step * text.clientHeight });
  };
  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-label={doc.title} onKeyDown={onKeyDown}>
      <div className="documento">
        <Paper doc={doc} />
        <button type="button" className="botao" autoFocus onClick={() => setPanel(null)}>Fechar <Key>Esc</Key></button>
      </div>
    </div>
  );
}
