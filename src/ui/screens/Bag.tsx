import { useCallback, useEffect, useRef, useState, type CSSProperties, type KeyboardEvent, type MouseEvent, type ReactNode } from 'react';
import type { SlotId } from '../../shared/types';
import { RARITY_COLOR } from '../../shared/rarity';
import type { ItemView } from '../store';
import { useUi } from '../store';
import { Gem, Icon, Mini, PanelScreen } from '../pecas';
import { placeName, swaps } from '../ItemCard';
import { formatInt } from '../format';
import { menuKeyDown } from '../menuKeys';
import { Boneco } from '../bag/Boneco';
import { FichaDaMochila, FichaDaPilha, FichaVestida, Lugar } from '../bag/Fichas';
import { exists, FILTERS, isWeapon, junkOf, listed, same, SORTS, upgrade, type Filter, type Picked, type Sort } from '../bag/regras';
import { moveFocus } from '../bag/teclado';
import { useDrag } from '../bag/useDrag';

/** A ficha espera o cursor parar para abrir; ao sair, demora um pouco a fechar, para dar tempo de chegar até ela. */
const OPEN_MS = 80, CLOSE_MS = 140;
/** Pilhas que cabem numa linha. A partir daí são duas, e a grade cede altura. */
const STACKS_PER_ROW = 9;

