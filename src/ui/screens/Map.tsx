import { useLayoutEffect, useRef, useState } from 'react';
import type { MapPin } from '../store';
import { useUi } from '../store';
import { menuKeyDown } from '../menuKeys';
import { PanelHead } from '../PanelHead';

const LEGEND = [['player', 'Você'], ['quest', 'Missão'], ['stone', 'Marco de viagem'], ['npc', 'Morador'], ['portal', 'Passagem']] as const;
const ZOOMS = [1, 1.8, 3];

/** Mapa ilustrado de cada lugar já visitado. Aberto junto de um marco, também é por onde se viaja. */
export function MapScreen() {
  const maps = useUi((s) => s.maps);
  const [picked, setPicked] = useState<string | null>(null);
  const [level, setLevel] = useState(0);
  const view = useRef<HTMLDivElement>(null);
  const map = maps.find((m) => m.id === picked) ?? maps.find((m) => m.here), zoom = ZOOMS[level] ?? 1;
  const player = map?.pins.find((p) => p.kind === 'player'), cx = player?.x ?? 0.5, cy = player?.y ?? 0.5, id = map?.id;
  // Ao aproximar, o jogador fica no meio.
  useLayoutEffect(() => {
    const v = view.current;
    if (v) v.scrollTo(cx * v.scrollWidth - v.clientWidth / 2, cy * v.scrollHeight - v.clientHeight / 2);
  }, [zoom, id, cx, cy]);
  if (!map) return null;
  const travelling = maps.some((m) => m.pins.some((p) => p.warp));
  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-labelledby="map-title" onKeyDown={(e) => menuKeyDown(e, true)}>
      <div className="slab panel map-screen">
        <PanelHead current="map" titleId="map-title" />
        <nav className="map-tabs" aria-label="Lugares">
          {maps.map((m) => <button key={m.id} type="button" className="quest-row" aria-pressed={m.id === map.id} disabled={!m.known} onClick={() => setPicked(m.id)}><span>{m.known ? m.name : 'Lugar desconhecido'}</span><small>{m.levels}{m.here ? '. Você está aqui' : ''}</small></button>)}
          <ul className="legend">{LEGEND.map(([k, label]) => <li key={k}><i className={`pin ${k}`} />{label}</li>)}</ul>
        </nav>
        <div className="map-side">
          <div className="map-tools">
            <p>{travelling ? 'Escolha um marco aceso para viajar até ele, neste mapa ou em outro.' : 'Aperte G junto de um marco aceso para viajar.'}</p>
            <button type="button" className="action" disabled={level === 0} onClick={() => setLevel(level - 1)}>Afastar</button>
            <button type="button" className="action" disabled={level === ZOOMS.length - 1} onClick={() => setLevel(level + 1)}>Aproximar</button>
          </div>
          <div ref={view} className={`map-view${level > 0 ? ' close' : ''}`}>
            <figure style={{ aspectRatio: map.ratio, width: `calc(min(100%, 66vh * ${map.ratio}) * ${zoom})` }}>
              <img src={`assets/world/mini-${map.id}.png`} alt={`Mapa: ${map.name}`} draggable={false} />
              {map.pins.map((p, i) => <Pin key={`${p.kind}-${p.name}-${i}`} pin={p} />)}
            </figure>
          </div>
        </div>
      </div>
    </div>
  );
}

function Pin({ pin: p }: { pin: MapPin }) {
  const request = useUi((s) => s.request);
  const at = { left: `${p.x * 100}%`, top: `${p.y * 100}%` }, { warp } = p;
  if (warp) return <button type="button" className={`pin ${p.kind} warp`} style={at} aria-label={`Viajar: ${p.name}`} onClick={() => request({ type: 'warp', ...warp })}><em>{p.name}</em></button>;
  return <span className={`pin ${p.kind}`} title={p.name} style={at}>{p.kind !== 'player' && p.kind !== 'quest' && <em>{p.name}</em>}</span>;
}
