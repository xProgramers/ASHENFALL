import { memo, useEffect, useRef, useState, type ReactNode } from 'react';
import type { HudState, LessonId, PotionSlot, SkillSlot, UiStore } from '../store';
import { useUi } from '../store';
import { Icon, Piece, Mini } from '../pecas';
import { Minimap, PlacePlate } from './Minimap';
import { Key, Mouse, moveKeys } from '../controls';
import { formatCooldown, formatDuration, formatInt, formatPool, ratio } from '../format';

/**
 * O jogo troca o objeto `hud` ~15 vezes por segundo. Cada folha abaixo seleciona só valores
 * primitivos já arredondados, então o React só refaz a parte cujo texto ou forma mudou.
 */
const hud = <T,>(pick: (h: HudState) => T, empty: T) => (s: UiStore): T => (s.hud ? pick(s.hud) : empty);

export function Hud() {
  const ready = useUi((s) => s.hud !== null);
  const devPanel = useUi((s) => s.devPanel);
  return (
    <div className="hud">
      {ready && (
        <>
          <MapName />
          <Boss />
          <aside className="direita">
            <Minimap />
            <PlacePlate />
            <Tracker />
          </aside>
          <Notice />
          <Focus />
          <LessonHint />
          <div className="canto">
            <Effects />
            <div className="avulsos"><Purse /><FreePoints /></div>
            <Hero />
          </div>
          <Arsenal />
        </>
      )}
      <div className="alto">
        {devPanel && <Fps />}
        
      </div>
    </div>
  );
}

/** Embaixo à esquerda: quem é o personagem e o que o mantém de pé. */
const Hero = memo(function Hero() {
  return (
    <div className="viga">
      <div className="vitals">
        <Medal />
        <div className="bars">
          <Health />
          <Mana />
          <Experience />
        </div>
      </div>
      <div className="grupo">{([0, 1] as const).map((i) => <Potion key={i} index={i} />)}</div>
    </div>
  );
});

/** Embaixo à direita: as armas empilhadas sobre as habilidades da que está na mão. */
const Arsenal = memo(function Arsenal() {
  return (
    <div className="viga arsenal">
      <div className="grupo rapidas">{([0, 1, 2] as const).map((i) => <Weapon key={i} index={i} />)}</div>
      <div className="grupo">{([0, 1, 2, 3] as const).map((i) => <Skill key={i} index={i} />)}</div>
    </div>
  );
});

/** Nível no centro e um engaste por Santuário: aceso a cada ascensão. */
function Medal() {
  const level = useUi(hud((h) => h.level, 1));
  const ascension = useUi(hud((h) => h.ascension, 0));
  return (
    <div className="medalhao" role="img" aria-label={`Nível ${level}. Ascensão ${ascension} de 5.`}>
      <b>{level}</b><small>nível</small>
      {[0, 1, 2, 3, 4].map((i) => <i key={i} className={i < ascension ? 'engaste aceso' : 'engaste'} style={{ '--a': `${(i - 2) * 36}deg` }} />)}
    </div>
  );
}

function Health() {
  const value = useUi(hud((h) => Math.max(0, Math.ceil(h.hp)), 0));
  const max = useUi(hud((h) => Math.round(h.maxHp), 1));
  return <Bar kind="vida" label="Vida" value={value} max={max} low={value > 0 && value / max < 0.25} />;
}

function Mana() {
  const value = useUi(hud((h) => Math.max(0, Math.floor(h.mana)), 0));
  const max = useUi(hud((h) => Math.round(h.maxMana), 1));
  return <Bar kind="mana" label="Mana" value={value} max={max} />;
}

function Bar({ kind, label, value, max, low = false }: { kind: 'vida' | 'mana'; label: string; value: number; max: number; low?: boolean }) {
  return (
    <div className={`barra ${kind}${low ? ' pouca' : ''}`} role="meter" aria-label={label} aria-valuenow={value} aria-valuemin={0} aria-valuemax={max} style={{ '--v': ratio(value, max) }}>
      {kind === 'vida' && <i className="rastro" />}
      <i className="cheia" />
      <span>{label}</span>
      <b>{formatPool(value)} / {formatInt(max)}</b>
    </div>
  );
}

