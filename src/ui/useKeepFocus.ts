import { useEffect, type RefObject } from 'react';

/** Quando o botão em foco some ou se desliga, o foco vai para o primeiro lugar que existir, e as setas continuam valendo. */
export function useKeepFocus(area: RefObject<HTMLElement | null>, ...places: string[]): void {
  useEffect(() => {
    const now = document.activeElement;
    if (now && now !== document.body && !now.matches(':disabled')) return;
    for (const p of places) {
      const to = area.current?.querySelector<HTMLElement>(p);
      if (to) { to.focus(); return; }
    }
  });
}
