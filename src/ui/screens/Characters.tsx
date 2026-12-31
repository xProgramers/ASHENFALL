import type { ChangeEvent } from 'react';
import { useRef, useState } from 'react';
import type { CharacterSummary } from '../../services/save';
import { saves, useUi } from '../store';
import { classLabel } from '../classes';
import { formatPlayTime } from '../format';
import { Icon } from '../pecas';

const when = new Intl.DateTimeFormat('pt-BR', { dateStyle: 'short', timeStyle: 'short' });

function download(name: string, text: string): void {
  const url = URL.createObjectURL(new Blob([text], { type: 'application/json' })), a = document.createElement('a');
  Object.assign(a, { href: url, download: name });
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
}

/** Abre o personagem; quando só uma cópia anterior serve, quem chama já avisou. */
export async function play(id: string): Promise<boolean> {
  const f = await saves.load(id);
  if (f) useUi.getState().resumeGame(f);
  return f !== null;
}

export function Characters({ list, reload, onBack }: { list: CharacterSummary[]; reload(): Promise<void>; onBack(): void }) {
  const [asking, setAsking] = useState<string | null>(null);
  const [message, setMessage] = useState('');
  const file = useRef<HTMLInputElement>(null);

  const attempt = (work: () => Promise<unknown>, failure: string) => { setMessage(''); work().catch((e: unknown) => setMessage(e instanceof Error && e.name === 'Error' ? `${failure} ${e.message}` : failure)); };
  const take = (e: ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    e.target.value = '';
    if (!f) return;
    attempt(async () => { const c = await saves.import(await f.text()); await reload(); setMessage(`${c.character.name} foi trazido.`); }, 'Este arquivo não é um personagem de Ashenfall ou está danificado.');
  };

  return (
    <div className="slab title-settings characters">
      <h2>Personagens</h2>
      <ul>
        {list.map((c, i) => (
          <li key={c.id}>
            <Icon id={c.status === 'broken' || c.status === 'newer' ? 'lock' : c.look} />
            <div>
              <strong>{c.name}</strong>
              {c.level > 0 && <span>{classLabel(c.classId)}, nível {c.level}{c.ascension > 0 && `, ascensão ${c.ascension}`}. Tempo de jogo: {formatPlayTime(c.playMs)}. Salvo em {when.format(c.savedAt)}.</span>}
              {c.status === 'recoverable' && <span className="warn">O último salvamento está danificado. O jogo vai abrir a cópia anterior, de {when.format(c.savedAt)}.</span>}
              {c.status === 'broken' && <span className="warn">Nenhuma cópia deste personagem pôde ser lida.</span>}
              {c.status === 'newer' && <span className="warn">Salvo por uma versão mais nova do jogo. Atualize para continuar.</span>}
            </div>
            {asking === c.id ? (
              <div className="row-actions">
                <span>Apagar para sempre?</span>
                <button type="button" className="action" autoFocus onClick={() => attempt(async () => { await saves.remove(c.id); setAsking(null); await reload(); }, 'Não foi possível apagar.')}>Apagar</button>
                <button type="button" className="action" onClick={() => setAsking(null)}>Manter</button>
              </div>
            ) : (
              <div className="row-actions">
                {(c.status === 'ok' || c.status === 'recoverable') && (
                  <>
                    <button type="button" className="action primary" autoFocus={i === 0} onClick={() => attempt(() => play(c.id), 'Não foi possível abrir este personagem.')}>{c.status === 'ok' ? 'Jogar' : 'Abrir a cópia'}</button>
                    <button type="button" className="action" onClick={() => attempt(async () => { const f = await saves.export(c.id); if (f) download(f.name, f.text); }, 'Não foi possível exportar.')}>Exportar</button>
                  </>
                )}
                <button type="button" className="action" onClick={() => setAsking(c.id)}>Apagar</button>
              </div>
            )}
          </li>
        ))}
      </ul>
      {list.length === 0 && <p>Nenhum personagem salvo neste computador.</p>}
      <p className="help" aria-live="polite">{message || 'Exportar cria um arquivo para levar o personagem a outro computador.'}</p>
      <div className="form-actions">
        <button type="button" className="action" autoFocus={list.length === 0} onClick={onBack}>Voltar</button>
        <button type="button" className="action" onClick={() => file.current?.click()}>Importar arquivo</button>
        <input ref={file} type="file" accept=".json,application/json" hidden onChange={take} />
      </div>
    </div>
  );
}
