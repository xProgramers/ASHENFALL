import { describe, expect, it } from 'vitest';
import { NPCS, type NpcLine } from '../../src/data/world/npcs';
import { QUESTS } from '../../src/data/world/quests';
import { linesNow, pickLine, SmallTalk } from '../../src/sim/quests/SmallTalk';

const VALE = ['maeve', 'bram', 'ilda', 'tobin'];
/** Missões do vale já combinadas; enquanto não entram em `QUESTS`, as falas podem citá-las. */
const COMBINADAS = ['q-slimes', 'q-orchard', 'q-mill', 'q-goblins', 'q-quarry', 'q-spring', 'q-casco', 'q-tower', 'q-trail', 'q-iron', 'q-hold', 'q-arrows', 'q-food', 'q-grukk', 'c-goblins', 'c-slimes'];
const falas = (l: NpcLine) => [l.text].flat();
const em = (done: string[] = [], active: string[] = []) => ({ done: new Set(done), active: new Set(active) });
const moradores = Object.values(NPCS), doVale = moradores.filter((n) => VALE.includes(n.id));

const LINHAS: NpcLine[] = [
  { text: ['a', 'b'] },
  { during: 'm1', text: 'no meio 1' },
  { during: 'm2', text: 'no meio 2' },
  { after: 'm1', text: ['c', 'd'] },
  { after: 'm3', text: 'e' },
];

describe('o que o morador pode dizer', () => {
  it('fica na última etapa alcançada, mesmo que uma do meio tenha sido pulada', () => {
    expect(linesNow(LINHAS, em())).toEqual(['a', 'b']);
    expect(linesNow(LINHAS, em(['m1']))).toEqual(['c', 'd']);
    expect(linesNow(LINHAS, em(['m3']))).toEqual(['e']);
  });
  it('a missão em andamento vem primeiro, e some quando é entregue', () => {
    expect(linesNow(LINHAS, em([], ['m1']))).toEqual(['no meio 1', 'a', 'b']);
    expect(linesNow(LINHAS, em(['m3'], ['m1', 'm2']))).toEqual(['no meio 2', 'no meio 1', 'e']);
    expect(linesNow(LINHAS, em(['m1']))).not.toContain('no meio 1');
  });
  it('`after` e `during` juntos pedem as duas coisas', () => {
    const l: NpcLine[] = [{ text: 'a' }, { after: 'x', during: 'y', text: 'b' }];
    expect(linesNow(l, em([], ['y']))).toEqual(['a']);
    expect(linesNow(l, em(['x'], ['y']))).toEqual(['b', 'a']);
  });
});

describe('alternância das falas', () => {
  it('escolhe a primeira não ouvida e depois a mais antiga', () => {
    expect(pickLine(['a', 'b'], [])).toBe('a');
    expect(pickLine(['a', 'b'], ['a'])).toBe('b');
    expect(pickLine(['a', 'b', 'c'], ['b', 'c', 'a'])).toBe('b');
    expect(pickLine([], ['a'])).toBe('');
  });
  it('não muda enquanto a conversa está aberta e muda na seguinte', () => {
    const chat = new SmallTalk(), fala = () => { chat.start('eu'); const t = chat.line('bram', ['a', 'b', 'c']); for (let i = 0; i < 50; i++) expect(chat.line('bram', ['a', 'b', 'c'])).toBe(t); return t; };
    expect([1, 2, 3, 4, 5].map(fala)).toEqual(['a', 'b', 'c', 'a', 'b']);
  });
  it('a novidade passa na frente do que já foi ouvido', () => {
    const chat = new SmallTalk();
    chat.start('eu'); expect(chat.line('bram', ['a', 'b'])).toBe('a');
    chat.start('eu'); expect(chat.line('bram', ['novo', 'a', 'b'])).toBe('novo');
  });
  it('aceitar missão no meio da conversa não troca a fala; entregar a missão de que ela falava troca', () => {
    const chat = new SmallTalk();
    chat.start('eu');
    const antes = chat.line('x', linesNow(LINHAS, em()));
    expect(chat.line('x', linesNow(LINHAS, em([], ['m1'])))).toBe(antes);
    chat.start('eu');
    expect(chat.line('x', linesNow(LINHAS, em([], ['m1'])))).toBe('no meio 1');
    expect(chat.line('x', linesNow(LINHAS, em(['m1'])))).toBe('c');
  });
  it('cada morador tem a sua vez, e outro personagem começa do início', () => {
    const chat = new SmallTalk();
    chat.start('eu'); chat.line('bram', ['a', 'b']);
    chat.start('eu'); expect(chat.line('ilda', ['a', 'b'])).toBe('a');
    chat.start('eu'); expect(chat.line('bram', ['a', 'b'])).toBe('b');
    chat.start('outra'); expect(chat.line('bram', ['a', 'b'])).toBe('a');
  });
});

describe('texto das falas', () => {
  it('todo morador tem o que dizer desde o começo', () => {
    for (const n of moradores) expect(linesNow(n.lines, em()).length, n.id).toBeGreaterThan(0);
  });
  it('só cita missões que existem ou estão combinadas', () => {
    for (const n of moradores) for (const id of n.lines.flatMap((l) => [l.after, l.during])) if (id) expect(!!QUESTS[id] || COMBINADAS.includes(id), `${n.id}: ${id}`).toBe(true);
  });
  it('não repete nenhuma fala, nem entre moradores', () => {
    const todas = moradores.flatMap((n) => n.lines.flatMap(falas));
    expect(new Set(todas).size).toBe(todas.length);
  });
  it('cabe na caixa: até 160 caracteres, sem exclamações', () => {
    for (const n of doVale) for (const t of n.lines.flatMap(falas)) { expect(t.length, t).toBeLessThanOrEqual(160); expect(t.length, t).toBeGreaterThan(0); expect(t, t).not.toContain('!'); }
  });
  it('no vale, toda etapa tem ao menos duas falas: ninguém repete a mesma duas vezes seguidas', () => {
    for (const n of doVale) for (const l of n.lines) if (!l.during) expect(falas(l).length, `${n.id}: ${l.after ?? 'começo'}`).toBeGreaterThanOrEqual(2);
  });
  it('Aldric e o forte não aparecem antes da hora', () => {
    for (const n of doVale) for (const l of n.lines) if (l.after !== 'q-shields' && l.after !== 'q-aldric') for (const t of falas(l)) expect(t).not.toMatch(/aldric|\b(o|no|do|ao) forte\b|cavaleiro/i);
  });
});
