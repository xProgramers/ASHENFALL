import type { MouseEvent, ReactNode } from 'react';
import { useRef, useState } from 'react';
import type { QuestView, ShopView, TalkView } from '../store';
import { useUi } from '../store';
import { Key } from '../controls';
import { formatInt } from '../format';
import { Gem, Icon, Piece, Mini } from '../pecas';
import { ItemCard, swaps } from '../ItemCard';
import { menuKeyDown } from '../menuKeys';
import { useKeepFocus } from '../useKeepFocus';
import { Goals, Price, Rewards } from './Journal';

const STAGE = { ready: 'Pronta para entregar', open: 'Missão nova', active: 'Em andamento', done: 'Concluída' } as const;
const Coins = ({ n }: { n: number }) => <span className="moedas"><Mini id="moeda" />{formatInt(n)}</span>;
const missing = (n: number) => `${n === 1 ? 'Falta' : 'Faltam'} ${formatInt(n)} ${n === 1 ? 'moeda' : 'moedas'}`;

/** Conversa com um morador: o que ele diz, as missões e a loja. */
export function TalkScreen() {
  const talk = useUi((s) => s.talk);
  const [shopping, setShopping] = useState<'buy' | 'improve' | null>(null);
  if (!talk) return null;
  const inShop = shopping && talk.shop;
  return (
    <div className={inShop ? 'overlay' : 'overlay conversando'} role="dialog" aria-modal="true" aria-labelledby="talk-title" onKeyDown={(e) => menuKeyDown(e, true)}>
      {inShop ? (shopping === 'improve' ? <Improve talk={talk} shop={inShop} onBack={() => setShopping(null)} /> : <Shop talk={talk} shop={inShop} onBack={() => setShopping(null)} />) : <Chat talk={talk} onShop={setShopping} />}
    </div>
  );
}

const Who = ({ talk, children }: { talk: TalkView; children?: ReactNode }) => <header className="quem"><h2 id="talk-title">{talk.name}</h2><p className="sub">{talk.title}</p>{children}</header>;

function Chat({ talk, onShop }: { talk: TalkView; onShop(what: 'buy' | 'improve'): void }) {
  const setPanel = useUi((s) => s.setPanel);
  const request = useUi((s) => s.request);
  const [picked, setPicked] = useState<string | null>(null);
  const area = useRef<HTMLDivElement>(null);
  useKeepFocus(area, '.linha[aria-pressed="true"]', '.linha');
  const quest = talk.quests.find((q) => q.id === picked) ?? talk.quests.find((q) => q.id === talk.first);
  const blocked = quest?.stage === 'ready' && talk.bagFull && quest.rewards.some((r) => r.endsWith(')'));
  return (
    <div className="painel conversa" ref={area}>
      <div className="dito">
        <Who talk={talk} />
        <p className="fala" aria-live="polite">{quest?.text ?? talk.line}</p>
        {quest && <Offer quest={quest} />}
      </div>
      <div className="respostas">
        <div className="recuo">
          {talk.quests.map((q) => (
            <button key={q.id} type="button" className={`linha ${q.stage}`} aria-pressed={quest?.id === q.id} onClick={() => setPicked(q.id)}><Mini id={q.stage === 'active' ? 'seguir' : 'missao'} /><span>{q.title}</span><small>{STAGE[q.stage]}, nível {q.level}</small></button>
          ))}
          {talk.shop && <button type="button" className="linha" onClick={() => onShop('buy')}><Mini id="moeda" /><span>Comprar e vender</span></button>}
          {talk.shop?.kind === 'smith' && <button type="button" className="linha" onClick={() => onShop('improve')}><Mini id="sobe" /><span>Melhorar o que você veste</span></button>}
          <button type="button" className="linha" onClick={() => setPanel(null)}><Mini id="fechar" /><span>Sair</span><Key>Esc</Key></button>
        </div>
        {quest?.stage === 'open' && <button type="button" className="botao principal" onClick={() => request({ type: 'accept', quest: quest.id })}>Aceitar missão</button>}
        {quest?.stage === 'ready' && <button type="button" className="botao principal" disabled={blocked} onClick={() => request({ type: 'finish', quest: quest.id })}>Receber recompensa</button>}
        {blocked && <p className="pior">A mochila está cheia. Abra um espaço para receber a peça.</p>}
      </div>
    </div>
  );
}

const Offer = ({ quest }: { quest: QuestView }) => <article className="oferta"><h3>{quest.title}</h3><Goals quest={quest} /><Rewards quest={quest} /><Price quest={quest} /></article>;

