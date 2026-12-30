export const NAME_MAX = 16;

/** Une acentos, apara as pontas e reduz espaços repetidos. */
export function normalizeName(raw: string): string {
  return raw.normalize('NFC').trim().replace(/\s+/g, ' ');
}

/** Mensagem de erro em português, ou null quando o nome serve. */
export function nameError(raw: string): string | null {
  const name = normalizeName(raw);
  if (name === '') return 'Escreva um nome para o personagem.';
  if (!/^[\p{L}\p{N} ]+$/u.test(name)) return 'Use apenas letras, números e espaços.';
  const length = [...name].length;
  if (length > NAME_MAX) return `Use no máximo ${NAME_MAX} caracteres. Este nome tem ${length}.`;
  return null;
}
