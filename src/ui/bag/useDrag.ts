import { useEffect, useRef, useState, type PointerEvent, type RefObject } from 'react';
import type { ItemView } from '../store';
import type { Picked } from './regras';

export interface Drag { from: Picked; item: ItemView }
const START_PX = 6;

/** Arrastar uma peça. Só começa depois de 6 px, para um clique tremido continuar sendo clique. */
export function useDrag(drop: (d: Drag, on: Element | null) => void): { drag: Drag | null; ghost: RefObject<HTMLDivElement | null>; grab(e: PointerEvent, d: Drag): void } {
  const [drag, setDrag] = useState<Drag | null>(null);
  const ghost = useRef<HTMLDivElement>(null);
  const at = useRef({ x: 0, y: 0 });
  const active = useRef<AbortController | null>(null);
  const onDrop = useRef(drop);
  useEffect(() => { onDrop.current = drop; });
  const place = () => { if (ghost.current) ghost.current.style.transform = `translate(${at.current.x}px, ${at.current.y}px)`; };
  useEffect(place, [drag]);
  useEffect(() => () => active.current?.abort(), []);

  const grab = (e: PointerEvent, d: Drag) => {
    if (e.button !== 0) return;
    active.current?.abort();
    const stop = new AbortController(), opt = { signal: stop.signal }, { clientX: x0, clientY: y0 } = e;
    active.current = stop;
    let moving = false;
    const end = () => { stop.abort(); setDrag(null); };
    window.addEventListener('pointermove', (m) => {
      at.current = { x: m.clientX, y: m.clientY };
      if (!moving && Math.hypot(m.clientX - x0, m.clientY - y0) > START_PX) { moving = true; setDrag(d); }
      place();
    }, opt);
    window.addEventListener('pointerup', (u) => {
      end();
      if (!moving) return;
      // O clique que vem depois de soltar não é um clique de verdade.
      const mute = (c: MouseEvent) => { c.stopPropagation(); c.preventDefault(); };
      window.addEventListener('click', mute, { capture: true, once: true });
      window.setTimeout(() => window.removeEventListener('click', mute, true), 0);
      onDrop.current(d, document.elementFromPoint(u.clientX, u.clientY));
    }, opt);
    window.addEventListener('pointercancel', end, opt);
    window.addEventListener('blur', end, opt);
  };
  return { drag, ghost, grab };
}
