import { useUi } from '../store';
import { ratio } from '../format';
import { Scene } from '../Scene';
import { FIRST_MAP, isMap, MAPS } from '../../data/world/maps';

export function Loading() {
  const progress = useUi((s) => Math.round(ratio(s.loadingProgress, 1) * 100));
  const id = useUi((s) => s.session?.hero?.map ?? FIRST_MAP), map = MAPS[isMap(id) ? id : FIRST_MAP];
  return (
    <main className="screen carregando">
      <Scene calm />
      <div className="espera">
        <h1>{map.name}</h1>
        <p>{map.about}</p>
        <p className="ajuda">Níveis {map.levels[0]} a {map.levels[1]}</p>
        <div className="barra fina brasa" role="progressbar" aria-label="Carregamento" aria-valuenow={progress} aria-valuemin={0} aria-valuemax={100}>
          <i className="cheia" style={{ '--v': progress / 100 }} />
        </div>
      </div>
    </main>
  );
}

export function FatalError({ message }: { message: string }) {
  return (
    <main className="screen carregando">
      <Scene calm />
      <div className="painel parou" role="alert">
        <h1>O jogo parou</h1>
        <p>Um erro impediu o jogo de continuar. Recarregue para voltar à tela inicial.</p>
        <pre className="recuo">{message}</pre>
        <button type="button" className="botao principal" autoFocus onClick={() => location.reload()}>Recarregar</button>
      </div>
    </main>
  );
}
