import { memo, useEffect, useState } from 'react';
import type { HudState, PotionSlot, SkillSlot, UiStore } from '../store';
import { useUi } from '../store';
import { Icon } from '../icons';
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
          <Tracker />
          <Focus />
          <Notice />
          <div className="hud-left">
            <Effects />
            <div className="vitals">
              <Sigil />
              <div className="bars">
                <Name />
                <Health />
                <Mana />
                <Experience />
              </div>
            </div>
          </div>
          <div className="skillbar">
            <Weapon index={0} /><Weapon index={1} /><Weapon index={2} />
            {([0, 1, 2, 3] as const).map((i) => <Skill key={i} index={i} />)}
            {([0, 1] as const).map((i) => <Potion key={i} index={i} />)}
          </div>
          <div className="hud-right">
            <ControlsHint />
            <FreePoints />
            <Purse />
          </div>
        </>
      )}
      {devPanel && <Fps />}
    </div>
  );
}

function Name() {
  const name = useUi((s) => s.character?.name ?? '');
  return name ? <p className="hero-name">{name}</p> : null;
}

const marks = [0, 1, 2, 3, 4].map((i) => (i * 72 * Math.PI) / 180);
const RING = 2 * Math.PI * 27;

/** Nível no centro, experiência no anel, e uma pedra por Santuário: acesa a cada ascensão. */
function Sigil() {
  const level = useUi(hud((h) => h.level, 1));
  const ascension = useUi(hud((h) => h.ascension, 0));
  const xp = useUi(hud((h) => Math.round(ratio(h.xp, h.xpToNext) * 200) / 200, 0));
  return (
    <svg className="sigil" viewBox="-44 -44 88 88" role="img" aria-label={`Nível ${level}. Ascensão ${ascension} de 5.`}>
      <circle r="31" className="sigil-face" />
      <circle r="27" className="sigil-track" />
      <circle r="27" className="sigil-xp" transform="rotate(-90)" strokeDasharray={RING} strokeDashoffset={RING * (1 - xp)} />
      {marks.map((a, i) => (
        <path
          key={i}
          d="M-5.500-34 -3.500-41.500 3-43 6-35.500 1-31Z"
          transform={`rotate(${(a * 180) / Math.PI})`}
          className={i < ascension ? 'sigil-mark lit' : 'sigil-mark'}
        />
      ))}
      <text y="-9" className="sigil-label">nível</text>
      <text y="13" className="sigil-level">{level}</text>
    </svg>
  );
}

function Health() {
  const value = useUi(hud((h) => Math.max(0, Math.ceil(h.hp)), 0));
  const max = useUi(hud((h) => Math.round(h.maxHp), 1));
  return <Bar kind="hp" label="Vida" value={value} max={max} low={value > 0 && value / max <= 0.25} />;
}

function Mana() {
  const value = useUi(hud((h) => Math.max(0, Math.floor(h.mana)), 0));
  const max = useUi(hud((h) => Math.round(h.maxMana), 1));
  return <Bar kind="mana" label="Mana" value={value} max={max} />;
}

function Bar({ kind, label, value, max, low = false }: { kind: string; label: string; value: number; max: number; low?: boolean }) {
  const scale = ratio(value, max);
  return (
    <div className={`bar ${kind}${low ? ' low' : ''}`} role="meter" aria-label={label} aria-valuenow={value} aria-valuemin={0} aria-valuemax={max}>
      <i className="trail" style={{ transform: `scaleX(${scale})` }} />
      <i className="fill" style={{ transform: `scaleX(${scale})` }} />
      <span>{label}</span>
      <b>{formatPool(value)} / {formatInt(max)}</b>
    </div>
  );
}

function Experience() {
  const xp = useUi(hud((h) => Math.floor(h.xp), 0));
  const next = useUi(hud((h) => Math.round(h.xpToNext), 0));
  return <p className="xp-text">{next > 0 ? <>Experiência <b>{formatInt(xp)} / {formatInt(next)}</b></> : 'Nível máximo'}</p>;
}

