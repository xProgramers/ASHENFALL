import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { MARKER_KINDS, type MarkerKind } from '../../shared/types';
import { menuKeyDown } from '../menuKeys';
import { MARKER_NAME, Mini, PinIcon } from '../pecas';
import { beside, type Point, type Size } from './view';

export const MAX_POINTS = 60;
const MAX_NAME = 24;

/** Balão preso a um ponto da vista. Tab e setas dão a volta dentro dele; Esc fecha só o balão. */
function Balloon({ label, at, view, gap, onClose, children }: { label: string; at: Point; view: Size; gap: number; onClose(): void; children: ReactNode }) {
  const box = useRef<HTMLElement>(null), [own, setOwn] = useState<Size | null>(null);
  useLayoutEffect(() => { const b = box.current; if (b) setOwn((o) => (o?.w === b.offsetWidth && o.h === b.offsetHeight ? o : { w: b.offsetWidth, h: b.offsetHeight })); });
  useEffect(() => { box.current?.querySelector<HTMLElement>('input, button')?.focus({ preventScroll: true }); }, []);
  const close = useRef(onClose);
  useEffect(() => { close.current = onClose; });
  // O jogo escuta o Esc na janela e fecharia o mapa: aqui a tecla é pega antes, mesmo se o foco estiver fora do balão.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') { e.preventDefault(); e.stopImmediatePropagation(); close.current(); } };
    window.addEventListener('keydown', onKey, true);
    return () => window.removeEventListener('keydown', onKey, true);
  }, []);
  const spot = beside(at, own ?? { w: 0, h: 0 }, view, gap);
  return <section ref={box} className="dica balao" role="group" aria-label={label} style={{ left: spot.x, top: spot.y }} onKeyDown={(e) => { if (e.key === 'Tab' || e.key === 'ArrowUp' || e.key === 'ArrowDown') { menuKeyDown(e, true); e.stopPropagation(); } }}>{children}</section>;
}
type Place = { at: Point; view: Size; gap: number; onClose(): void };

function Signs({ kind, onPick }: { kind: MarkerKind; onPick(k: MarkerKind): void }) {
  return <div className="sinais" role="group" aria-label="Sinal">{MARKER_KINDS.map((k) => <button key={k} type="button" className="casa" aria-label={MARKER_NAME[k]} title={MARKER_NAME[k]} aria-pressed={k === kind} onClick={() => onPick(k)}><PinIcon id={k} /></button>)}</div>;
}
const NameField = ({ value, kind, onChange }: { value: string; kind: MarkerKind; onChange(v: string): void }) => <label>Nome do ponto<input type="text" value={value} maxLength={MAX_NAME} placeholder={MARKER_NAME[kind]} autoComplete="off" spellCheck={false} onChange={(e) => onChange(e.target.value)} /></label>;

/** Marcar um lugar novo. Nome vazio usa o do sinal. */
export function NewPoint({ kind, onKind, full, onMark, ...place }: Place & { kind: MarkerKind; onKind(k: MarkerKind): void; full: boolean; onMark(name: string, follow: boolean): void }) {
  const [name, setName] = useState('');
  if (full) return <Balloon label="Marcar ponto" {...place}><p>Você já tem {MAX_POINTS} pontos. Remova um para marcar outro.</p></Balloon>;
  const mark = (follow: boolean) => onMark(name.trim() || MARKER_NAME[kind], follow);
  return (
    <Balloon label="Marcar ponto" {...place}>
      <form onSubmit={(e) => { e.preventDefault(); mark(false); }}>
        <NameField value={name} kind={kind} onChange={setName} />
        <Signs kind={kind} onPick={onKind} />
        <div className="faz"><button type="submit" className="botao principal">Marcar</button><button type="button" className="botao" onClick={() => mark(true)}>Marcar e seguir</button></div>
      </form>
    </Balloon>
  );
}

/** Mudar um ponto: nome e sinal valem na hora. */
export function EditPoint({ name, kind, followed, onEdit, onFollow, onRemove, ...place }: Place & { name: string; kind: MarkerKind; followed: boolean; onEdit(name: string, kind: MarkerKind): void; onFollow(): void; onRemove(): void }) {
  // O campo guarda o que foi digitado: o jogo apara os espaços. Com o nome do próprio sinal, ele fica vazio e acompanha a troca.
  const [text, setText] = useState(name === MARKER_NAME[kind] ? '' : name);
  return (
    <Balloon label="Mudar ponto" {...place}>
      <form onSubmit={(e) => { e.preventDefault(); place.onClose(); }}>
        <NameField value={text} kind={kind} onChange={(v) => { setText(v); onEdit(v.trim() || MARKER_NAME[kind], kind); }} />
        <Signs kind={kind} onPick={(k) => onEdit(text.trim() || MARKER_NAME[k], k)} />
        <div className="faz"><Follow followed={followed} onFollow={onFollow} /><button type="button" className="botao" onClick={onRemove}><Mini id="tirar" />Remover</button></div>
      </form>
    </Balloon>
  );
}

/** Passagem, pessoa, missão ou marco: só dá para seguir. */
export function SpotCard({ title, note, followed, onFollow, ...place }: Place & { title: string; note?: string | undefined; followed: boolean; onFollow: (() => void) | null }) {
  return <Balloon label="Sinal do mapa" {...place}><h3>{title}</h3>{note && <p>{note}</p>}{onFollow && <div className="faz"><Follow followed={followed} onFollow={onFollow} /></div>}</Balloon>;
}

const Follow = ({ followed, onFollow }: { followed: boolean; onFollow(): void }) => <button type="button" className="botao" onClick={onFollow}><Mini id="seguir" />{followed ? 'Parar de seguir' : 'Seguir'}</button>;
