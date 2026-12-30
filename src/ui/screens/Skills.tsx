import type { KeyboardEvent } from 'react';
import { useState } from 'react';
import type { SkillInfo } from '../store';
import { useUi } from '../store';
import type { WeaponId } from '../../shared/types';
import { Icon } from '../icons';
import { Key } from '../controls';
import { formatCooldown, formatInt, ratio } from '../format';
import { menuKeyDown } from '../menuKeys';

const KEYS = ['Q', 'E', 'R', 'F'] as const;
const CODES: Record<string, 0 | 1 | 2 | 3> = { KeyQ: 0, KeyE: 1, KeyR: 2, KeyF: 3 };

/** Dez habilidades por arma, quatro equipadas. Escolhe a habilidade e depois a tecla. */
export function SkillsScreen() {
  const arsenal = useUi((s) => s.arsenal);
  const close = useUi((s) => s.setSkillsOpen);
  const [tab, setTab] = useState<WeaponId>(arsenal?.current ?? 'sword');
  const [chosen, setChosen] = useState<string | null>(null);
  const weapon = arsenal?.weapons.find((w) => w.id === tab);
  if (!weapon) return null;
  const skill = weapon.skills.find((s) => s.id === chosen && s.unlocked);

  const equip = (slot: 0 | 1 | 2 | 3) => { if (skill) useUi.setState({ equipRequest: { weapon: tab, slot, skillId: skill.id } }); };
  const onKeyDown = (e: KeyboardEvent<HTMLElement>) => {
    const slot = CODES[e.code];
    if (slot !== undefined && !e.repeat) { e.preventDefault(); equip(slot); } else menuKeyDown(e, true);
  };

  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-labelledby="skills-title" onKeyDown={onKeyDown}>
      <div className="slab skills-screen">
        <header className="skills-head">
          <h2 id="skills-title">Habilidades</h2>
          <button type="button" className="action" onClick={() => close(false)}>Fechar <Key>K</Key></button>
        </header>

        <div className="weapon-tabs" role="tablist" aria-label="Armas">
          {arsenal?.weapons.map((w) => (
            <button key={w.id} type="button" role="tab" aria-selected={w.id === tab} autoFocus={w.id === arsenal.current} onClick={() => { setTab(w.id); setChosen(null); }}>
              <Icon id={w.icon} />
              <span>{w.name}</span>
              <small>{w.xpToNext > 0 ? `Proficiência ${w.level}` : `Proficiência ${w.level}, máxima`}</small>
              <i style={{ transform: `scaleX(${w.xpToNext > 0 ? ratio(w.xp, w.xpToNext) : 1})` }} />
            </button>
          ))}
        </div>

        <div className="skill-grid">
          {weapon.skills.map((s) => <Card key={s.id} skill={s} slot={weapon.loadout.indexOf(s.id)} chosen={s.id === chosen} onChoose={() => setChosen(s.id === chosen ? null : s.id)} />)}
        </div>

        <footer className="slots">
          <p aria-live="polite">{skill ? <>Em qual tecla fica <strong>{skill.name}</strong>?</> : 'Escolha uma habilidade para colocar numa tecla.'}</p>
          <div>
            {KEYS.map((k, i) => {
              const held = weapon.skills.find((s) => s.id === weapon.loadout[i]);
              return (
                <button key={k} type="button" className="slot" aria-label={`Tecla ${k}: ${held?.name ?? 'vazia'}`} onClick={() => (skill ? equip(i as 0 | 1 | 2 | 3) : held && setChosen(held.id))}>
                  <Icon id={held?.icon ?? 'lock'} /><Key>{k}</Key>
                </button>
              );
            })}
          </div>
        </footer>
      </div>
    </div>
  );
}

function Card({ skill: s, slot, chosen, onChoose }: { skill: SkillInfo; slot: number; chosen: boolean; onChoose(): void }) {
  return (
    <button type="button" className="skill-card" aria-pressed={chosen} disabled={!s.unlocked} onClick={onChoose}>
      <Icon id={s.unlocked ? s.icon : 'lock'} />
      <span><strong>{s.name}</strong>{slot >= 0 && <Key>{KEYS[slot]}</Key>}<small>{s.description}</small></span>
      <span className="cost">{s.unlocked ? <><em>{s.manaCost > 0 ? `${formatInt(s.manaCost)} mana` : 'Sem custo'}</em>{formatCooldown(s.cooldownMs)} s</> : <>Proficiência {s.unlock}</>}</span>
    </button>
  );
}
