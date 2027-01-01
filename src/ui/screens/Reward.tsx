import { useRef } from 'react';
import type { QuestView } from '../store';
import { useUi } from '../store';
import { Key } from '../controls';
import { menuKeyDown } from '../menuKeys';
import { useKeepFocus } from '../useKeepFocus';
import { Rewards } from './Journal';

/** Recolhe a recompensa de onde o jogador estiver. Só uma peça precisa de lugar na mochila. */
export function Collect({ quest, bagFull, hint }: { quest: QuestView; bagFull: boolean; hint?: boolean }) {
  const request = useUi((s) => s.request), blocked = bagFull && quest.gear;
  return (
    <>
      <button type="button" className="botao principal" disabled={blocked} onClick={() => request({ type: 'finish', quest: quest.id })}>Recolher recompensa{hint && <> <Key>G</Key></>}</button>
      {blocked && <p className="pior">A mochila está cheia. Abra um espaço para receber a peça.</p>}
    </>
  );
}

/** Aparece sozinha quando uma missão é cumprida e a luta acabou. */
export function RewardScreen() {
  const reward = useUi((s) => s.reward), setPanel = useUi((s) => s.setPanel);
  const area = useRef<HTMLDivElement>(null);
  useKeepFocus(area, '.botao.principal', '.botao');
  if (!reward) return null;
  const { quest } = reward;
  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-labelledby="reward-title" onKeyDown={(e) => menuKeyDown(e, true)}>
      <div className="painel cumprida" ref={area}>
        <header><p className="sub">Missão cumprida</p><h2 id="reward-title">{quest.title}</h2></header>
        <p className="fala">{quest.text}</p>
        <p className="sub quem-fala">{quest.receiver}</p>
        <Rewards quest={quest} />
        {quest.effect && <p className="melhor">{quest.effect}.</p>}
        <div className="acoes">
          <Collect quest={quest} bagFull={reward.bagFull} hint />
          <button type="button" className="botao" onClick={() => setPanel(null)}>Depois <Key>Esc</Key></button>
        </div>
      </div>
    </div>
  );
}