function Experience() {
  const share = useUi(hud((h) => (h.xpToNext > 0 ? Math.round(ratio(h.xp, h.xpToNext) * 250) / 250 : 1), 0));
  const bar = useRef<HTMLDivElement>(null);
  const [over, setOver] = useState(false);
  // O HUD não recebe o mouse, para não engolir golpes: a posição do cursor é conferida aqui.
  useEffect(() => {
    const look = (e: PointerEvent) => {
      const r = e.clientY > innerHeight * 0.8 ? bar.current?.getBoundingClientRect() : undefined;
      setOver(!!r && e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top - 2 && e.clientY <= r.bottom + 4);
    };
    window.addEventListener('pointermove', look);
    return () => window.removeEventListener('pointermove', look);
  }, []);
  return (
    <div ref={bar} className="barra fina brasa" style={{ '--v': share }}>
      <i className="cheia" />
      <ExperienceText shown={over} />
    </div>
  );
}

function ExperienceText({ shown }: { shown: boolean }) {
  const xp = useUi(hud((h) => Math.floor(h.xp), 0));
  const next = useUi(hud((h) => Math.round(h.xpToNext), 0));
  const text = next > 0 ? `Experiência ${formatInt(xp)} / ${formatInt(next)}` : 'Nível máximo';
  return <p className={shown ? 'dica xp' : 'sr-only'}>{text}</p>;
}

/** As três armas das teclas. A da mão fica grande, acesa e com a proficiência na base; as outras, pequenas e apagadas. */
function Weapon({ index }: { index: number }) {
  const icon = useUi((s) => s.hud?.arms[index]?.icon ?? '');
  const art = useUi((s) => s.hud?.arms[index]?.art ?? null);
  const held = useUi((s) => s.hud?.arms[index]?.held ?? false);
  const name = useUi(hud((h) => h.weapon.name, ''));
  const level = useUi(hud((h) => h.weapon.level, 1));
  const share = useUi(hud((h) => (h.weapon.xpToNext > 0 ? Math.round(ratio(h.weapon.xp, h.weapon.xpToNext) * 100) / 100 : 1), 0));
  return (
    <div className={held ? 'casa acesa' : 'casa guardada'} role="img" aria-label={held ? `${index + 1}: ${name}, na mão, proficiência ${level}` : `${index + 1}: outra arma`}>
      {art === null ? <Icon id={icon} small={!held} /> : <Piece art={art} small={!held} />}
      {held && <u style={{ '--v': share }} />}
      <kbd>{index + 1}</kbd>
    </div>
  );
}

const Skill = memo(function Skill({ index }: { index: number }) {
  const slot = <T,>(pick: (s: SkillSlot) => T, empty: T) => (s: UiStore): T => {
    const found = s.hud?.skills[index];
    return found ? pick(found) : empty;
  };
  const key = useUi(slot((s) => s.key as string, 'QERF'[index] ?? ''));
  const locked = useUi(slot((s) => s.id === null, true));
  const icon = useUi(slot((s) => s.icon, 'lock'));
  const name = useUi(slot((s) => s.name, ''));
  const cost = useUi(slot((s) => s.manaCost, 0));
  const poor = useUi((s) => {
    const found = s.hud?.skills[index];
    return !!s.hud && !!found && found.id !== null && s.hud.mana < found.manaCost;
  });
  const cooling = useUi(slot((s) => s.cooldownLeftMs > 0, false));
  const waiting = useUi(slot((s) => s.waiting ?? false, false));

  if (locked) {
    return <div className="casa apagada" role="img" aria-label={`${key}: habilidade bloqueada`}><Mini id="cadeado" /><kbd>{key}</kbd></div>;
  }
  const state = `${cooling ? ' recarga' : ' pronta'}${poor ? ' sem-mana' : ''}${waiting ? ' espera' : ''}`;
  return (
    <div className={`casa${state}`} role="img" aria-label={`${key}: ${name}${poor ? ', mana insuficiente' : ''}${cooling ? ', recarregando' : ''}${waiting ? ', depois de bloquear' : ''}`}>
      <Icon id={icon} />
      {/* Só depois de bloquear um golpe: o escudo diz o que falta. */}
      {waiting && !cooling && <Icon id="shield" small className="falta" />}
      {cooling && <Cooldown index={index} />}
      {cost > 0 && <b className="custo">{formatInt(cost)}</b>}
      <kbd>{key}</kbd>
    </div>
  );
});

