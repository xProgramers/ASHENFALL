import type { CSSProperties } from 'react';
import { useState } from 'react';
import type { ItemKind, SlotId, WeaponId } from '../../shared/types';
import { RARITIES, WEAPON_IDS } from '../../shared/types';
import { RARITY_COLOR } from '../../shared/rarity';
import type { ItemView, StackView } from '../store';
import { useUi } from '../store';
import { Icon } from '../icons';
import { PanelHead } from '../PanelHead';
import { formatInt } from '../format';
import { menuKeyDown } from '../menuKeys';

const ARMS: Record<WeaponId, string> = { sword: 'Espada', dagger: 'Adagas', hammer: 'Martelo', spear: 'Lança', bow: 'Arco', crossbow: 'Besta', staff: 'Cajado', book: 'Livro' };
const SLOT: { id: SlotId; label: string; icon: string }[] = [
  { id: 'helmet', label: 'Cabeça', icon: 'helmet' }, { id: 'chest', label: 'Peito', icon: 'chest' }, { id: 'gloves', label: 'Mãos', icon: 'gloves' },
  { id: 'pants', label: 'Pernas', icon: 'pants' }, { id: 'boots', label: 'Pés', icon: 'boots' }, { id: 'amulet', label: 'Pescoço', icon: 'amulet' },
  { id: 'ring1', label: 'Anel 1', icon: 'ring' }, { id: 'ring2', label: 'Anel 2', icon: 'ring' },
];
const slotName = (id: SlotId) => SLOT.find((s) => s.id === id)?.label ?? ARMS[id as WeaponId] ?? id;
const WEAPONS: readonly string[] = WEAPON_IDS, JEWELS: readonly ItemKind[] = ['ring', 'amulet'];
type Filter = 'all' | 'weapon' | 'armor' | 'jewel';
const FILTERS: { id: Filter; label: string }[] = [{ id: 'all', label: 'Tudo' }, { id: 'weapon', label: 'Armas' }, { id: 'armor', label: 'Armaduras' }, { id: 'jewel', label: 'Joias' }];
type Sort = 'recent' | 'rarity' | 'level' | 'gain';
const SORTS: { id: Sort; label: string }[] = [{ id: 'recent', label: 'Recentes' }, { id: 'gain', label: 'Melhores' }, { id: 'rarity', label: 'Raridade' }, { id: 'level', label: 'Nível' }];

const GAIN = 0.002;
const best = (i: ItemView) => Math.max(...i.compare.map((c) => c.gain), -Infinity);
const upgrade = (i: ItemView) => !i.locked && best(i) > GAIN;
const fits = (i: ItemView, f: Filter) => f === 'all' || f === (WEAPONS.includes(i.kind) ? 'weapon' : JEWELS.includes(i.kind) ? 'jewel' : 'armor');
const rank = (i: ItemView) => RARITIES.indexOf(i.rarity);
export const tint = (i: ItemView): CSSProperties => ({ '--rarity': RARITY_COLOR[i.rarity] });

type Picked = { from: 'bag'; uid: number } | { from: 'gear'; slot: SlotId } | { from: 'stack'; id: string };

