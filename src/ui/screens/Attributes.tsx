import { useRef, useState } from 'react';
import { ATTRIBUTE } from '../../data/balance/attributes';
import { useUi } from '../store';
import { formatInt } from '../format';
import { PanelScreen } from '../pecas';
import { useKeepFocus } from '../useKeepFocus';

export function AttributesScreen() {
  const view = useUi((s) => s.heroView);
  const name = useUi((s) => s.character?.name ?? '');
  const request = useUi((s) => s.request);
  const [asking, setAsking] = useState(false);
  const [rising, setRising] = useState(false);
  const area = useRef<HTMLDivElement>(null);
  useKeepFocus(area, '.atributo button:enabled', '.pontos button:enabled', '.ascensao button');
  if (!view) return null;
  const { freePoints: free, ascension: rise } = view, next = rise.perks[rise.count];

  return (
    <PanelScreen panel="hero" titleId="hero-title" className="atributos">
      <div className="corpo" ref={area}>
        <div className="colunas">
          <section aria-label="Atributos" className="pontos">
            <div className="pe">
              {asking ? (
                <>
                  <p>Devolver os {formatInt(view.spent)} pontos gastos e distribuir de novo? Não custa nada.</p>
                  <div className="escolha">
                    <button type="button" className="botao miudinho" autoFocus onClick={() => { request({ type: 'resetPoints' }); setAsking(false); }}>Devolver pontos</button>
                    <button type="button" className="botao miudinho" onClick={() => setAsking(false)}>Manter</button>
                  </div>
                </>
              ) : (
                <>
                  <p className="livres" aria-live="polite">{free > 0 ? <><strong>{formatInt(free)}</strong> {free === 1 ? 'ponto para distribuir' : 'pontos para distribuir'}</> : `Você ganha ${ATTRIBUTE.pointsPerLevel} pontos por nível.`}</p>
                  <button type="button" className="botao miudinho" disabled={view.spent === 0} onClick={() => setAsking(true)}>Redistribuir pontos</button>
                </>
              )}
            </div>
            <ul className="recuo">
              {view.attributes.map((a) => (
                <li key={a.id} className="atributo">
                  <b>{a.total}</b>
                  <span><strong>{a.name}</strong>{a.gear > 0 && <em>{a.base} + {a.gear} do equipamento</em>}<small>{a.text}</small></span>
                  <button type="button" className="botao quadrado" disabled={free < 1} aria-label={`Mais 1 de ${a.name}`} onClick={() => request({ type: 'spend', attribute: a.id, points: 1 })}>+1</button>
                  <button type="button" className="botao quadrado" disabled={free < 5} aria-label={`Mais 5 de ${a.name}`} onClick={() => request({ type: 'spend', attribute: a.id, points: 5 })}>+5</button>
                </li>
              ))}
            </ul>
          </section>
          <section className="recuo folha" aria-label="Ficha">
            <h3>{name}, nível {view.level}</h3>
            <dl>{view.stats.map((s) => <div key={s.label}><dt>{s.label}</dt><dd>{s.value}</dd></div>)}</dl>
            <p className="sub">Valores com a arma que está na mão. Muitos pontos num atributo só passam a render menos.</p>
          </section>
        </div>
        <hr className="sulco" />
        <section className="ascensao" aria-label="Ascensão">
          <div className="pe">
            <h3>Ascensão {rise.count} de {rise.max}</h3>
            {rising && next ? (
              <div className="escolha">
                <button type="button" className="botao principal" autoFocus onClick={() => { request({ type: 'ascend' }); setRising(false); }}>Ascender agora</button>
                <button type="button" className="botao" onClick={() => setRising(false)}>Ainda não</button>
              </div>
            ) : rise.ready ? <button type="button" className="botao principal" onClick={() => setRising(true)}>Ascender</button>
              : <p className="sub">{rise.count >= rise.max ? 'Você chegou à última ascensão.' : 'No nível 100 você pode recomeçar do nível 1, mais forte e com uma novidade a cada vez.'}</p>}
          </div>
          {rising && next ? (
            <div className="troca">
              <p><strong>Volta ao começo.</strong> Nível 1, sem experiência e com os pontos de atributo por ganhar de novo.</p>
              <p><strong>Fica com você.</strong> Peças, materiais, moedas, missões, proficiência e habilidades.</p>
              <p><strong>Ganha para sempre.</strong> +{rise.attributes} em cada atributo, +{Math.round(rise.xp * 100)}% de experiência e {next.name}: {next.text}</p>
            </div>
          ) : (
            <ol>{rise.perks.map((k, i) => <li key={k.name} className={i < rise.count ? 'aceso' : undefined}><i className={i < rise.count ? 'engaste aceso' : 'engaste'} /><strong>{k.name}</strong>{i < rise.count && <span className="sr-only">, ativo</span>}<p>{k.text}</p></li>)}</ol>
          )}
        </section>
      </div>
    </PanelScreen>
  );
}