function Cooldown({ index }: { index: number }) {
  const text = useUi((s) => formatCooldown(s.hud?.skills[index]?.cooldownLeftMs ?? 0));
  const turn = useUi((s) => {
    const slot = s.hud?.skills[index];
    return slot ? Math.round(ratio(slot.cooldownLeftMs, slot.cooldownMs) * 360) : 0;
  });
  return <><s style={{ '--giro': `${360 - turn}deg` }} /><strong>{text}</strong></>;
}

function Potion({ index }: { index: number }) {
  const potion = <T,>(pick: (p: PotionSlot) => T, empty: T) => (s: UiStore): T => { const p = s.hud?.potions[index]; return p ? pick(p) : empty; };
  const icon = useUi(potion((p) => p.icon, 'lock'));
  const name = useUi(potion((p) => p.name, ''));
  const key = useUi(potion((p) => p.key, ''));
  const amount = useUi(potion((p) => p.amount, 0));
  const left = useUi(potion((p) => formatCooldown(p.leftMs), ''));
  const turn = useUi(potion((p) => Math.round(ratio(p.leftMs, p.totalMs) * 360), 0));
  return (
    <div className={`casa${amount === 0 ? ' apagada' : left ? ' recarga' : ''}`} role="img" aria-label={`${key}: ${name}, ${amount}${left ? ', recarregando' : ''}`}>
      <Icon id={icon} />
      {left && <><s style={{ '--giro': `${360 - turn}deg` }} /><strong>{left}</strong></>}
      <b>{amount}</b>
      <kbd>{key}</kbd>
    </div>
  );
}

function Effects() {
  const ids = useUi((s) => s.hud?.effects.map((e) => e.id).join('\n') ?? '');
  if (!ids) return null;
  return <ul className="efeitos" aria-label="Efeitos">{ids.split('\n').map((id, i) => <Effect key={`${id}-${i}`} index={i} />)}</ul>;
}

function Effect({ index }: { index: number }) {
  const name = useUi((s) => s.hud?.effects[index]?.name ?? '');
  const icon = useUi((s) => s.hud?.effects[index]?.icon ?? '');
  const harmful = useUi((s) => s.hud?.effects[index]?.harmful ?? false);
  const left = useUi((s) => formatDuration(s.hud?.effects[index]?.leftMs ?? 0));
  const share = useUi((s) => {
    const e = s.hud?.effects[index];
    return e ? Math.round(ratio(e.leftMs, e.totalMs) * 50) / 50 : 0;
  });
  return (
    <li className={harmful ? 'solto efeito nocivo' : 'solto efeito'}>
      <Icon id={icon} small />
      <b>{name}</b>
      <small>{left}</small>
      <u style={{ '--v': share }} />
    </li>
  );
}

/** Fica à vista até os pontos serem gastos. */
function FreePoints() {
  const n = useUi(hud((h) => h.freePoints, 0));
  return n > 0 ? <p className="solto"><Key>C</Key> {n === 1 ? '1 ponto de atributo' : `${formatInt(n)} pontos de atributo`}</p> : null;
}

function Purse() {
  const coins = useUi(hud((h) => h.coins, 0));
  return <p className="solto"><Mini id="moeda" /><span className="sr-only">Moedas: </span>{formatInt(coins)}</p>;
}

const ARRIVAL_MS = 2500;

/** Nome do mapa ao chegar. */
function MapName() {
  const name = useUi(hud((h) => h.mapName, ''));
  const [seen, setSeen] = useState('');
  useEffect(() => {
    if (!name) return;
    const timer = setTimeout(() => setSeen(name), ARRIVAL_MS);
    return () => clearTimeout(timer);
  }, [name]);
  return name && seen !== name ? <p className="chegada">{name}</p> : null;
}

