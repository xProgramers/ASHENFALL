import type { HTMLAttributes, ReactNode } from 'react';
import type { MarkerKind, RarityId } from '../shared/types';
import { useUi, type Panel } from './store';
import { menuKeyDown } from './menuKeys';
import { PanelHead } from './PanelHead';

/* Peças do tema em React. As classes e as regras de uso estão em theme.css e em docs/10-interface.md. */

type Span = Omit<HTMLAttributes<HTMLElement>, 'id' | 'children'>;
const cls = (...c: (string | false | undefined)[]) => c.filter(Boolean).join(' ');

/** Desenho de item, arma ou habilidade: 24 pontos, ou 16 com `small`. Só ilustra: o nome fica em quem o contém. */
export const Icon = ({ id, small, className, ...rest }: { id: string; small?: boolean } & Span) => <i className={cls('ico', small && 'p', className)} data-ico={id} aria-hidden="true" {...rest} />;

/** Desenho de um equipamento, na folha de `tools/itens/gera.py`. `big` é o da ficha. */
export const Piece = ({ art, big, small }: { art: number; big?: boolean; small?: boolean }) => <i className={cls('peca', big && 'g', small && 'p')} style={{ '--c': art % 20, '--l': Math.floor(art / 20) }} aria-hidden="true" />;

export type Glyph = 'sobe' | 'desce' | 'igual' | 'moeda' | 'fechar' | 'mais' | 'menos' | 'centro' | 'seguir' | 'tirar' | 'certo' | 'missao' | 'cadeado';
/** Desenho miúdo de 11 pontos, para acompanhar texto. */
export const Mini = ({ id, className, ...rest }: { id: Glyph } & Span) => <i className={cls('miudo', id, className)} aria-hidden="true" {...rest} />;

export type PinSign = 'jogador' | 'morador' | 'passagem' | 'missao' | 'marco' | 'marco-aceso' | 'destino' | MarkerKind;
export const PinIcon = ({ id, small, className, ...rest }: { id: PinSign; small?: boolean } & Span) => <i className={cls('pino', id, small && 'p', className)} aria-hidden="true" {...rest} />;

/** Forma da raridade: vale junto com a cor e a palavra, nunca só a cor. */
export const Gem = ({ rarity }: { rarity: RarityId }) => <i className={`joia ${rarity}`} aria-hidden="true" />;

export const MARKER_NAME: Record<MarkerKind, string> = { flag: 'Bandeira', treasure: 'Tesouro', danger: 'Perigo', herb: 'Erva', camp: 'Acampamento', star: 'Estrela' };

/** Tela de personagem: véu, abas e painel de madeira. `aside` flutua por cima, fora do painel. */
export function PanelScreen({ panel, titleId, className, aside, onKeyDown, children }: { panel: Panel; titleId: string; className: string; aside?: ReactNode; onKeyDown?: (e: React.KeyboardEvent<HTMLElement>) => void; children: ReactNode }) {
  const setPanel = useUi((s) => s.setPanel);
  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-labelledby={titleId} onKeyDown={onKeyDown ?? ((e) => menuKeyDown(e, true))}>
      <div className={cls('tela', className)}>
        <PanelHead current={panel} titleId={titleId} onClose={() => setPanel(null)} />
        <div className="painel">{children}</div>
        {aside}
      </div>
    </div>
  );
}
