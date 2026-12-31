const WAY: Partial<Record<string, [number, number]>> = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };

/** Setas levam o foco ao botão mais próximo naquela direção: casas da mochila, do personagem e botões da ficha. */
export function moveFocus(root: HTMLElement, key: string): boolean {
  const way = WAY[key];
  if (!way) return false;
  const [dx, dy] = way, here = document.activeElement, all = [...root.querySelectorAll<HTMLElement>('button:not(:disabled)')];
  if (!(here instanceof HTMLButtonElement) || !root.contains(here)) { (root.querySelector<HTMLElement>('.cells button.cell') ?? all[0])?.focus(); return true; }
  const a = here.getBoundingClientRect();
  let to: HTMLElement | null = null, least = Infinity;
  for (const el of all) {
    if (el === here) continue;
    const b = el.getBoundingClientRect(), cx = b.x + b.width / 2 - a.x - a.width / 2, cy = b.y + b.height / 2 - a.y - a.height / 2;
    const ahead = dx ? cx * dx - (a.width + b.width) / 2 : cy * dy - (a.height + b.height) / 2;
    if (ahead < -4) continue;
    const aside = Math.max(0, dx ? Math.abs(cy) - (a.height + b.height) / 2 : Math.abs(cx) - (a.width + b.width) / 2);
    const score = ahead + aside * 3 + Math.abs(dx ? cy : cx) * 0.1;
    if (score < least) { least = score; to = el; }
  }
  to?.focus();
  return true;
}
