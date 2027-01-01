import type { ReactNode } from 'react';
import type { SlotId, WeaponId } from '../shared/types';
import type { ItemView, StatChange } from './store';
import { Gem, Mini, Piece } from './pecas';

export const ARMS: Record<WeaponId, string> = { sword: 'Espada', dagger: 'Adagas', hammer: 'Martelo', spear: 'Lança', bow: 'Arco', crossbow: 'Besta', staff: 'Cajado', book: 'Livro' };
const PLACES: Partial<Record<SlotId, string>> = { helmet: 'Cabeça', chest: 'Peito', gloves: 'Mãos', pants: 'Pernas', boots: 'Pés', amulet: 'Pescoço', ring1: 'Anel 1', ring2: 'Anel 2' };
export const placeName = (id: SlotId): string => PLACES[id] ?? ARMS[id as WeaponId] ?? id;

/** Poder primeiro, depois o que melhora, depois o que piora. */
export const inOrder = (changes: StatChange[]): StatChange[] => { const rank = (c: StatChange) => (c.label === 'Poder' ? 0 : c.better ? 1 : 2); return [...changes].sort((a, b) => rank(a) - rank(b)); };
/** Trocas possíveis, a melhor na frente: num anel, os dois dedos. */
export const swaps = (item: ItemView): ItemView['compare'] => [...item.compare].sort((a, b) => b.gain - a.gain);

/** Ficha de uma peça. `heading` diz de onde ela é ("Vestido agora"); com `compare`, mostra o que muda em cada troca. */
export function ItemCard({ item, heading, compare = false, level, small = false, children }: { item: ItemView; heading?: string; compare?: boolean; /** Nível de quem veste, para explicar a peça alta demais. */ level?: number; small?: boolean; children?: ReactNode }) {
  const list = compare ? swaps(item) : [];
  return (
    <article className={`dica ficha ${item.rarity}${small ? ' menor' : ''}`}>
      <header>
        <span className="vitrine"><Piece art={item.art} big /></span>
        {heading && <p className="sub">{heading}</p>}
        <h3>{item.name}</h3>
        <p><Gem rarity={item.rarity} />{item.rarityName}, nível {item.level}</p>
        {!item.name.startsWith(item.base) && <p className="base-dela">{item.base}</p>}
      </header>
      {item.locked && <p className="pior">Precisa do nível {item.level}.{level !== undefined && ` Você está no ${level}.`}</p>}
      {item.capped !== null && <p className="sub">Vale como nível {item.capped} até você alcançar o dela.</p>}
      <p className="principal-valor">{item.main}</p>
      {item.lines.length > 0 && <ul>{item.lines.map((l) => <li key={l}>{l}</li>)}</ul>}
      {item.unique && <p className="unico">{item.unique}</p>}
      {list.map((c, n) => (
        <section key={c.slot} className={n > 0 ? 'dif outra' : 'dif'}>
          <h4>{list.length > 1 ? c.against ? `${n === 0 ? 'Melhor troca: no' : 'No'} lugar do ${placeName(c.slot)}` : `${n === 0 ? 'Melhor troca: no' : 'No'} ${placeName(c.slot)}, que está vazio` : c.against ? 'Trocando pelo que você veste' : 'Você não veste nada aqui.'}</h4>
          {c.changes.length === 0 ? <p>Nada muda.</p> : (
            <dl>{inOrder(c.changes).map((d) => <div key={d.label}><Mini id={d.better ? 'sobe' : 'desce'} /><dt>{d.label}</dt><dd className={d.better ? 'melhor' : 'pior'}>{d.text}</dd></div>)}</dl>
          )}
          {n > 0 && c.changes.length > 1 && <p className="resto">E mais {c.changes.length - 1} {c.changes.length === 2 ? 'diferença' : 'diferenças'}.</p>}
        </section>
      ))}
      {children}
    </article>
  );
}
