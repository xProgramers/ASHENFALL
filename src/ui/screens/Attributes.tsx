import { useState } from 'react';
import { useUi } from '../store';
import { PanelHead } from '../PanelHead';
import { formatInt } from '../format';
import { menuKeyDown } from '../menuKeys';

export function AttributesScreen() {
  const view = useUi((s) => s.heroView);
  const name = useUi((s) => s.character?.name ?? '');
  const request = useUi((s) => s.request);
  const [asking, setAsking] = useState(false);
  if (!view) return null;
  const { freePoints: free } = view;

  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-labelledby="hero-title" onKeyDown={(e) => menuKeyDown(e, true)}>
      <div className="slab panel attributes-screen">
        <PanelHead current="hero" titleId="hero-title" />
        <div className="attributes-body">
          <section aria-label="Atributos">
            <p className={free > 0 ? 'points some' : 'points'} aria-live="polite">
              <strong>{formatInt(free)}</strong> {free === 1 ? 'ponto para distribuir' : 'pontos para distribuir'}
            </p>
            <ul className="attribute-list">
              {view.attributes.map((a, i) => (
                <li key={a.id}>
                  <b>{a.total}</b>
                  <span><strong>{a.name}</strong>{a.gear > 0 && <em>{a.base} + {a.gear} do equipamento</em>}<small>{a.text}</small></span>
                  <button type="button" className="square" autoFocus={i === 0 && free > 0} disabled={free < 1} aria-label={`Mais 1 de ${a.name}`} onClick={() => request({ type: 'spend', attribute: a.id, points: 1 })}>+1</button>
                  <button type="button" className="square" disabled={free < 5} aria-label={`Mais 5 de ${a.name}`} onClick={() => request({ type: 'spend', attribute: a.id, points: 5 })}>+5</button>
                </li>
              ))}
            </ul>
            {asking ? (
              <div className="ask">
                <p>Devolver os {formatInt(view.spent)} pontos gastos para distribuir de novo?</p>
                <button type="button" className="action primary" autoFocus onClick={() => { request({ type: 'resetPoints' }); setAsking(false); }}>Devolver pontos</button>
                <button type="button" className="action" onClick={() => setAsking(false)}>Manter</button>
              </div>
            ) : <button type="button" className="action" disabled={view.spent === 0} onClick={() => setAsking(true)}>Redistribuir pontos</button>}
          </section>
          <section className="sheet" aria-label="Ficha">
            <h3>{name}, nível {view.level}</h3>
            <dl>{view.stats.map((s) => <div key={s.label}><dt>{s.label}</dt><dd>{s.value}</dd></div>)}</dl>
            <p className="help">Valores com a arma que está na mão. Muitos pontos num atributo só passam a render menos.</p>
          </section>
        </div>
      </div>
    </div>
  );
}
