import { useState } from 'react';
import type { DocumentView, QuestView } from '../store';
import { useUi } from '../store';
import { Key } from '../controls';
import { menuKeyDown } from '../menuKeys';
import { PanelHead } from '../PanelHead';

export function Goals({ quest }: { quest: QuestView }) {
  return (
    <ul className="goals">
      {quest.goals.map((g) => <li key={g.text} className={g.done ? 'done' : undefined}><span>{g.text}</span>{g.need > 1 && <b>{g.have} de {g.need}</b>}{g.need === 1 && g.done && <b>Feito</b>}</li>)}
    </ul>
  );
}

/** Missões aceitas, concluídas e papéis já lidos. */
export function JournalScreen() {
  const journal = useUi((s) => s.journal);
  const [picked, setPicked] = useState<string | null>(null);
  if (!journal) return null;
  const active = journal.quests.filter((q) => q.stage !== 'done'), done = journal.quests.filter((q) => q.stage === 'done');
  const quest = journal.quests.find((q) => q.id === picked), doc = journal.documents.find((d) => d.id === picked);
  const shown = quest ?? (doc ? undefined : active[0]);
  const row = (q: QuestView) => <li key={q.id}><button type="button" className={`quest-row ${q.stage}`} aria-pressed={shown?.id === q.id} onClick={() => setPicked(q.id)}><span>{q.title}</span><small>{q.stage === 'ready' ? `Fale com ${q.receiver}` : q.stage === 'done' ? 'Concluída' : q.where}</small></button></li>;
  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-labelledby="journal-title" onKeyDown={(e) => menuKeyDown(e, true)}>
      <div className="slab panel journal-screen">
        <PanelHead current="quests" titleId="journal-title" />
        <section aria-label="Lista">
          <h3>Em andamento</h3>
          {active.length ? <ul className="quest-list">{active.map(row)}</ul> : <p className="help">Nenhuma missão aceita. Quem tem um “!” sobre a cabeça precisa de ajuda.</p>}
          {done.length > 0 && <><h3>Concluídas</h3><ul className="quest-list">{done.map(row)}</ul></>}
          <h3>Papéis encontrados <small>{journal.documents.length} de {journal.documentsTotal}</small></h3>
          <ul className="quest-list">{journal.documents.map((d) => <li key={d.id}><button type="button" className="quest-row" aria-pressed={doc?.id === d.id} onClick={() => setPicked(d.id)}><span>{d.title}</span><small>{d.author}</small></button></li>)}</ul>
        </section>
        <aside className="detail" aria-live="polite">
          {doc ? <Paper doc={doc} /> : shown ? (
            <article>
              <h3>{shown.title}</h3>
              <p className="kind">Nível {shown.level}. Pedida por {shown.giver}{shown.where ? `. ${shown.where}` : ''}.</p>
              <blockquote>{shown.text}</blockquote>
              <Goals quest={shown} />
              <p className="reward"><b>Recompensa</b> {shown.rewards.join(', ')}</p>
            </article>
          ) : <p className="help">Escolha uma missão ou um papel para ler.</p>}
        </aside>
      </div>
    </div>
  );
}

function Paper({ doc }: { doc: DocumentView }) {
  return <article className="paper"><h3>{doc.title}</h3><p className="author">{doc.author}</p>{doc.text.map((t) => <p key={t}>{t}</p>)}</article>;
}

export function DocumentScreen() {
  const doc = useUi((s) => s.document);
  const setPanel = useUi((s) => s.setPanel);
  if (!doc) return null;
  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-label={doc.title} onKeyDown={(e) => menuKeyDown(e, true)}>
      <div className="document">
        <Paper doc={doc} />
        <button type="button" className="action primary" autoFocus onClick={() => setPanel(null)}>Guardar <Key>Esc</Key></button>
      </div>
    </div>
  );
}