/** Vida do chefe no alto da tela, com um traço onde cada fase começa. Elite e defesas usam a mesma barra. */
function Boss() {
  const name = useUi(hud((h) => h.boss?.name ?? '', ''));
  const level = useUi(hud((h) => h.boss?.level ?? 0, 0));
  const note = useUi(hud((h) => h.boss?.note ?? '', ''));
  const share = useUi(hud((h) => (h.boss ? Math.round(ratio(h.boss.hp, h.boss.maxHp) * 500) / 500 : 0), 0));
  const marks = useUi(hud((h) => h.boss?.marks.join(' ') ?? '', ''));
  if (!name) return null;
  return (
    <div className="chefe" role="meter" aria-label={name} aria-valuenow={Math.round(share * 100)} aria-valuemin={0} aria-valuemax={100}>
      <h2>{name} <small>{note || `nível ${level}`}</small></h2>
      <div className="chefe-barra vida" style={{ '--v': share }}><i className="rastro" /><i className="cheia" />{marks && marks.split(' ').map((m) => <u key={m} style={{ left: `${Number(m) * 100}%` }} />)}</div>
    </div>
  );
}

/** Missões aceitas. Só refaz quando algum número muda. */
function Tracker() {
  const key = useUi((s) => JSON.stringify(s.hud?.tracker ?? []));
  const list = JSON.parse(key) as HudState['tracker'];
  if (!list.length) return null;
  return (
    <ul className="solto placa" aria-label="Missões">
      {list.map((q) => (
        <li key={q.id}>
          <strong>{q.title}</strong>
          {q.ready ? <p className="pronta">{q.ready}</p> : q.goals.map((g) => <p key={g.text} className={g.done ? 'meta feita' : 'meta'}><span>{g.text}</span>{g.done ? <Mini id="certo" role="img" aria-hidden={false} aria-label="Completo" /> : g.need > 1 && <b>{g.have}/{g.need}</b>}</p>)}
        </li>
      ))}
    </ul>
  );
}

function Focus() {
  const text = useUi(hud((h) => h.focus, null));
  return text ? <p className="dica sobre"><Key>G</Key> {text}</p> : null;
}

const NOTICE_MS = 5000;

/** Aviso do jogo: some sozinho e recomeça a contagem a cada novo. */
function Notice() {
  const notice = useUi((s) => s.notice);
  const [gone, setGone] = useState(0);
  useEffect(() => {
    if (!notice) return;
    const timer = setTimeout(() => setGone(notice.id), NOTICE_MS);
    return () => clearTimeout(timer);
  }, [notice]);
  if (!notice || gone === notice.id) return null;
  return <div key={notice.id} className="dica aviso" role="status"><h2>{notice.title}</h2>{notice.text && <p>{notice.text}</p>}</div>;
}

/** Uma dica de cada vez, até a pessoa fazer o que ela diz. A lista completa das teclas fica na pausa. */
const LESSON: Record<LessonId, { title: string; keys: ReactNode; text: string }> = {
  move: { title: 'Andar', keys: moveKeys, text: 'Maeve espera por você na praça.' },
  attack: { title: 'Atacar', keys: <Mouse button="left" />, text: 'Segure para continuar batendo. O cursor escolhe a direção.' },
  dodge: { title: 'Esquivar', keys: <Key>Shift</Key>, text: 'O inimigo se prepara antes de bater. Saia nessa hora.' },
  potion: { title: 'Beber poção de vida', keys: <Key>4</Key>, text: 'Ela age aos poucos. Não espere o fim da vida.' },
};
function LessonHint() {
  const id = useUi(hud((h) => h.lesson, null));
  if (!id) return null;
  const l = LESSON[id];
  return <div key={id} className="dica licao" role="status"><p className="teclas">{l.keys}</p><h2>{l.title}</h2><p>{l.text}</p><small><Key>H</Key> Dispensar as dicas</small></div>;
}

function Fps() {
  const fps = useUi((s) => Math.round(s.fps));
  return <p className="dica fps">{fps} FPS</p>;
}
