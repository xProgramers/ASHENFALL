import type { ChangeEvent, KeyboardEvent } from 'react';
import { useEffect, useRef, useState } from 'react';
import type { CharacterSummary } from '../../services/save';
import { isMap, MAPS } from '../../data/world/maps';
import { WEAPON_IDS } from '../../shared/types';
import { saves, useUi } from '../store';
import { menuKeyDown } from '../menuKeys';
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

/** Da cabeça à cintura, com a arma da mão; cadeado quando o personagem não abre. */
function Portrait({ c }: { c: CharacterSummary }) {
  if (c.level === 0) return <i className="retrato sem"><Icon id="lock" /></i>;
  return <i className="retrato" style={{ '--c': WEAPON_IDS.indexOf(c.look), '--l': c.gender === 'male' ? 0 : 1 }} />;
}

function Info({ c }: { c: CharacterSummary }) {
  return (
    <>
      <strong>{c.name}</strong>
      {c.level > 0 && <small>{classLabel(c.classId)}, nível {c.level}{c.ascension > 0 && `, ascensão ${c.ascension}`}{isMap(c.map) && `, em ${MAPS[c.map].name}`}</small>}
      {c.level > 0 && c.status === 'ok' && <small className="quando">{formatPlayTime(c.playMs)} de jogo, salvo em {when.format(c.savedAt)}</small>}
      {c.status === 'recoverable' && <small className="pior">O último salvamento está danificado. O jogo vai abrir a cópia anterior, de {when.format(c.savedAt)}.</small>}
      {c.status === 'broken' && <small className="pior">Nenhuma cópia deste personagem pôde ser lida.</small>}
      {c.status === 'newer' && <small className="pior">Salvo por uma versão mais nova do jogo. Atualize para continuar.</small>}
    </>
  );
}

export function Characters({ list, reload, onBack }: { list: CharacterSummary[]; reload(): Promise<void>; onBack(): void }) {
  const [picked, setPicked] = useState<string | null>(null);
  const [asking, setAsking] = useState(false);
  const [message, setMessage] = useState<{ text: string; bad: boolean } | null>(null);
  const file = useRef<HTMLInputElement>(null), box = useRef<HTMLElement>(null), asked = useRef(false);
  const chosen = list.find((c) => c.id === picked) ?? list[0];

  // Os botões da pergunta somem ao responder: o foco volta para a linha escolhida, ou para Voltar na lista vazia.
  useEffect(() => {
    if (asked.current && !asking) (box.current?.querySelector<HTMLElement>('.linha[aria-pressed="true"]') ?? box.current?.querySelector<HTMLElement>('.voltar'))?.focus();
    asked.current = asking;
  }, [asking]);

  const attempt = (work: () => Promise<unknown>, failure: string) => { setMessage(null); work().catch((e: unknown) => setMessage({ text: e instanceof Error && e.name === 'Error' ? `${failure} ${e.message}` : failure, bad: true })); };
  const take = (e: ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    e.target.value = '';
    if (!f) return;
    attempt(async () => { const c = await saves.import(await f.text()); await reload(); setPicked(c.id); setAsking(false); setMessage({ text: `${c.character.name} foi trazido.`, bad: false }); }, 'Este arquivo não é um personagem de Ashenfall ou está danificado.');
  };
  const onKeyDown = (e: KeyboardEvent<HTMLElement>) => {
    // O primeiro Esc só desiste de apagar.
    if (e.key === 'Escape' && asking) { e.stopPropagation(); setAsking(false); } else menuKeyDown(e);
  };

  return (
    <section ref={box} className="painel personagens" aria-label="Personagens" onKeyDown={onKeyDown}>
      <h2>Personagens</h2>
      {list.length === 0 ? <p className="recuo vazia">Nenhum personagem salvo neste computador.</p> : (
        <ul className="recuo">
          {list.map((c, i) => {
            const on = c === chosen;
            return (
              <li key={c.id} className={on ? 'aberta' : undefined}>
                <button type="button" className="linha" aria-pressed={on} autoFocus={i === 0 && c.status !== 'ok' && c.status !== 'recoverable'} onClick={() => { setPicked(c.id); setAsking(false); }}><Portrait c={c} /><span><Info c={c} /></span></button>
                {on && (asking ? (
                  <div className="acoes">
                    <span>Apagar para sempre?</span>
                    <button type="button" className="botao" onClick={() => attempt(async () => { await saves.remove(c.id); await reload(); setPicked(null); setAsking(false); }, 'Não foi possível apagar.')}>Apagar</button>
                    <button type="button" className="botao" autoFocus onClick={() => setAsking(false)}>Manter</button>
                  </div>
                ) : (
                  <div className="acoes">
                    {(c.status === 'ok' || c.status === 'recoverable') && (
                      <>
                        <button type="button" className="botao principal" autoFocus={i === 0 && picked === null} onClick={() => attempt(() => play(c.id), 'Não foi possível abrir este personagem.')}>{c.status === 'ok' ? 'Jogar' : 'Abrir a cópia'}</button>
                        <button type="button" className="botao" onClick={() => attempt(async () => { const f = await saves.export(c.id); if (f) download(f.name, f.text); }, 'Não foi possível exportar.')}>Exportar</button>
                      </>
                    )}
                    <button type="button" className="botao" onClick={() => { setMessage(null); setAsking(true); }}>Apagar</button>
                  </div>
                ))}
              </li>
            );
          })}
        </ul>
      )}
      <p className={message?.bad ? 'pior' : 'ajuda'} aria-live="polite">{message?.text ?? 'Exportar cria um arquivo para levar o personagem a outro computador.'}</p>
      <div className="acoes">
        <button type="button" className="botao voltar" autoFocus={list.length === 0} onClick={onBack}>Voltar</button>
        <button type="button" className="botao" onClick={() => file.current?.click()}>Importar arquivo</button>
        <input ref={file} type="file" accept=".json,application/json" hidden onChange={take} />
      </div>
    </section>
  );
}
