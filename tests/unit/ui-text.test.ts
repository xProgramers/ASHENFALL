import { describe, expect, it } from 'vitest';
import { nameError, normalizeName } from '../../src/ui/name';
import { formatCooldown, formatDuration, formatPool, ratio } from '../../src/ui/format';

describe('nome do personagem', () => {
  it('apara as pontas e reduz espaços', () => {
    expect(normalizeName('  Ana   Clara ')).toBe('Ana Clara');
  });
  it('aceita acentos, números e exatamente 16 caracteres', () => {
    expect(nameError('João 2')).toBeNull();
    expect(nameError('Joa\u0303o')).toBeNull();
    expect(nameError('a'.repeat(16))).toBeNull();
    expect(nameError(`  ${'a'.repeat(16)}  `)).toBeNull();
  });
  it('recusa vazio, longo e símbolos', () => {
    expect(nameError('   ')).toMatch(/Escreva/);
    expect(nameError('a'.repeat(17))).toMatch(/tem 17/);
    expect(nameError('Ana_1')).toMatch(/apenas letras/);
    expect(nameError('<b>')).toMatch(/apenas letras/);
  });
});

describe('números do HUD', () => {
  it('não mostra vida zero enquanto resta alguma', () => {
    expect(formatPool(0.2)).toBe('1');
    expect(formatPool(-3)).toBe('0');
  });
  it('limita proporções e tolera máximo zero', () => {
    expect(ratio(5, 0)).toBe(0);
    expect(ratio(15, 10)).toBe(1);
    expect(ratio(-1, 10)).toBe(0);
  });
  it('mostra décimos só no fim da recarga', () => {
    expect(formatCooldown(0)).toBe('');
    expect(formatCooldown(1240)).toBe('1,3');
    expect(formatCooldown(4200)).toBe('5');
  });
  it('formata duração de efeitos', () => {
    expect(formatDuration(8100)).toBe('9 s');
    expect(formatDuration(75000)).toBe('1:15');
  });
});