export function BagScreen() {
  const view = useUi((s) => s.heroView);
  const request = useUi((s) => s.request);
  const [filter, setFilter] = useState<Filter>('all');
  const [sort, setSort] = useState<Sort>('recent');
  /** Fixada com um clique: fica aberta depois que o cursor sai. */
  const [pin, setPin] = useState<Picked | null>(null);
  const [over, setOver] = useState<Picked | null>(null);
  const [asking, setAsking] = useState<number | 'junk' | null>(null);
  const root = useRef<HTMLDivElement>(null);
  const timer = useRef(0);
  /** Casa para onde o foco volta depois de um pedido feito pelo teclado. */
  const back = useRef<number | null>(null);

  const { drag, ghost, grab } = useDrag((d, on) => {
    if (d.from.from === 'bag') {
      const slot = on?.closest<HTMLElement>('[data-casa]')?.dataset.casa;
      if (d.item.compare.some((c) => c.slot === slot)) request({ type: 'equip', uid: d.item.uid, slot: slot as SlotId });
    } else if (d.from.from === 'gear' && on?.closest('.bolsa')) takeOff(d.from.slot);
  });

  const aim = useCallback((p: Picked | null, wait: number) => {
    clearTimeout(timer.current);
    if (wait > 0) timer.current = window.setTimeout(() => setOver(p), wait); else setOver(p);
  }, []);
  useEffect(() => () => clearTimeout(timer.current), []);
  useEffect(() => { root.current?.focus({ preventScroll: true }); }, []);
  // Vestir ou desmontar tira da tela o botão em foco: sem isto o teclado ficaria sem lugar.
  useEffect(() => {
    const el = root.current, at = back.current;
    back.current = null;
    if (!el || (at === null && el.closest('.overlay')?.contains(document.activeElement))) return;
    const cells = el.querySelectorAll<HTMLElement>('.cells button.cell');
    ((at === null ? null : cells[Math.min(at, cells.length - 1)]) ?? el).focus({ preventScroll: true });
  }, [view]);
  if (!view) return null;

  const items = listed(view.bag, filter, sort), junk = junkOf(view.bag);
  const shown = drag ? drag.from : exists(over, view) ? over : exists(pin, view) ? pin : null;
  const lookedAt = shown?.from === 'bag' ? view.bag.find((i) => i.uid === shown.uid) : undefined;
  const targets = lookedAt?.compare.map((c) => c.slot) ?? [];
  const full = view.bag.length >= view.bagSize;

  const fix = (p: Picked) => { setPin(p); setAsking(null); };
  const wear = (i: ItemView) => { const to = swaps(i)[0]?.slot; if (i.locked) fix({ from: 'bag', uid: i.uid }); request({ type: 'equip', uid: i.uid, ...(to && { slot: to }) }); };
  const takeOff = (slot: SlotId) => {
    // Sem lugar na mochila a peça fica, e a ficha dela diz por quê.
    if (full || isWeapon(slot)) { fix({ from: 'gear', slot }); aim(null, 0); }
    if (!isWeapon(slot)) request({ type: 'unequip', slot });
  };
  const dismantle = (i: ItemView) => {
    if (asking !== i.uid) { setAsking(i.uid); return; }
    setAsking(null);
    request({ type: 'dismantle', uids: [i.uid] });
  };
  const byKeyboard = () => { const at = [...(root.current?.querySelectorAll('.cells button.cell') ?? [])].indexOf(document.activeElement as Element); back.current = Math.max(0, at); };

  /** O que toda casa com algo dentro faz. `act` é a ação de clique duplo, botão direito e segundo Enter. */
  const touch = (p: Picked, act?: () => void) => ({
    onPointerEnter: () => { if (!drag) aim(p, over ? 0 : OPEN_MS); },
    onPointerLeave: () => { if (!drag) aim(null, CLOSE_MS); },
    onFocus: (e: React.FocusEvent<HTMLElement>) => { if (e.currentTarget.matches(':focus-visible')) { if (!same(p, over)) setAsking(null); aim(p, 0); } },
    onBlur: (e: React.FocusEvent<HTMLElement>) => { if (!e.relatedTarget?.closest('.fichas')) aim(null, CLOSE_MS); },
    onClick: (e: MouseEvent) => {
      if (e.detail === 0 && act && same(p, pin)) { byKeyboard(); act(); return; }
      if (!same(p, pin)) fix(p);
    },
    onDoubleClick: act,
    onContextMenu: (e: MouseEvent) => { e.preventDefault(); act?.(); },
  });

  const onKeyDown = (e: KeyboardEvent<HTMLElement>) => {
    const box = e.currentTarget;
    if (e.repeat && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); return; }
    if (e.key === 'Delete' && lookedAt) { e.preventDefault(); if (e.repeat) return; if (asking === lookedAt.uid) byKeyboard(); dismantle(lookedAt); return; }
    const key = ['1', '2', '3'].indexOf(e.key);
    if (key >= 0 && !e.repeat && shown?.from === 'gear' && isWeapon(shown.slot)) { request({ type: 'quick', key: key as 0 | 1 | 2, weapon: shown.slot as (typeof view.quick)[number] }); return; }
    if (moveFocus(box, e.key)) { e.preventDefault(); return; }
    menuKeyDown(e, true);
  };

  const place = (slot: SlotId) => {
    const item = view.gear[slot], key = (view.quick as readonly string[]).indexOf(slot), target = drag?.from.from === 'bag' && targets.includes(slot);
    const lit = target ? ' alvo' : !drag && (targets.includes(slot) || (shown?.from === 'gear' && shown.slot === slot)) ? ' acesa' : '';
    if (!item) return <span key={slot} className={`casa vazia${lit}`} data-casa={slot} role="img" aria-label={`${placeName(slot)}: vazio`}><Icon id={slot.startsWith('ring') ? 'ring' : slot} />{key >= 0 && <kbd>{key + 1}</kbd>}</span>;
    const p: Picked = { from: 'gear', slot };
    return (
      <button key={slot} type="button" className={`casa item ${item.rarity}${lit}`} data-casa={slot} aria-label={`${placeName(slot)}: ${item.name}, ${item.rarityName}, nível ${item.level}${key >= 0 ? `, tecla ${key + 1}` : ''}`}
        {...touch(p, isWeapon(slot) ? undefined : () => takeOff(slot))} onPointerDown={(e) => { if (!isWeapon(slot)) grab(e, { from: p, item }); }}>
        <Icon id={item.icon} /><b>{item.level}</b><Gem rarity={item.rarity} />{key >= 0 && <kbd>{key + 1}</kbd>}
      </button>
    );
  };

  const stack = shown?.from === 'stack' ? view.stacks.find((s) => s.id === shown.id) : undefined;
  const worn = shown?.from === 'gear' ? view.gear[shown.slot] : undefined;
  const cards = (
    <aside className="ao-lado" aria-live="polite" onPointerEnter={() => clearTimeout(timer.current)} onPointerLeave={() => aim(null, CLOSE_MS)} onBlur={(e) => { if (!e.relatedTarget?.closest('.fichas')) aim(null, CLOSE_MS); }}>
      {shown && <Lugar key={JSON.stringify(shown)}>
        {lookedAt && <FichaDaMochila item={lookedAt} view={view} sure={asking === lookedAt.uid} onDismantle={() => dismantle(lookedAt)} />}
        {worn && shown.from === 'gear' && <FichaVestida item={worn} slot={shown.slot} view={view} />}
        {stack && <FichaDaPilha stack={stack} />}
      </Lugar>}
      {!shown && view.bag.length > 0 && <Lugar><div className="dica como"><p>Passe o cursor sobre um item para comparar com o que você veste.</p><p className="sub">Clique duplo ou botão direito veste. Também dá para arrastar até a casa.</p></div></Lugar>}
    </aside>
  );

  return (
    <PanelScreen panel="bag" titleId="bag-title" className={drag ? 'mochila arrastando' : 'mochila'} onKeyDown={onKeyDown} aside={<>{cards}{drag && <div ref={ghost} className={`solta ${drag.item.rarity}`} aria-hidden="true"><span className="casa item"><Icon id={drag.item.icon} /></span></div>}</>}>
      <div ref={root} tabIndex={-1} className="colunas">
        <Boneco view={view} place={place} />
        <section className={drag?.from.from === 'gear' ? 'bolsa recebe' : 'bolsa'} aria-label="Mochila">
          <div className="faixa">
            <div className="opcoes" role="group" aria-label="Mostrar">{FILTERS.map((f) => <button key={f.id} type="button" className="botao" aria-pressed={filter === f.id} onClick={() => setFilter(f.id)}>{f.label}</button>)}</div>
            <span className={full ? 'pior' : 'sub'}>{view.bag.length} de {view.bagSize}</span>
          </div>
          <div className="faixa">
            <span className="sub">Ordenar por</span>
            <div className="opcoes" role="group" aria-label="Ordenar">{SORTS.map((o) => <button key={o.id} type="button" className="botao" aria-pressed={sort === o.id} onClick={() => setSort(o.id)}>{o.label}</button>)}</div>
          </div>
          <div className={view.stacks.length > STACKS_PER_ROW ? 'grade baixa' : 'grade'}>
            <div className="cells">
              {items.map((i) => {
                const p: Picked = { from: 'bag', uid: i.uid };
                return (
                  <button key={i.uid} type="button" className={`casa cell item ${i.rarity}${i.locked ? ' presa' : ''}${drag && same(drag.from, p) ? ' levada' : ''}`} aria-pressed={same(pin, p)}
                    aria-label={`${i.name}, ${i.rarityName}, nível ${i.level}${upgrade(i) ? ', melhor que o atual' : i.locked ? ', nível alto demais' : ''}`}
                    {...touch(p, () => wear(i))} onPointerDown={(e) => { if (!i.locked) grab(e, { from: p, item: i }); }}>
                    <Icon id={i.icon} /><b>{i.level}</b><Gem rarity={i.rarity} />{i.locked ? <Mini id="cadeado" /> : upgrade(i) && <Mini id="sobe" />}
                  </button>
                );
              })}
              {filter === 'all' && Array.from({ length: Math.max(0, view.bagSize - items.length) }, (_, n) => <i key={n} className="casa cell" />)}
            </div>
            {view.bag.length === 0 && filter === 'all' ? <p className="aviso recuo">A mochila está vazia. Inimigos derrotados deixam cair equipamentos, poções e materiais.</p> : items.length === 0 && <p className="aviso recuo">Nada deste tipo na mochila.</p>}
          </div>
          <div className="pilhas">
            {view.stacks.map((s) => <button key={s.id} type="button" className="casa" aria-label={`${s.name}: ${s.amount}`} {...touch({ from: 'stack', id: s.id })}><Icon id={s.icon} small /><b>{formatInt(s.amount)}</b></button>)}
          </div>
          <div className="faixa fim">
            {asking === 'junk' && junk.length > 0 ? (
              <div className="pergunta">
                <p>Desmontar {junk.length} {junk.length === 1 ? 'item' : 'itens'} por {formatInt(junk.reduce((n, i) => n + i.worth, 0))} moedas?</p>
                <button type="button" className="botao miudinho" autoFocus onClick={() => { request({ type: 'dismantle', uids: junk.map((i) => i.uid) }); setAsking(null); }}>Desmontar</button>
                <button type="button" className="botao miudinho" onClick={() => setAsking(null)}>Manter</button>
              </div>
            ) : <button type="button" className="botao miudinho" disabled={junk.length === 0} onClick={() => { setPin(null); setAsking('junk'); }}>Desmontar comuns e incomuns que não melhoram ({junk.length})</button>}
            <span className="moedas"><Mini id="moeda" /><span className="sr-only">Moedas: </span>{formatInt(view.coins)}</span>
          </div>
        </section>
      </div>
    </PanelScreen>
  );
}

