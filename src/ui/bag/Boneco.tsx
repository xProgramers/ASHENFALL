import { useRef, useState, type ReactNode } from 'react';
import type { SlotId } from '../../shared/types';
import { WEAPON_IDS } from '../../shared/types';
import { useUi, type HeroView } from '../store';
import { HeroFigure } from '../HeroPreview';

const LEFT: SlotId[] = ['helmet', 'amulet', 'chest', 'gloves'], RIGHT: SlotId[] = ['ring1', 'ring2', 'pants', 'boots'];
/** Quanto o cursor anda para o personagem girar um oitavo de volta. */
const TURN_PX = 36;

/** O personagem com a arma na mão, as peças em volta, os três números que resumem e as oito armas. `place` desenha cada casa. */
export function Boneco({ view, place }: { view: HeroView; place(slot: SlotId): ReactNode }) {
  const who = useUi((s) => s.character);
  const [turn, setTurn] = useState(0);
  const pull = useRef<{ x: number; turn: number; moved: boolean } | null>(null);
  const stat = (label: string) => view.stats.find((s) => s.label === label)?.value ?? '';
  return (
    <section className="boneco" aria-label="Equipamento">
      <div className="pecas">{LEFT.map(place)}</div>
      <div className="nicho recuo">
        <button type="button" className="girar" aria-label="Girar o personagem"
          onPointerDown={(e) => { if (e.button !== 0) return; pull.current = { x: e.clientX, turn, moved: false }; e.currentTarget.setPointerCapture(e.pointerId); }}
          onPointerMove={(e) => {
            const p = pull.current;
            if (!p || !(e.buttons & 1)) return;
            const steps = Math.round((e.clientX - p.x) / TURN_PX);
            if (steps !== 0) p.moved = true;
            setTurn(p.turn - steps);
          }}
          onClick={() => { if (!pull.current?.moved) setTurn((t) => t + 1); pull.current = null; }}
          onKeyDown={(e) => { if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return; e.preventDefault(); e.stopPropagation(); setTurn((t) => t + (e.key === 'ArrowLeft' ? 1 : -1)); }}>
          <span className="chao" />
          {who && <span className="pes"><HeroFigure gender={who.gender} look={view.look} weapon={view.current} turn={turn} /></span>}
        </button>
        <h3>{who?.name}</h3>
        <p className="sub">Nível {view.level}{view.ascension.count > 0 && `, ascensão ${view.ascension.count}`}</p>
      </div>
      <div className="pecas">{RIGHT.map(place)}</div>
      <div className="base">
        <div><h3>Armas</h3><div className="armas">{WEAPON_IDS.map(place)}</div></div>
        <dl className="resumo">{['Poder', 'Vida', 'Defesa'].map((l) => <div key={l}><dt>{l}</dt><dd>{stat(l)}</dd></div>)}</dl>
      </div>
    </section>
  );
}
