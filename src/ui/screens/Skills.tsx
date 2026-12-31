import type { KeyboardEvent, PointerEvent as Press } from 'react';
import { useEffect, useRef, useState } from 'react';
import type { SkillInfo } from '../store';
import { useUi } from '../store';
import type { WeaponId } from '../../shared/types';
import { Icon, PanelScreen } from '../pecas';
import { Key } from '../controls';
import { formatCooldown, formatInt, ratio } from '../format';
import { menuKeyDown } from '../menuKeys';

type Slot = 0 | 1 | 2 | 3;
const KEYS = ['Q', 'E', 'R', 'F'] as const;
const CODES: Record<string, Slot> = { KeyQ: 0, KeyE: 1, KeyR: 2, KeyF: 3 };
/** Antes disto, apertar e mexer um pouco ainda é um clique. */
const DRAG_FROM = 6;

const slotUnder = (x: number, y: number): Slot | null => {
  const n = document.elementFromPoint(x, y)?.closest<HTMLElement>('[data-vaga]')?.dataset.vaga;
  return n === undefined ? null : (Number(n) as Slot);
};

/** Dez habilidades por arma, quatro nas teclas. Escolhe a habilidade e depois a tecla, ou arrasta uma até a outra. */
export function SkillsScreen() {
  const arsenal = useUi((s) => s.arsenal);
  const request = useUi((s) => s.request);
  const [tab, setTab] = useState<WeaponId>(arsenal?.current ?? 'sword');
  const [chosen, setChosen] = useState<string | null>(null);
  const [dragged, setDragged] = useState<string | null>(null);
  const [over, setOver] = useState<Slot | null>(null);
  const ghost = useRef<HTMLDivElement>(null), at = useRef(''), drop = useRef<(() => void) | null>(null), justDragged = useRef(false);
  useEffect(() => () => drop.current?.(), []);
  const weapon = arsenal?.weapons.find((w) => w.id === tab);
  if (!arsenal || !weapon) return null;
  const known = (id: string | null) => weapon.skills.find((s) => s.id === id && s.unlocked);
  const skill = known(chosen), held = known(dragged), asking = held ?? skill;

  const put = (slot: Slot, id: string) => { request({ type: 'skill', weapon: tab, slot, skillId: id }); setChosen(null); };
  const onKeyDown = (e: KeyboardEvent<HTMLElement>) => {
    const slot = CODES[e.code];
    if (slot === undefined || e.repeat) { menuKeyDown(e, true); return; }
    e.preventDefault();
    if (skill) put(slot, skill.id);
  };

  /** O arrasto vive na janela: soltar fora das teclas não faz nada. */
  const grab = (e: Press, id: string) => {
    justDragged.current = false;
    if (e.button !== 0) return;
    drop.current?.();
    const from = { x: e.clientX, y: e.clientY }, end = new AbortController(), opt = { signal: end.signal };
    let moving = false;
    const stop = () => { end.abort(); drop.current = null; setDragged(null); setOver(null); setTimeout(() => { justDragged.current = false; }); };
    drop.current = stop;
    window.addEventListener('pointermove', (m) => {
      if (!moving && Math.hypot(m.clientX - from.x, m.clientY - from.y) < DRAG_FROM) return;
      if (!moving) { moving = justDragged.current = true; setDragged(id); setChosen(null); }
      // O desenho segue o cursor sem redesenhar a tela.
      at.current = `${m.clientX}px ${m.clientY}px`;
      if (ghost.current) ghost.current.style.translate = at.current;
      setOver(slotUnder(m.clientX, m.clientY));
    }, opt);
    window.addEventListener('pointerup', (u) => {
      const slot = moving ? slotUnder(u.clientX, u.clientY) : null;
      stop();
      if (slot !== null) put(slot, id);
    }, opt);
    window.addEventListener('pointercancel', stop, opt);
    window.addEventListener('blur', stop, opt);
  };
  /** Soltar em cima do mesmo botão ainda gera um clique, que não conta. */
  const click = (act: () => void) => () => { if (justDragged.current) justDragged.current = false; else act(); };

  return (
    <PanelScreen panel="skills" titleId="skills-title" className={held ? 'habilidades arrastando' : 'habilidades'} onKeyDown={onKeyDown}
      aside={held && <div className="fantasma" aria-hidden="true" ref={ghost} style={{ translate: at.current }}><div className="casa acesa"><Icon id={held.icon} /></div></div>}>
      <div className="colunas">
        <div className="recuo armas">
          <p className="sub" aria-hidden="true"><span>Arma</span><span>Proficiência</span></p>
          <div role="tablist" aria-label="Armas" aria-orientation="vertical">
            {arsenal.weapons.map((w) => (
              <button key={w.id} type="button" role="tab" className="linha" aria-selected={w.id === tab} aria-label={`${w.name}, proficiência ${w.level}${w.xpToNext > 0 ? '' : ', máxima'}`} autoFocus={w.id === arsenal.current} onClick={() => { setTab(w.id); setChosen(null); }}>
                <Icon id={w.icon} />
                <span>{w.name}<small>{w.level}</small></span>
                <div className="barra fina brasa" style={{ '--v': w.xpToNext > 0 ? ratio(w.xp, w.xpToNext) : 1 }}><i className="cheia" /></div>
              </button>
            ))}
          </div>
        </div>

        <div className="poderes" role="tabpanel" aria-label={weapon.name}>
          <div className="cartas">
            {weapon.skills.map((s) => <Card key={s.id} skill={s} slot={weapon.loadout.indexOf(s.id)} chosen={s.id === chosen} onGrab={(e) => grab(e, s.id)} onChoose={click(() => setChosen(s.id === chosen ? null : s.id))} />)}
          </div>
          <footer>
            <p aria-live="polite">{asking ? <>Em qual tecla fica <strong>{asking.name}</strong>?</> : 'Escolha uma habilidade e depois a tecla.'}</p>
            <div className="teclas">
              {KEYS.map((k, i) => {
                const slot = i as Slot, here = weapon.skills.find((s) => s.id === weapon.loadout[i]);
                return (
                  <button key={k} type="button" data-vaga={i} className={`casa${asking ? ' alvo' : ''}${over === i ? ' sobre' : ''}${here ? '' : ' vazia'}`} aria-label={`Tecla ${k}: ${here?.name ?? 'vazia'}`}
                    onPointerDown={(e) => { if (here) grab(e, here.id); }} onClick={click(() => { if (skill) put(slot, skill.id); else if (here) setChosen(here.id); })}>
                    {here && <Icon id={here.icon} />}<Key>{k}</Key>
                  </button>
                );
              })}
            </div>
          </footer>
        </div>
      </div>
    </PanelScreen>
  );
}

function Card({ skill: s, slot, chosen, onGrab, onChoose }: { skill: SkillInfo; slot: number; chosen: boolean; onGrab(e: Press): void; onChoose(): void }) {
  return (
    <button type="button" className={s.unlocked ? 'carta' : 'carta presa'} aria-pressed={chosen} disabled={!s.unlocked} onPointerDown={onGrab} onClick={onChoose}>
      <span className={`casa${s.unlocked ? (slot >= 0 ? ' acesa' : '') : ' apagada'}`}><Icon id={s.unlocked ? s.icon : 'lock'} /></span>
      <span><strong>{s.name}</strong>{slot >= 0 && <Key>{KEYS[slot]}</Key>}<small>{s.description}</small></span>
      <span className="custo-tempo">{s.unlocked ? <><b>{s.manaCost > 0 ? `${formatInt(s.manaCost)} mana` : 'Sem custo'}</b>{formatCooldown(s.cooldownMs)} s</> : `Proficiência ${s.unlock}`}</span>
    </button>
  );
}
