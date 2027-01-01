import { useId } from 'react';
import { useUi } from '../store';
import { Mini } from '../pecas';

export function SettingsPanel({ onBack }: { onBack(): void }) {
  const { volume, music, screenShake, damageNumbers, autoGuide, hints } = useUi((s) => s.settings);
  return (
    <>
      <h2>Configurações</h2>
      <h3>Som</h3>
      <Slider name="volume" value={volume} label="Volume geral" autoFocus />
      <Slider name="music" value={music} label="Música" />
      <hr className="sulco" />
      <h3>Na luta</h3>
      <Toggle name="screenShake" on={screenShake} label="Tremor da câmera" hint="A tela treme em golpes fortes" />
      <Toggle name="damageNumbers" on={damageNumbers} label="Números de dano" hint="Mostra o dano sobre quem foi atingido" />
      <hr className="sulco" />
      <h3>Ajuda</h3>
      <Toggle name="autoGuide" on={autoGuide} label="Seta das missões" hint="Ao aceitar uma missão, a seta já mostra o caminho" />
      <Toggle name="hints" on={hints} label="Dicas de começo" hint="Ligar de novo mostra todas outra vez" />
      <hr className="sulco" />
      <button type="button" className="botao" onClick={onBack}>Voltar</button>
    </>
  );
}

function Slider({ name, value, label, autoFocus = false }: { name: 'volume' | 'music'; value: number; label: string; autoFocus?: boolean }) {
  const update = useUi((s) => s.updateSettings);
  const id = useId(), percent = Math.round(value * 100);
  return (
    <div className="ajuste">
      <label htmlFor={id}>{label}</label>
      <output htmlFor={id}>{percent === 0 ? 'Mudo' : `${percent}%`}</output>
      <input
        id={id} type="range" min={0} max={100} step={5} value={percent} autoFocus={autoFocus}
        style={{ '--v': value }}
        onChange={(e) => update({ [name]: e.target.valueAsNumber / 100 })}
      />
    </div>
  );
}

function Toggle({ name, on, label, hint }: { name: 'screenShake' | 'damageNumbers' | 'autoGuide' | 'hints'; on: boolean; label: string; hint: string }) {
  const update = useUi((s) => s.updateSettings);
  const id = useId();
  return (
    <label className="ajuste marcar">
      <input type="checkbox" role="switch" aria-describedby={id} checked={on} onChange={(e) => update({ [name]: e.target.checked, ...(name === 'hints' && e.target.checked ? { taught: [] } : {}) })} />
      <i className="casa">{on && <Mini id="certo" />}</i>
      <span>{label}<small id={id}>{hint}</small></span>
    </label>
  );
}