export function BagScreen() {
  const view = useUi((s) => s.heroView);
  const request = useUi((s) => s.request);
  const [filter, setFilter] = useState<Filter>('all');
  const [sort, setSort] = useState<Sort>('recent');
  const [picked, setPicked] = useState<Picked | null>(null);
  const [over, setOver] = useState<Picked | null>(null);
  const [asking, setAsking] = useState<number | 'junk' | null>(null);
  if (!view) return null;

  const order = (a: ItemView, b: ItemView) => (sort === 'gain' ? best(b) - best(a) : sort === 'rarity' ? rank(b) - rank(a) || b.level - a.level : sort === 'level' ? b.level - a.level || rank(b) - rank(a) : b.uid - a.uid);
  const items = view.bag.filter((i) => fits(i, filter)).sort(order);
  const junk = view.bag.filter((i) => rank(i) <= 1 && !i.locked && !upgrade(i));
  const exists = (p: Picked | null) => p !== null && (p.from === 'bag' ? view.bag.some((i) => i.uid === p.uid) : p.from === 'gear' ? !!view.gear[p.slot] : view.stacks.some((s) => s.id === p.id));
  const shown = exists(over) ? over : exists(picked) ? picked : null;
  const choose = (p: Picked) => { setPicked(p); setAsking(null); };
  const hover = (p: Picked) => ({ onPointerEnter: () => setOver(p), onPointerLeave: () => setOver(null), onFocus: () => setPicked(p) });

  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-labelledby="bag-title" onKeyDown={(e) => menuKeyDown(e, true)}>
      <div className="slab panel bag-screen">
        <PanelHead current="bag" titleId="bag-title" />

        <section className="worn" aria-label="Equipamento">
          <div className="arms">
            {WEAPON_IDS.map((id) => {
              const item = view.gear[id], key = view.quick.indexOf(id);
              return (
                <button key={id} type="button" className="arm" style={item && tint(item)} disabled={!item} aria-pressed={shown?.from === 'gear' && shown.slot === id} aria-label={`${ARMS[id]}: ${item?.name ?? 'vazio'}${key >= 0 ? `, tecla ${key + 1}` : ''}`} {...hover({ from: 'gear', slot: id })} onClick={() => choose({ from: 'gear', slot: id })}>
                  <Icon id={id} /><small>{ARMS[id]}</small>{key >= 0 && <kbd>{key + 1}</kbd>}
                </button>
              );
            })}
          </div>
          {SLOT.map((s) => {
            const item = view.gear[s.id];
            return (
              <button key={s.id} type="button" className={item ? 'gear' : 'gear empty'} style={item && tint(item)} disabled={!item} {...hover({ from: 'gear', slot: s.id })} onClick={() => choose({ from: 'gear', slot: s.id })}
                onDoubleClick={() => request({ type: 'unequip', slot: s.id })}>
                <Icon id={item?.icon ?? s.icon} />
                <span><small>{s.label}</small>{item?.name ?? 'Vazio'}</span>
              </button>
            );
          })}
        </section>

        <section className="bag" aria-label="Mochila">
          <div className="bag-tools">
            <div role="group" aria-label="Mostrar">{FILTERS.map((f) => <button key={f.id} type="button" className="chip" aria-pressed={filter === f.id} onClick={() => setFilter(f.id)}>{f.label}</button>)}</div>
            <div role="group" aria-label="Ordenar">{SORTS.map((o) => <button key={o.id} type="button" className="chip" aria-pressed={sort === o.id} onClick={() => setSort(o.id)}>{o.label}</button>)}</div>
          </div>
          <div className="cells">
            {items.map((i) => (
              <button key={i.uid} type="button" className={`cell${i.locked ? ' locked' : ''}`} style={tint(i)} aria-pressed={picked?.from === 'bag' && picked.uid === i.uid}
                aria-label={`${i.name}, ${i.rarityName}, nível ${i.level}${upgrade(i) ? ', melhor que o atual' : ''}`} {...hover({ from: 'bag', uid: i.uid })}
                onClick={() => choose({ from: 'bag', uid: i.uid })} onDoubleClick={() => request({ type: 'equip', uid: i.uid })}>
                <Icon id={i.icon} />
                <b>{i.level}</b>
                {upgrade(i) && <Icon id="better" className="better" />}
              </button>
            ))}
            {filter === 'all' && Array.from({ length: Math.max(0, view.bagSize - items.length) }, (_, n) => <i key={n} className="cell vacant" />)}
          </div>
          {items.length === 0 && filter !== 'all' && <p className="help">Nada deste tipo na mochila.</p>}
          <div className="stacks">
            {view.stacks.map((s) => (
              <button key={s.id} type="button" className={`stack ${s.id}`} aria-label={`${s.name}: ${s.amount}`} {...hover({ from: 'stack', id: s.id })} onClick={() => choose({ from: 'stack', id: s.id })}><Icon id={s.icon} /><b>{formatInt(s.amount)}</b></button>
            ))}
            <p className="bag-count"><span>{view.bag.length} de {view.bagSize}</span><Icon id="coin" /><strong>{formatInt(view.coins)}</strong></p>
          </div>
          {asking === 'junk' ? (
            <div className="ask">
              <p>Desmontar {junk.length} {junk.length === 1 ? 'item' : 'itens'} por {formatInt(junk.reduce((n, i) => n + i.worth, 0))} moedas?</p>
              <button type="button" className="action primary" onClick={() => { request({ type: 'dismantle', uids: junk.map((i) => i.uid) }); setAsking(null); }}>Desmontar</button>
              <button type="button" className="action" onClick={() => setAsking(null)}>Manter</button>
            </div>
          ) : <button type="button" className="action" disabled={junk.length === 0} onClick={() => setAsking('junk')}>Desmontar comuns e incomuns que não melhoram ({junk.length})</button>}
        </section>

        <aside className="detail" aria-live="polite">
          {!shown && <p className="help">{view.bag.length ? 'Passe o cursor sobre um item para comparar com o que você veste. Dois cliques vestem.' : 'A mochila está vazia. Inimigos derrotados deixam cair equipamentos, poções e materiais.'}</p>}
          {shown?.from === 'stack' && <StackDetail stack={view.stacks.find((s) => s.id === shown.id)} />}
          {shown?.from === 'gear' && <ItemDetail item={view.gear[shown.slot]}>
            {!WEAPONS.includes(shown.slot)
              ? <button type="button" className="action" disabled={view.bag.length >= view.bagSize} onClick={() => request({ type: 'unequip', slot: shown.slot })}>Tirar</button>
              : (
                <div className="quick-keys" role="group" aria-label="Tecla desta arma">
                  <p>Levar para a luta na tecla</p>
                  {([0, 1, 2] as const).map((k) => <button key={k} type="button" className="square" aria-pressed={view.quick[k] === shown.slot} aria-label={`Tecla ${k + 1}, agora com ${ARMS[view.quick[k]]}`} onClick={() => request({ type: 'quick', key: k, weapon: shown.slot as WeaponId })}>{k + 1}</button>)}
                </div>
              )}
          </ItemDetail>}
          {shown?.from === 'bag' && (() => {
            const item = view.bag.find((i) => i.uid === shown.uid);
            if (!item) return null;
            const sure = asking === item.uid;
            return (
              <ItemDetail item={item}>
                <div className="detail-actions">
                  {item.compare.map((c, n) => (
                    <button key={c.slot} type="button" className={n === 0 ? 'action primary' : 'action'} disabled={item.locked} onClick={() => request({ type: 'equip', uid: item.uid, slot: c.slot })}>
                      {item.compare.length > 1 ? `Vestir no ${slotName(c.slot).toLowerCase()}` : 'Vestir'}
                    </button>
                  ))}
                  <button type="button" className="action" onClick={() => { if (rank(item) >= 2 && !sure) setAsking(item.uid); else { request({ type: 'dismantle', uids: [item.uid] }); setAsking(null); } }}>
                    {sure ? 'Desmontar mesmo?' : 'Desmontar'} <span className="price"><Icon id="coin" />{formatInt(item.worth)}</span>
                  </button>
                </div>
              </ItemDetail>
            );
          })()}
        </aside>
      </div>
    </div>
  );
}

export function ItemDetail({ item, children }: { item: ItemView | undefined; children?: React.ReactNode }) {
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
          <h4>{c.against ? `No lugar de ${c.against}` : `${slotName(c.slot)}: lugar vazio`}</h4>
          {c.changes.length === 0 ? <p>Nenhuma diferença.</p> : (
            <dl>{c.changes.map((d) => <div key={d.label} className={d.better ? 'up' : 'down'}><dt>{d.label}</dt><dd>{d.text}</dd></div>)}</dl>
          )}
        </div>
      ))}
      {children}
    </article>
  );
}

function StackDetail({ stack }: { stack: StackView | undefined }) {
  return stack ? <article><h3>{stack.name}</h3><p className="kind">Você tem {formatInt(stack.amount)}.</p><p>{stack.text}</p></article> : null;
}