/* Ficha antiga: só a loja (Talk.tsx) ainda usa. Sai quando a loja passar para ItemCard. */
export const tint = (i: ItemView): CSSProperties => ({ '--rarity': RARITY_COLOR[i.rarity] });
export function ItemDetail({ item, children }: { item: ItemView | undefined; children?: ReactNode }) {
  if (!item) return null;
  return (
    <article style={tint(item)}>
      <h3>{item.name}</h3>
      <p className="kind">{item.rarityName}, nível {item.level}{item.name.startsWith(item.base) ? '' : `. ${item.base}`}</p>
      {item.locked && <p className="warn">Só pode ser vestido a partir do nível {item.level}.</p>}
      {item.capped !== null && <p className="kind">Vale como nível {item.capped} até você alcançar o dela.</p>}
      <p className="main-stat">{item.main}</p>
      {item.lines.length > 0 && <ul>{item.lines.map((l) => <li key={l}>{l}</li>)}</ul>}
      {item.unique && <p className="unique">{item.unique}</p>}
      {item.compare.map((c) => (
        <div key={c.slot} className="compare">
          <h4>{c.against ? `No lugar de ${c.against}` : `${placeName(c.slot)}: lugar vazio`}</h4>
          {c.changes.length === 0 ? <p>Nenhuma diferença.</p> : (
            <dl>{c.changes.map((d) => <div key={d.label} className={d.better ? 'up' : 'down'}><dt>{d.label}</dt><dd>{d.text}</dd></div>)}</dl>
          )}
        </div>
      ))}
      {children}
    </article>
  );
}
