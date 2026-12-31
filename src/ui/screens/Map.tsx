import { useState } from 'react';
import { useUi } from '../store';
import { menuKeyDown } from '../menuKeys';
import { PanelHead } from '../PanelHead';

const LEGEND = [['player', 'Você'], ['quest', 'Missão'], ['npc', 'Morador'], ['portal', 'Passagem']] as const;

/** Mapa ilustrado de cada lugar já visitado. */
export function MapScreen() {
  const maps = useUi((s) => s.maps);
  const [picked, setPicked] = useState<string | null>(null);
  const map = maps.find((m) => m.id === picked) ?? maps.find((m) => m.here);
  if (!map) return null;
  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-labelledby="map-title" onKeyDown={(e) => menuKeyDown(e, true)}>
      <div className="slab panel map-screen">
        <PanelHead current="map" titleId="map-title" />
        <nav className="map-tabs" aria-label="Lugares">
          {maps.map((m) => <button key={m.id} type="button" className="quest-row" aria-pressed={m.id === map.id} disabled={!m.known} onClick={() => setPicked(m.id)}><span>{m.known ? m.name : 'Lugar desconhecido'}</span><small>{m.levels}{m.here ? '. Você está aqui' : ''}</small></button>)}
          <ul className="legend">{LEGEND.map(([k, label]) => <li key={k}><i className={`pin ${k}`} />{label}</li>)}</ul>
        </nav>
        <div className="map-view">
          <figure style={{ aspectRatio: map.ratio, width: `min(100%, calc(74vh * ${map.ratio}))` }}>
            <img src={`assets/world/mini-${map.id}.png`} alt={`Mapa: ${map.name}`} draggable={false} />
            {map.pins.map((p, i) => <span key={`${p.kind}-${p.name}-${i}`} className={`pin ${p.kind}`} title={p.name} style={{ left: `${p.x * 100}%`, top: `${p.y * 100}%` }}>{p.kind !== 'player' && p.kind !== 'quest' && <em>{p.name}</em>}</span>)}
          </figure>
        </div>
      </div>
    </div>
  );
}
