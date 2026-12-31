import type { Panel } from './store';
import { useUi } from './store';
import { Key } from './controls';

const PANELS: { id: Panel; label: string; key: string }[] = [
  { id: 'bag', label: 'Mochila', key: 'I' },
  { id: 'hero', label: 'Atributos', key: 'C' },
  { id: 'skills', label: 'Habilidades', key: 'K' },
  { id: 'quests', label: 'Missões', key: 'J' },
  { id: 'map', label: 'Mapa', key: 'M' },
];

/** Cabeçalho comum: troca de tela sem voltar ao jogo. */
export function PanelHead({ current, titleId }: { current: Panel; titleId: string }) {
  const setPanel = useUi((s) => s.setPanel);
  return (
    <header className="panel-head">
      <h2 id={titleId} className="sr-only">{PANELS.find((p) => p.id === current)?.label}</h2>
      <nav aria-label="Telas do personagem">
        {PANELS.map((p) => (
          <button key={p.id} type="button" aria-current={p.id === current ? 'page' : undefined} onClick={() => setPanel(p.id)}>{p.label} <Key>{p.key}</Key></button>
        ))}
      </nav>
      <button type="button" className="action" onClick={() => setPanel(null)}>Fechar <Key>Esc</Key></button>
    </header>
  );
}
