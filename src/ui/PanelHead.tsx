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

/** Abas encostadas no alto do painel: troca de tela sem voltar ao jogo. */
export function PanelHead({ current, titleId, onClose }: { current: Panel; titleId: string; onClose?(): void }) {
  const setPanel = useUi((s) => s.setPanel);
  return (
    <header className="cabeca">
      <h2 id={titleId} className="sr-only">{PANELS.find((p) => p.id === current)?.label}</h2>
      <nav className="abas" aria-label="Telas do personagem">
        {PANELS.map((p) => (
          <button key={p.id} type="button" className="aba" aria-current={p.id === current ? 'page' : undefined} onClick={() => setPanel(p.id)}>{p.label} <Key>{p.key}</Key></button>
        ))}
      </nav>
      <button type="button" className="botao fechar" onClick={onClose ?? (() => setPanel(null))}>Fechar <Key>Esc</Key></button>
    </header>
  );
}
