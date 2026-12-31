import type { KeyboardEvent } from 'react';

const FOCUSABLE = 'button:not(:disabled), input:not(:disabled), [href], [tabindex="0"]';

/** Setas para cima e para baixo percorrem o menu. Com `trap`, o Tab não sai dele. */
export function menuKeyDown(e: KeyboardEvent<HTMLElement>, trap = false): void {
  const target = e.target as HTMLElement;
  const arrows = e.key === 'ArrowDown' || e.key === 'ArrowUp';
  if (!arrows && !(trap && e.key === 'Tab')) return;
  if (arrows && target instanceof HTMLInputElement && target.type === 'radio') return;
  const items = [...e.currentTarget.querySelectorAll<HTMLElement>(FOCUSABLE)];
  if (items.length === 0) return;
  const step = e.key === 'ArrowUp' || e.shiftKey ? -1 : 1;
  const at = items.indexOf(target);
  const next = at < 0 ? (step > 0 ? 0 : items.length - 1) : (at + step + items.length) % items.length;
  items[next]?.focus();
  e.preventDefault();
}
