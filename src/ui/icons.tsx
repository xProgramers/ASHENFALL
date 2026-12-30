import type { ReactElement, SVGProps } from 'react';

/**
 * Ícones próprios, em grade de 24, preenchidos com currentColor.
 * Formas cheias com cortes retos, para continuarem legíveis a 20 px sobre o cenário.
 */
const glyphs: Record<string, ReactElement> = {
  sword: (
    <path d="M21.5 2.5 17 3.4 8.6 11.8l3.6 3.6L20.6 7zM7.2 11.2 5.6 12.8l2.1 2.1-4.4 4.4-.9.2-.4 1.9.6.6 1.9-.4.2-.9 4.4-4.4 2.1 2.1 1.6-1.6z" />
  ),
  thrust: (
    <>
      <path d="M23.4 12 19 9.9H8.2v4.2H19zM5.3 6.6h2v10.8h-2zM.8 10.9h3.7v2.2H.8z" />
      <path d="M9.5 5h6.5l2.4 1.7H9.5zM9.5 19h6.5l2.4-1.7H9.5z" opacity=".55" />
    </>
  ),
  bolt: (
    <>
      <path d="M15.6 5.2a5.6 5.6 0 1 1-3.4 9.9L2 21.6l6.6-9.5A5.6 5.6 0 0 1 15.6 5.2zm3.3 3.1a4 4 0 0 0-3.3-1.2v1.4a2.7 2.7 0 0 1 2.2.8z" fillRule="evenodd" />
      <path d="M2.6 13.4 7 9.2 4.8 14zM10.4 20.6l4.2-3.4-4.8 1.4z" opacity=".55" />
    </>
  ),
  shield: <path d="M12 1.8 20.4 4.6v6.8c0 5-3.4 8.6-8.4 10.8-5-2.2-8.4-5.8-8.4-10.8V4.6zm0 3L6.4 6.7v4.7c0 3.3 2 5.8 5.6 7.7z" fillRule="evenodd" />,
  counter: (
    <>
      <path d="M10 4.2 17 6.5v5.6c0 4.1-2.7 7.1-7 9-4.3-1.9-7-4.9-7-9V6.5z" />
      <path d="M17.2 1.2 18.5 4.5 21.9 3.3 20.3 6.5 23.4 8.2 19.9 8.9 19.6 9.9 18.6 5.9 15.4 3.7z" />
    </>
  ),
  stun: (
    <>
      <path d="m12 7.6 1.7 3.7 4 .5-3 2.700.8 4-3.5-2-3.5 2 .8-4-3-2.7 4-.5z" />
      <path d="M12 2.2c5.6 0 10 1.9 10 4.5 0 1.3-1.1 2.4-2.9 3.2l-.7-1.7c.9-.5 1.5-1 1.5-1.5 0-1.3-3.3-2.5-7.9-2.5S4.1 5.4 4.1 6.7c0 .5.6 1 1.5 1.5l-.7 1.7C3.1 9.1 2 8 2 6.7c0-2.6 4.4-4.5 10-4.5z" opacity=".6" />
    </>
  ),
  lock: <path d="M12 2.2a5 5 0 0 1 5 5v2.6h2.2v11.4H4.8V9.8H7V7.2a5 5 0 0 1 5-5zm0 2.4a2.6 2.6 0 0 0-2.6 2.6v2.6h5.2V7.2A2.6 2.6 0 0 0 12 4.6zM10.9 13.6v4h2.2v-4z" fillRule="evenodd" />,
  coin: <path d="M12.3 2.4c5.4 0 9.3 4.2 9.3 9.5s-4 9.7-9.5 9.7c-5.3 0-9.7-4-9.7-9.5 0-5.6 4.3-9.7 9.9-9.7zM12 6.2 7.6 12l4.4 5.8 4.4-5.8z" fillRule="evenodd" />,
  dagger: <path d="M20.8 3.2 15.4 5l-5 5 3.6 3.6 5-5zM8.8 9.8l-1.5 1.5 1.7 1.7-5.4 5.4 2 2L11 15l1.7 1.7 1.5-1.5z" />,
  bow: <path d="M5 2.5c8.800.4 15.7 7.3 16.5 16.5l-1.700.2C18 13.2 16.2 10.6 14 8.7l-7.7 7.700.4 2.3L3.4 22l-.7-2.7L0 18.6l3.3-3.3 2.300.4L13.3 8C11 6.2 8.4 5 4.8 4.2z" />,
  staff: <path d="M17 1.8 22.2 7 17 12.2 15.6 10.8 4.4 22 2 19.6 13.2 8.4 11.8 7zm0 3.2-2 2 2 2 2-2z" fillRule="evenodd" />,
  poison: <path d="M12 1.8c3.8 4.8 6.8 8.5 6.8 12.7A6.7 6.7 0 0 1 12 21.4a6.7 6.7 0 0 1-6.8-6.9c0-4.2 3-7.9 6.8-12.7zM9.4 12.4a1.7 1.7 0 1 0 0 3.4 1.7 1.7 0 0 0 0-3.4zm4.7 2.6a1.3 1.3 0 1 0 0 2.6 1.3 1.3 0 0 0 0-2.6z" fillRule="evenodd" />,
  turnLeft: <path d="M9.5 4.5 3 10l6.5 5.5V12c4.5 0 7.3 1.3 9.5 5.500.2-6-3.2-9.5-9.5-9.5z" />,
  turnRight: <path d="M14.5 4.5 21 10l-6.5 5.5V12c-4.5 0-7.3 1.3-9.5 5.5-.2-6 3.2-9.5 9.5-9.5z" />,
};

/** Losango partido: usado quando o jogo pede um ícone que ainda não existe. */
const fallback = <path d="M11.2 2.5v7.3L8.9 12l2.3 2.2v7.3L2.5 12zM12.8 2.5 21.5 12l-8.7 9.5v-7.9L11.2 12l1.6-1.6z" />;

export const hasIcon = (id: string): boolean => Object.hasOwn(glyphs, id);

export function Icon({ id, ...rest }: { id: string } & Omit<SVGProps<SVGSVGElement>, 'id'>) {
  return (
    <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false" {...rest}>
      {hasIcon(id) ? glyphs[id] : fallback}
    </svg>
  );
}
