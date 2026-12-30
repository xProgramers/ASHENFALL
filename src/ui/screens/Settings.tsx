import { useId } from 'react';
import type { Settings } from '../store';
import { useUi } from '../store';

export function SettingsPanel({ onBack }: { onBack(): void }) {
  const { volume, screenShake, damageNumbers } = useUi((s) => s.settings);
  const update = useUi((s) => s.updateSettings);
  const id = useId();
  const percent = Math.round(volume * 100);
  return (
    <>
      <h2>Configurações</h2>
      <div className="setting">
        <label htmlFor={id}>Volume</label>
        <output htmlFor={id}>{percent === 0 ? 'Mudo' : `${percent}%`}</output>
        <input
          id={id} type="range" min={0} max={100} step={5} value={percent} autoFocus
          style={{ '--fill': `${percent}%` }}
          onChange={(e) => update({ volume: e.target.valueAsNumber / 100 })}
        />
      </div>
      <Toggle name="screenShake" on={screenShake} label="Tremor da câmera" hint="A tela treme em golpes fortes" />
      <Toggle name="damageNumbers" on={damageNumbers} label="Números de dano" hint="Mostra o dano sobre quem foi atingido" />
      <button type="button" className="action" onClick={onBack}>Voltar</button>
    </>
  );
}

function Toggle({ name, on, label, hint }: { name: keyof Omit<Settings, 'volume'>; on: boolean; label: string; hint: string }) {
  const update = useUi((s) => s.updateSettings);
  const id = useId();
  return (
    <label className="setting toggle">
      <span>{label}<small id={id}>{hint}</small></span>
      <input type="checkbox" role="switch" aria-describedby={id} checked={on} onChange={(e) => update({ [name]: e.target.checked })} />
    </label>
  );
}