/** As três armas das teclas. A que está na mão aparece maior, com a proficiência. */
function Weapon({ index }: { index: number }) {
  const icon = useUi((s) => s.hud?.arms[index]?.icon ?? '');
  const held = useUi((s) => s.hud?.arms[index]?.held ?? false);
  const name = useUi(hud((h) => h.weapon.name, ''));
  const level = useUi(hud((h) => h.weapon.level, 1));
  const share = useUi(hud((h) => (h.weapon.xpToNext > 0 ? Math.round(ratio(h.weapon.xp, h.weapon.xpToNext) * 100) / 100 : 1), 0));
  return (
    <div className={held ? 'weapon held' : 'weapon'} role="img" aria-label={held ? `${index + 1}: ${name}, na mão, proficiência ${level}` : `${index + 1}: outra arma`}>
      <Icon id={icon} />
      {held && <><b>{level}</b><i style={{ transform: `scaleX(${share})` }} /></>}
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
    return <div className="skill locked" role="img" aria-label={`${key}: habilidade bloqueada`}><Icon id="lock" /><kbd>{key}</kbd></div>;
  }
  const state = `${cooling ? ' cooling' : ' ready'}${poor ? ' poor' : ''}${waiting ? ' waiting' : ''}`;
  return (
    <div className={`skill${state}`} role="img" aria-label={`${key}: ${name}${poor ? ', mana insuficiente' : ''}${cooling ? ', recarregando' : ''}${waiting ? ', depois de bloquear' : ''}`}>
      <Icon id={icon} />
      {cooling && <Cooldown index={index} />}
      {cost > 0 && <em>{formatInt(cost)}</em>}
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
  return <><i className="sweep" style={{ '--turn': `${360 - turn}deg` }} /><b>{text}</b></>;
}

function Potion({ index }: { index: number }) {
  const potion = <T,>(pick: (p: PotionSlot) => T, empty: T) => (s: UiStore): T => { const p = s.hud?.potions[index]; return p ? pick(p) : empty; };
  const id = useUi(potion((p) => p.id, ''));
  const icon = useUi(potion((p) => p.icon, 'lock'));
  const name = useUi(potion((p) => p.name, ''));
  const key = useUi(potion((p) => p.key, ''));
  const amount = useUi(potion((p) => p.amount, 0));
  const left = useUi(potion((p) => formatCooldown(p.leftMs), ''));
  return (
    <div className={`potion ${id}${amount === 0 ? ' none' : ''}${left ? ' cooling' : ''}`} role="img" aria-label={`${key}: ${name}, ${amount}`}>
      <Icon id={icon} />
      {left ? <strong>{left}</strong> : <b>{amount}</b>}
      <kbd>{key}</kbd>
    </div>
  );
}

function Effects() {
  const ids = useUi((s) => s.hud?.effects.map((e) => e.id).join('\n') ?? '');
  if (!ids) return null;
  return <ul className="effects">{ids.split('\n').map((id, i) => <Effect key={`${id}-${i}`} index={i} />)}</ul>;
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
    <li className={harmful ? 'effect harmful' : 'effect'}>
      <Icon id={icon} />
      <span>{name}</span>
      <b>{left}</b>
      <i style={{ transform: `scaleX(${share})` }} />
    </li>
  );
}

/** Fica à vista até os pontos serem gastos. */
function FreePoints() {
  const n = useUi(hud((h) => h.freePoints, 0));
  return n > 0 ? <p className="free-points"><Key>C</Key> {n === 1 ? '1 ponto de atributo' : `${formatInt(n)} pontos de atributo`}</p> : null;
}

function Purse() {
  const coins = useUi(hud((h) => h.coins, 0));
  const kills = useUi(hud((h) => h.kills, 0));
  return (
    <dl className="purse">
      <div><dt>Abates</dt><dd>{formatInt(kills)}</dd></div>
      <div className="coins"><dt><Icon id="coin" role="img" aria-hidden={false} aria-label="Moedas" /></dt><dd>{formatInt(coins)}</dd></div>
    </dl>
  );
}

function MapName() {
  const name = useUi(hud((h) => h.mapName, ''));
  // A chave reinicia a animação a cada mapa; ela termina invisível, sem precisar de temporizador.
  return name ? <p key={name} className="map-name">{name}</p> : null;
}

