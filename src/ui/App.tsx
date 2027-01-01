import '@fontsource/grenze-gotisch/latin-600.css';
import '@fontsource/grenze/latin-500.css';
import '@fontsource/grenze/latin-600.css';
import '@fontsource/alegreya-sans/latin-400.css';
import '@fontsource/alegreya-sans/latin-500.css';
import '@fontsource/alegreya-sans/latin-700.css';
import './styles.css';
import './theme.css';
import './css/ficha.css';
import './css/inicio.css';
import './css/hud.css';
import './css/mapa.css';
import './css/mochila.css';
import './css/telas.css';
import { useUi } from './store';
import { Title } from './screens/Title';
import { Create } from './screens/Create';
import { FatalError, Loading } from './screens/Loading';
import { Hud } from './hud/Hud';
import { SkillsScreen } from './screens/Skills';
import { BagScreen } from './screens/Bag';
import { AttributesScreen } from './screens/Attributes';
import { DocumentScreen, JournalScreen } from './screens/Journal';
import { MapScreen } from './screens/Map';
import { RewardScreen } from './screens/Reward';
import { TalkScreen } from './screens/Talk';
import { DeathOverlay, PauseMenu } from './screens/Overlays';

export function App() {
  const screen = useUi((s) => s.screen);
  const fatal = useUi((s) => s.fatalError);
  if (fatal !== null) return <FatalError message={fatal} />;
  switch (screen) {
    case 'title': return <Title />;
    case 'create': return <Create />;
    case 'loading': return <Loading />;
    case 'game': return <Game />;
  }
}

function Game() {
  const paused = useUi((s) => s.paused);
  const dead = useUi((s) => s.dead);
  const panel = useUi((s) => s.panel);
  return (
    <>
      <Hud />
      {paused ? <PauseMenu /> : dead ? <DeathOverlay /> : panel === 'skills' ? <SkillsScreen /> : panel === 'bag' ? <BagScreen /> : panel === 'hero' ? <AttributesScreen /> : panel === 'quests' ? <JournalScreen /> : panel === 'map' ? <MapScreen /> : panel === 'talk' ? <TalkScreen /> : panel === 'document' ? <DocumentScreen /> : panel === 'reward' && <RewardScreen />}
    </>
  );
}
