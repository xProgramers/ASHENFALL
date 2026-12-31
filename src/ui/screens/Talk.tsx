import { useState } from 'react';
import type { QuestView, ShopView, TalkView } from '../store';
import { useUi } from '../store';
import { Key } from '../controls';
import { formatInt } from '../format';
import { Icon } from '../pecas';
import { menuKeyDown } from '../menuKeys';
import { ItemDetail, tint } from './Bag';
import { Goals } from './Journal';

const STAGE = { ready: 'Concluir', open: 'Nova', active: 'Em andamento', done: 'Concluída' } as const;

/** Conversa com um morador: o que ele diz, as missões e a loja. */
export function TalkScreen() {
  const talk = useUi((s) => s.talk);
  const setPanel = useUi((s) => s.setPanel);
  const [tab, setTab] = useState<'talk' | 'shop'>('talk');
  const [picked, setPicked] = useState<string | null>(null);
  if (!talk) return null;
  const quest = talk.quests.find((q) => q.id === picked) ?? (talk.quests.length === 1 || talk.quests[0]?.stage === 'ready' ? talk.quests[0] : undefined);
  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-labelledby="talk-title" onKeyDown={(e) => menuKeyDown(e, true)}>
      <div className={`slab panel talk-screen${tab === 'shop' ? ' shopping' : ''}`}>
        <header className="talk-head">
          <div><h2 id="talk-title">{talk.name}</h2><p>{talk.title}</p></div>
          {talk.shop && <div role="group" aria-label="O que fazer">
            <button type="button" className="chip" aria-pressed={tab === 'talk'} onClick={() => setTab('talk')}>Conversar</button>
            <button type="button" className="chip" aria-pressed={tab === 'shop'} onClick={() => setTab('shop')}>Comprar e vender</button>
          </div>}
          <button type="button" className="action" autoFocus onClick={() => setPanel(null)}>Sair <Key>Esc</Key></button>
        </header>
        {tab === 'shop' && talk.shop ? <Shop shop={talk.shop} /> : (
          <>
            {!quest && <blockquote>{talk.line}</blockquote>}
            {talk.quests.length > 1 && (
              <ul className="quest-list">
                {talk.quests.map((q) => <li key={q.id}><button type="button" className={`quest-row ${q.stage}`} aria-pressed={quest?.id === q.id} onClick={() => setPicked(q.id)}><span>{q.title}</span><small>{STAGE[q.stage]}, nível {q.level}</small></button></li>)}
              </ul>
            )}
            {quest && <Offer quest={quest} talk={talk} />}
          </>
        )}
      </div>
    </div>
  );
}

function Offer({ quest: q, talk }: { quest: QuestView; talk: TalkView }) {
  const request = useUi((s) => s.request);
  const blocked = q.stage === 'ready' && talk.bagFull && q.rewards.some((r) => r.endsWith(')'));
  return (
    <article className="offer">
      <h3>{q.title}</h3>
      <blockquote>{q.text}</blockquote>
      <Goals quest={q} />
      <p className="reward"><b>Recompensa</b> {q.rewards.join(', ')}</p>
      {q.stage === 'open' && <button type="button" className="action primary" onClick={() => request({ type: 'accept', quest: q.id })}>Aceitar missão</button>}
      {q.stage === 'ready' && <button type="button" className="action primary" disabled={blocked} onClick={() => request({ type: 'finish', quest: q.id })}>Receber recompensa</button>}
      {blocked && <p className="warn">A mochila está cheia. Abra um espaço para receber a peça.</p>}
    </article>
  );
}

function Shop({ shop }: { shop: ShopView }) {
  const request = useUi((s) => s.request);
  const [over, setOver] = useState<number | null>(null);
  const item = shop.items.find((i) => i.uid === over) ?? shop.items[0];
  const total = shop.buys.reduce((n, b) => n + b.value * b.amount, 0);
  return (
    <div className="shop">
      <section aria-label="À venda">
        <h3>À venda <span className="price"><Icon id="coin" />{formatInt(shop.coins)}</span></h3>
        {shop.items.length > 0 && <div className="wares">{shop.items.map((i) => (
          <button key={i.uid} type="button" className="ware" style={tint(i)} aria-pressed={item?.uid === i.uid} onPointerEnter={() => setOver(i.uid)} onFocus={() => setOver(i.uid)} onClick={() => setOver(i.uid)}>
            <Icon id={i.icon} /><span>{i.name}<small>nível {i.level}</small></span><b className={i.price > shop.coins ? 'price poor' : 'price'}><Icon id="coin" />{formatInt(i.price)}</b>
          </button>
        ))}</div>}
        {shop.goods.map((g) => (
          <div key={g.id} className={`good ${g.id}`}>
            <Icon id={g.icon} /><span><strong>{g.name}</strong><small>{g.text} Você tem {formatInt(g.amount)}.</small></span>
            {[1, 5].map((n) => <button key={n} type="button" className="action" disabled={g.price * n > shop.coins} onClick={() => request({ type: 'buyStack', id: g.id, amount: n })}>{n} <span className="price"><Icon id="coin" />{formatInt(g.price * n)}</span></button>)}
          </div>
        ))}
        {shop.kind === 'smith' && shop.items.length === 0 && <p className="help">Vitrine vazia. Volte daqui a pouco.</p>}
        <h3>Materiais que você tem</h3>
        {shop.buys.length === 0 ? <p className="help">Nada que interesse aqui. Peças de equipamento você desmonta na mochila.</p> : (
          <div className="sells">
            {shop.buys.map((b) => <button key={b.id} type="button" className="stack" onClick={() => request({ type: 'sellStack', id: b.id, amount: b.amount })}><Icon id={b.icon} />{b.name} ×{formatInt(b.amount)} <span className="price"><Icon id="coin" />{formatInt(b.value * b.amount)}</span></button>)}
            {shop.buys.length > 1 && <button type="button" className="action" onClick={() => { for (const b of shop.buys) request({ type: 'sellStack', id: b.id, amount: b.amount }); }}>Vender tudo <span className="price"><Icon id="coin" />{formatInt(total)}</span></button>}
          </div>
        )}
      </section>
      {item && <aside className="detail" aria-live="polite">
        <ItemDetail item={item}>
          <button type="button" className="action primary" disabled={item.price > shop.coins || shop.bagFull} onClick={() => request({ type: 'buyItem', uid: item.uid })}>{shop.bagFull ? 'Mochila cheia' : 'Comprar'} <span className="price"><Icon id="coin" />{formatInt(item.price)}</span></button>
        </ItemDetail>
      </aside>}
    </div>
  );
}