/** Vida do chefe no alto da tela, com um traço onde cada fase começa. */
function Boss() {
  const name = useUi(hud((h) => h.boss?.name ?? '', ''));
  const level = useUi(hud((h) => h.boss?.level ?? 0, 0));
  const elite = useUi(hud((h) => h.boss?.elite ?? false, false));
  const share = useUi(hud((h) => (h.boss ? Math.round(ratio(h.boss.hp, h.boss.maxHp) * 500) / 500 : 0), 0));
  const marks = useUi(hud((h) => h.boss?.marks.join(' ') ?? '', ''));
  if (!name) return null;
  return (
    <div className={elite ? 'boss elite' : 'boss'} role="meter" aria-label={name} aria-valuenow={Math.round(share * 100)} aria-valuemin={0} aria-valuemax={100}>
      <p>{name} <small>nível {level}</small></p>
      <div><i className="trail" style={{ transform: `scaleX(${share})` }} /><i className="fill" style={{ transform: `scaleX(${share})` }} />{marks && marks.split(' ').map((m) => <b key={m} style={{ left: `${Number(m) * 100}%` }} />)}</div>
    </div>
  );
}

/** Missões aceitas. Só refaz quando algum número muda. */
function Tracker() {
  const key = useUi((s) => JSON.stringify(s.hud?.tracker ?? []));
  const list = JSON.parse(key) as HudState['tracker'];
  if (!list.length) return null;
  return (
    <ul className="tracker" aria-label="Missões">
      {list.map((q) => (
        <li key={q.id}>
          <strong>{q.title}</strong>
          {q.ready ? <span className="ready">{q.ready}</span> : q.goals.map((g) => <span key={g.text} className={g.done ? 'done' : undefined}>{g.text}{g.need > 1 && <b> {g.have}/{g.need}</b>}</span>)}
        </li>
      ))}
    </ul>
  );
}

function Focus() {
  const text = useUi(hud((h) => h.focus, null));
  return text ? <p className="focus"><Key>G</Key> {text}</p> : null;
}

const HINT_MS = 16000;
/** Personagem que já viu a lista de controles: não repete a cada mapa. */
let hintSeenBy: string | null = null;

const NOTICE_MS = 5000;

/** Aviso de proficiência: some sozinho e recomeça a contagem a cada novo. */
function Notice() {
  const notice = useUi((s) => s.notice);
  const [gone, setGone] = useState(0);
  useEffect(() => {
    if (!notice) return;
    const timer = setTimeout(() => setGone(notice.id), NOTICE_MS);
    return () => clearTimeout(timer);
  }, [notice]);
  if (!notice || gone === notice.id) return null;
  return <div key={notice.id} className="unlocked" role="status"><h2>{notice.title}</h2><p>{notice.text}</p></div>;
}

function ControlsHint() {
  const hero = useUi((s) => s.session?.id ?? '');
  const [visible, setVisible] = useState(hintSeenBy !== hero);
  const paused = useUi((s) => s.paused);
  const q = useUi((s) => s.hud?.skills.find((k) => k.key === 'Q' && k.id !== null)?.name);
  const e = useUi((s) => s.hud?.skills.find((k) => k.key === 'E' && k.id !== null)?.name);
  useEffect(() => {
    if (paused || !visible) return;
    const timer = setTimeout(() => { hintSeenBy = hero; setVisible(false); }, HINT_MS);
    return () => clearTimeout(timer);
  }, [paused, visible, hero]);
  if (!visible) return null;
  return (
    <dl className="hint">
      <div><dt>{moveKeys}</dt><dd>Andar</dd></div>
      <div><dt><Mouse button="left" /></dt><dd>Atacar</dd></div>
      <div><dt><Mouse button="right" /><i>ou</i><Key>Espaço</Key></dt><dd>Bloquear</dd></div>
      <div><dt><Key>Shift</Key></dt><dd>Esquivar</dd></div>
      <div><dt><Key>Tab</Key></dt><dd>Trocar alvo</dd></div>
      <div><dt><Key>1</Key><Key>2</Key><Key>3</Key></dt><dd>Trocar de arma</dd></div>
      <div><dt><Key>4</Key><Key>5</Key></dt><dd>Beber poção</dd></div>
      <div><dt><Key>I</Key><Key>C</Key><Key>K</Key></dt><dd>Mochila, atributos, habilidades</dd></div>
      <div><dt><Key>G</Key></dt><dd>Falar, ler</dd></div>
      <div><dt><Key>J</Key><Key>M</Key></dt><dd>Missões, mapa</dd></div>
      {q && <div><dt><Key>Q</Key></dt><dd>{q}</dd></div>}
      {e && <div><dt><Key>E</Key></dt><dd>{e}</dd></div>}
    </dl>
  );
}

function Fps() {
  const fps = useUi((s) => Math.round(s.fps));
  return <p className="fps">{fps} FPS</p>;
}
