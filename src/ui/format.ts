const integer = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });

export const formatInt = (n: number): string => integer.format(Math.round(n));

/** Vida nunca aparece como 0 enquanto ainda resta alguma. */
export const formatPool = (n: number): string => integer.format(Math.max(0, Math.ceil(n)));

export const ratio = (value: number, max: number): number =>
  max > 0 && Number.isFinite(value) ? Math.min(1, Math.max(0, value / max)) : 0;

/** Recarga: décimos no último trecho, segundos inteiros antes disso. */
export function formatCooldown(ms: number): string {
  if (ms <= 0) return '';
  return ms < 3000 ? (Math.ceil(ms / 100) / 10).toFixed(1).replace('.', ',') : String(Math.ceil(ms / 1000));
}

export function formatDuration(ms: number): string {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return s < 60 ? `${s} s` : `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}
