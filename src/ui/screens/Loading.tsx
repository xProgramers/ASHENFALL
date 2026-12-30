import { useUi } from '../store';
import { ratio } from '../format';
import { Scene } from '../Scene';

export function Loading() {
  const progress = useUi((s) => Math.round(ratio(s.loadingProgress, 1) * 100));
  return (
    <main className="screen loading">
      <Scene />
      <div className="slab loading-box">
        <h1>Carregando</h1>
        <p>
          Há séculos, um ritual partiu os cinco Santuários e corrompeu o continente. O que restou dos reinos vive entre
          ruínas, e ninguém sabe ao certo como tudo começou.
        </p>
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
