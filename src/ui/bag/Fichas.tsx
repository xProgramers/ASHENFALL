import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import type { SlotId, WeaponId } from '../../shared/types';
import type { HeroView, ItemView, StackView } from '../store';
import { useUi } from '../store';
import { ARMS, ItemCard, placeName, swaps } from '../ItemCard';
import { Mini } from '../pecas';
import { formatInt } from '../format';
import { isWeapon } from './regras';

const EDGE = 8;
/**
 * Lugar das fichas: à direita da mochila, fora do painel, para não cobrir nem o personagem nem as casas.
 * Começam na altura do painel, sobem se faltar espaço e, em último caso, ficam mais enxutas (`aperto` de 0 a 6).
 */
export function Lugar({ children }: { children: ReactNode }) {
  const box = useRef<HTMLDivElement>(null);
  const [tight, setTight] = useState(0);
  const [, resized] = useState(0);
  useEffect(() => { const f = () => { setTight(0); resized((n) => n + 1); }; window.addEventListener('resize', f); return () => window.removeEventListener('resize', f); }, []);
  useLayoutEffect(() => {
    const el = box.current, screen = el?.closest('.tela'), panel = screen?.querySelector('.painel');
    if (!el || !screen || !panel) return;
    const height = el.scrollHeight, room = innerHeight - EDGE * 2;
    if (height > room && tight < 6) { setTight(tight + 1); return; }
    el.style.top = `${Math.max(EDGE, Math.min(panel.getBoundingClientRect().top, innerHeight - EDGE - height)) - screen.getBoundingClientRect().top}px`;
  });
  return <div ref={box} className={`fichas aperto-${tight}`}>{children}</div>;
}

/** Peça da mochila ao lado do que ela trocaria. */
export function FichaDaMochila({ item, view, sure, onDismantle }: { item: ItemView; view: HeroView; sure: boolean; onDismantle(): void }) {
  const request = useUi((s) => s.request);
  const list = swaps(item), worn = list.flatMap((c) => { const now = view.gear[c.slot]; return now ? [{ slot: c.slot, now }] : []; });
  return (
    <>
      <ItemCard item={item} compare level={view.level}>
        <div className="faz">
          {list.map((c, n) => (
            <button key={c.slot} type="button" className={n === 0 ? 'botao principal miudinho' : 'botao miudinho'} disabled={item.locked} onClick={() => request({ type: 'equip', uid: item.uid, slot: c.slot })}>{n === 0 ? 'Vestir' : `Pôr no ${placeName(c.slot)}`}</button>
          ))}
          <button type="button" className="botao miudinho" onClick={onDismantle}>{sure ? 'Desmontar mesmo?' : 'Desmontar'} <span className="preco"><Mini id="moeda" />{formatInt(item.worth)}</span></button>
        </div>
      </ItemCard>
      {worn.length > 0 && <div className="vestidas">{worn.map(({ slot, now }) => <ItemCard key={slot} item={now} small heading={worn.length > 1 || list.length > 1 ? `Vestido agora no ${placeName(slot)}` : 'Vestido agora'} />)}</div>}
    </>
  );
}

/** Peça vestida: tirar ou, se for arma, escolher a tecla. */
export function FichaVestida({ item, slot, view }: { item: ItemView; slot: SlotId; view: HeroView }) {
  const request = useUi((s) => s.request);
  const full = view.bag.length >= view.bagSize, double = slot === 'ring1' || slot === 'ring2';
  return (
    <ItemCard item={item} heading={double ? `Vestido agora no ${placeName(slot)}` : 'Vestido agora'}>
      {isWeapon(slot) ? (
        <div className="faz teclas" role="group" aria-label="Tecla desta arma">
          <p>Levar para a luta na tecla</p>
          {([0, 1, 2] as const).map((k) => <button key={k} type="button" className="botao quadrado" aria-pressed={view.quick[k] === slot} aria-label={`Tecla ${k + 1}, agora com ${ARMS[view.quick[k]]}`} onClick={() => request({ type: 'quick', key: k, weapon: slot as WeaponId })}>{k + 1}</button>)}
        </div>
      ) : (
        <div className="faz">
          <button type="button" className="botao miudinho" disabled={full} onClick={() => request({ type: 'unequip', slot })}>Tirar</button>
          {full && <p className="pior">A mochila está cheia.</p>}
        </div>
      )}
    </ItemCard>
  );
}

export const FichaDaPilha = ({ stack }: { stack: StackView }) => (
  <article className="dica ficha common"><header><h3>{stack.name}</h3><p>Você tem {formatInt(stack.amount)}.</p></header><p>{stack.text}</p></article>
);