/** Peças vestidas à esquerda; à direita, a escolhida e o que custa melhorá-la. */
function Improve({ talk, shop, onBack }: { talk: TalkView; shop: ShopView; onBack(): void }) {
  const request = useUi((s) => s.request);
  const setPanel = useUi((s) => s.setPanel);
  const [picked, setPicked] = useState<number | null>(null);
  const area = useRef<HTMLDivElement>(null);
  useKeepFocus(area, '.mercadoria [aria-pressed="true"]', '.mercadoria button:enabled', '.botao');
  const u = shop.upgrades.find((x) => x.item.uid === picked) ?? shop.upgrades[0], c = u?.cost;
  return (
    <div className="tela loja" ref={area}>
      <div className="painel">
        <Who talk={talk}>
          <button type="button" className="botao" onClick={onBack}>Voltar à conversa</button>
          <button type="button" className="botao" onClick={() => setPanel(null)}>Fechar <Key>Esc</Key></button>
        </Who>
        <div className={u ? 'colunas com-ficha' : 'colunas'}>
          <section className="mercadoria" aria-label="O que você veste">
            <h3>O que você veste</h3>
            <div className="recuo">
              {shop.upgrades.length === 0 && <p className="nada">Você não veste nada que dê para melhorar.</p>}
              {shop.upgrades.map(({ item: i, plus, max }) => (
                <button key={i.uid} type="button" className={`linha ${i.rarity}`} aria-pressed={u?.item.uid === i.uid} onFocus={() => setPicked(i.uid)} onClick={() => setPicked(i.uid)}>
                  <span className={`casa item ${i.rarity}`}><Piece art={i.art} /><Gem rarity={i.rarity} /></span>
                  <span className="nome">{i.name}<small>{i.rarityName}, nível {i.level}</small></span>
                  <span className="preco"><small>{plus === max ? 'No limite' : `${plus} de ${max}`}</small></span>
                </button>
              ))}
            </div>
          </section>
          {u && (
            <>
              <section className="escolhida" aria-label="Peça escolhida"><div className="rola"><ItemCard item={u.item} /></div></section>
              <section className="melhoria" aria-label="Melhoria">
                <h3>O que é seu <Coins n={shop.coins} /></h3>
                {c ? (
                  <>
                    <p className="ganho">{c.what.charAt(0).toUpperCase() + c.what.slice(1)} <b>{c.from}</b><Mini id="sobe" /><b className="melhor">{c.to}</b></p>
                    <ul className="custa" aria-label="Quanto custa">
                      <li className={c.coins > shop.coins ? 'pior' : undefined}><Coins n={c.coins} />{c.coins > shop.coins && <small>{missing(c.coins - shop.coins)}</small>}</li>
                      <li className={c.amount > c.have ? 'pior' : undefined}><Icon id={c.icon} /><span>{c.material} ×{c.amount}<small>Você tem {formatInt(c.have)}.</small></span></li>
                    </ul>
                    <button type="button" className="botao principal" disabled={c.coins > shop.coins || c.amount > c.have} onClick={() => request({ type: 'upgrade', uid: u.item.uid })}>Melhorar</button>
                    <p className="sub">Cada peça aceita {u.max} melhorias. Elas ficam na peça para sempre.</p>
                  </>
                ) : <p className="sub">Esta peça já recebeu as {u.max} melhorias que aguenta.</p>}
              </section>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

/** Mercadoria à esquerda, o que é seu à direita e, no meio, a ficha da peça escolhida. */
function Shop({ talk, shop, onBack }: { talk: TalkView; shop: ShopView; onBack(): void }) {
  const request = useUi((s) => s.request);
  const setPanel = useUi((s) => s.setPanel);
  const gear = useUi((s) => s.heroView?.gear);
  const level = useUi((s) => s.heroView?.level);
  const [picked, setPicked] = useState<number | null>(null);
  const [over, setOver] = useState<number | null>(null);
  const area = useRef<HTMLDivElement>(null);
  useKeepFocus(area, '.mercadoria [aria-pressed="true"]', '.mercadoria button:enabled', '.linha', '.botao');
  const find = (uid: number | null) => shop.items.find((i) => i.uid === uid);
  const item = find(over) ?? find(picked) ?? shop.items[0], slot = item && swaps(item)[0]?.slot, worn = slot && gear?.[slot];
  const total = shop.buys.reduce((n, b) => n + b.value * b.amount, 0);
  // O segundo clique de um clique duplo cairia na peça seguinte, que tomou o lugar da comprada.
  const buy = (e: MouseEvent) => { if (item && e.detail < 2) request({ type: 'buyItem', uid: item.uid }); };

  return (
    <div className="tela loja" ref={area}>
      <div className="painel">
        <Who talk={talk}>
          <button type="button" className="botao" onClick={onBack}>Voltar à conversa</button>
          <button type="button" className="botao" onClick={() => setPanel(null)}>Fechar <Key>Esc</Key></button>
        </Who>
        <div className={item ? 'colunas com-ficha' : 'colunas'}>
          <section className="mercadoria" aria-label="À venda">
            <h3>À venda</h3>
            <div className="recuo">
              {shop.items.map((i) => {
                const better = !i.locked && i.compare.some((c) => c.gain > 0.002);
                return (
                  <button key={i.uid} type="button" className={`linha ${i.rarity}`} aria-pressed={item?.uid === i.uid} onPointerEnter={() => setOver(i.uid)} onPointerLeave={() => setOver(null)} onFocus={() => setPicked(i.uid)} onClick={() => setPicked(i.uid)}>
                    <span className={`casa item ${i.rarity}`}><Piece art={i.art} /><Gem rarity={i.rarity} />{better && <Mini id="sobe" />}</span>
                    <span className="nome">{i.name}<small>{i.rarityName}, nível {i.level}{better && <span className="sr-only">, melhor que o atual</span>}</small></span>
                    <span className={i.price > shop.coins ? 'preco pior' : 'preco'}><Coins n={i.price} />{i.price > shop.coins && <small>{missing(i.price - shop.coins)}</small>}</span>
                  </button>
                );
              })}
              {shop.goods.map((g) => (
                <div key={g.id} className="pocao">
                  <span className="casa"><Icon id={g.icon} /></span>
                  <span className="nome"><strong>{g.name}</strong><small>{g.text}</small><small>Você tem {formatInt(g.amount)}.</small></span>
                  <div className="levar">
                    {[1, 5].map((n) => <button key={n} type="button" className="botao" disabled={g.price * n > shop.coins} aria-label={`${n} ${g.name}, ${formatInt(g.price * n)} moedas`} onClick={() => request({ type: 'buyStack', id: g.id, amount: n })}>{n} por <Coins n={g.price * n} /></button>)}
                    {g.price * 5 > shop.coins && <small className="pior">{g.price > shop.coins ? missing(g.price - shop.coins) : `${missing(g.price * 5 - shop.coins)} para levar 5`}</small>}
                  </div>
                </div>
              ))}
              {shop.kind === 'smith' && shop.items.length === 0 && <p className="nada">Vitrine vazia. Volte daqui a pouco.</p>}
            </div>
          </section>

          {item && (
            <section className="escolhida" aria-label="Peça escolhida">
              <div className="rola"><ItemCard item={item} compare level={level} /></div>
              <div className="fechar-compra">
                <button type="button" className="botao principal" disabled={item.price > shop.coins || shop.bagFull} onClick={buy}>Comprar <Coins n={item.price} /></button>
                {shop.bagFull ? <p className="pior">A mochila está cheia.</p> : item.price > shop.coins && <p className="pior">{missing(item.price - shop.coins)}.</p>}
              </div>
            </section>
          )}

          <section className="seu" aria-label="O que é seu">
            <h3>O que é seu <Coins n={shop.coins} /></h3>
            {shop.kind === 'smith' && shop.buys.length > 0 && <p className="sub">Couro, presas, selos e afins também servem para melhorar o que você veste.</p>}
            <div className="recuo">
              {shop.buys.length === 0 ? <p className="nada">Nenhum material que interesse a {talk.name}. Equipamento você desmonta na mochila.</p> : shop.buys.map((b) => (
                <button key={b.id} type="button" className="linha" onClick={() => request({ type: 'sellStack', id: b.id, amount: b.amount })}>
                  <Icon id={b.icon} /><span className="nome">{b.name}<small>Vender {b.amount === 1 ? '1' : `os ${formatInt(b.amount)}, a ${formatInt(b.value)} cada`}</small></span><Coins n={b.value * b.amount} />
                </button>
              ))}
            </div>
            {shop.buys.length > 1 && <button type="button" className="botao" onClick={() => { for (const b of shop.buys) request({ type: 'sellStack', id: b.id, amount: b.amount }); }}>Vender tudo por <Coins n={total} /></button>}
            {item && (worn ? <ItemCard item={worn} heading="Vestido agora" small /> : <p className="sub">Você não veste nada no lugar desta peça.</p>)}
          </section>
        </div>
      </div>
    </div>
  );
}
