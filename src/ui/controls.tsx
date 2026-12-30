import type { ReactNode } from 'react';

export const Key = ({ children }: { children: ReactNode }) => <kbd>{children}</kbd>;

export const moveKeys = <><Key>W</Key><Key>A</Key><Key>S</Key><Key>D</Key></>;

/** Mouse com o botão indicado aceso. */
export function Mouse({ button }: { button: 'left' | 'right' }) {
  return (
    <svg className="mouse" viewBox="0 0 18 24" role="img" aria-label={button === 'left' ? 'Botão esquerdo do mouse' : 'Botão direito do mouse'}>
      <rect x="1" y="1" width="16" height="22" rx="8" fill="none" stroke="currentColor" strokeWidth="1.600" />
      <path d={button === 'left' ? 'M8.200 2v8H2V9a7 7 0 0 1 6.200-7z' : 'M9.800 2v8H16V9a7 7 0 0 0-6.200-7z'} fill="currentColor" />
    </svg>
  );
}
