import { useUi } from '../store';
import { ratio } from '../format';
import { Scene } from '../Scene';
import { FIRST_MAP, isMap, MAPS } from '../../data/world/maps';

export function Loading() {
  const progress = useUi((s) => Math.round(ratio(s.loadingProgress, 1) * 100));
  const id = useUi((s) => s.session?.hero?.map ?? FIRST_MAP), map = MAPS[isMap(id) ? id : FIRST_MAP];
  return (
    <main className="screen loading">
      <Scene />
      <div className="slab loading-box">
        <h1>{map.name}</h1>
        <p>{map.about}</p>
        <p className="help">Níveis {map.levels[0]} a {map.levels[1]}</p>
        <div className="burn" role="progressbar" aria-label="Carregamento" aria-valuenow={progress} aria-valuemin={0} aria-valuemax={100}>
          <i style={{ width: `${progress}%` }} />
        </div>
        <output>{progress}%</output>
      </div>
    </main>
  );
}

export function FatalError({ message }: { message: string }) {
  return (
    <main className="screen loading">
      <Scene />
      <div className="slab loading-box" role="alert">
        <h1>O jogo parou</h1>
        <p>Um erro impediu o jogo de continuar. Recarregue para voltar à tela inicial.</p>
        <pre>{message}</pre>
        <button type="button" className="action primary" autoFocus onClick={() => location.reload()}>Recarregar</button>
      </div>
    </main>
  );
}
