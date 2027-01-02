import { expect, test, type Page } from '@playwright/test';
import type { GameScene } from '../../src/game/scenes/GameScene';
import type Phaser from 'phaser';
import type { PlayerCommand } from '../../src/sim/types';
import type { WeaponId } from '../../src/shared/types';

declare global { interface Window { __game: Phaser.Game } }

const errors = new WeakMap<Page, string[]>();

test.beforeEach(async ({ page }) => {
  const list: string[] = [];
  errors.set(page, list);
  page.on('console', (m) => { if (m.type() === 'error' || /has no frame|Missing|not found/i.test(m.text())) list.push(m.text()); });
  page.on('pageerror', (e) => list.push(e.message));
  page.on('requestfailed', (r) => list.push(`falhou: ${r.url()}`));
});
test.afterEach(({ page }) => { expect(errors.get(page)).toEqual([]); });

async function enter(page: Page, gender = 'Masculino', classe = 'Guerreiro') {
  await page.goto('/?teste');
  await page.getByRole('button', { name: 'Novo personagem' }).click();
  await page.getByLabel('Nome').fill('Aldren');
  await page.getByText(gender, { exact: true }).click();
  await page.getByText(classe, { exact: true }).click();
  await page.getByRole('button', { name: 'Começar' }).click();
  await expect(page.getByRole('button', { name: 'Começar' })).toBeHidden();
  await page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
}

const read = (page: Page) => page.evaluate(() => {
  const w = (window.__game.scene.getScene('game') as GameScene).sim, p = w.player;
  return { x: p.pos.x, y: p.pos.y, state: p.state, hp: p.hp, maxHp: p.maxHp, time: w.timeMs, projectiles: w.projectiles.size, kills: w.kills };
});

/** Põe um goblin ao lado do jogador, à direita. */
const bringGoblin = (page: Page, dx: number, hp?: number) => page.evaluate(([dx, hp]) => {
  const w = (window.__game.scene.getScene('game') as GameScene).sim, d = w.data.enemies.goblin;
  if (!d) throw new Error('sem goblin');
  const { x, y } = w.player.pos;
  const e = w.spawnEnemy(d, { x: x + (dx as number), y }, { id: 'teste', enemyId: 'goblin', x, y, radius: 300, maxAlive: 0, respawnMs: 1e9 });
  if (hp) e.actor.hp = hp as number;
}, [dx, hp]);

for (const [genero, classe] of [['Masculino', 'Guerreiro'], ['Feminino', 'Mago']] as const) {
  test(`entra no jogo e anda: ${genero}, ${classe}`, async ({ page }) => {
    await enter(page, genero, classe);
    const a = await read(page);
    await page.keyboard.down('KeyD');
    await expect.poll(async () => (await read(page)).x).toBeGreaterThan(a.x + 40);
    await page.keyboard.up('KeyD');
    await expect.poll(async () => (await read(page)).state).toBe('idle');
  });
}

test('perder o foco pausa e solta as teclas; pausar com Esc mantém a tecla segurada', async ({ page }) => {
  await enter(page);
  await page.keyboard.down('KeyD');
  await expect.poll(async () => (await read(page)).state).toBe('moving');
  await page.evaluate(() => window.dispatchEvent(new Event('blur')));
  await expect(page.getByRole('button', { name: 'Continuar' })).toBeVisible();
  await page.keyboard.press('Escape');
  await expect.poll(async () => (await read(page)).state).toBe('idle');
  await page.keyboard.up('KeyD');
  await page.keyboard.down('KeyA');
  await expect.poll(async () => (await read(page)).state).toBe('moving');
  await page.keyboard.press('Escape');
  await expect(page.getByRole('button', { name: 'Continuar' })).toBeVisible();
  await page.keyboard.press('Escape');
  await page.waitForTimeout(300);
  await expect.poll(async () => (await read(page)).state).toBe('moving');
});

test('ataque, esquiva, bloqueio, habilidade e disparo de arco respondem', async ({ page }) => {
  await enter(page);
  await page.mouse.move(900, 330);
  const seen = async (state: string) => expect.poll(async () => (await read(page)).state, { intervals: [20] }).toBe(state);
  await page.mouse.down(); await seen('attacking'); await page.mouse.up(); await seen('idle');
  await page.keyboard.down('Space'); await seen('blocking'); await page.keyboard.up('Space'); await seen('idle');
  await page.mouse.down({ button: 'right' }); await seen('blocking'); await page.mouse.up({ button: 'right' }); await seen('idle');
  await page.keyboard.press('ShiftLeft'); await seen('dodging'); await seen('idle');
  await page.keyboard.press('KeyQ'); await seen('attacking'); await seen('idle');
  // O guerreiro leva espada, martelo e arco.
  await page.keyboard.press('Digit3');
  await page.mouse.down();
  await expect.poll(async () => (await read(page)).projectiles, { intervals: [20] }).toBe(1);
  await page.mouse.up();
});

test('K abre as habilidades, para o jogo e troca a habilidade da tecla', async ({ page }) => {
  await enter(page, 'Feminino', 'Mago');
  await page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.arsenal.unlockAll());
  await page.keyboard.press('KeyK');
  await expect(page.getByRole('heading', { name: 'Habilidades' })).toBeVisible();
  const stopped = (await read(page)).time;
  await page.getByRole('button', { name: /^Meteoro/ }).click();
  await page.keyboard.press('KeyR');
  await expect(page.getByRole('button', { name: 'Tecla R: Meteoro' })).toBeVisible();
  await page.getByRole('tab', { name: /Arco/ }).click();
  await expect(page.getByRole('button', { name: /^Chuva de Flechas/ })).toBeVisible();
  expect((await read(page)).time).toBe(stopped);
  await page.keyboard.press('KeyK');
  await expect(page.getByRole('heading', { name: 'Habilidades' })).toBeHidden();
  await page.keyboard.press('KeyR');
  await expect.poll(() => page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.player.action?.def.id)).toBe('staff.meteor');
});

test('derrota um goblin com a espada', async ({ page }) => {
  await enter(page);
  await bringGoblin(page, 60, 5);
  await page.mouse.move(1000, 330);
  await page.mouse.down();
  await expect.poll(async () => (await read(page)).kills).toBe(1);
  await page.mouse.up();
});

test('pausa congela, morte oferece renascer', async ({ page }) => {
  await enter(page);
  await page.keyboard.press('Escape');
  await expect(page.getByRole('button', { name: 'Continuar' })).toBeVisible();
  const t = (await read(page)).time;
  await page.waitForTimeout(400);
  expect((await read(page)).time).toBe(t);
  await page.keyboard.press('Escape');
  await page.evaluate(() => { (window.__game.scene.getScene('game') as GameScene).sim.player.hp = 1; });
  await bringGoblin(page, 55);
  await expect.poll(async () => (await read(page)).state, { timeout: 30_000 }).toBe('dead');
  const again = page.getByRole('button', { name: /renascer|levantar|voltar/i }).first();
  await expect(again).toBeVisible({ timeout: 30_000 });
  await page.waitForTimeout(1200);
  await page.keyboard.press('Enter');
  await expect.poll(async () => (await read(page)).state).toBe('idle');
  expect((await read(page)).hp).toBe((await read(page)).maxHp);
});

/** Sai pelo menu de pausa e entra de novo, sem recarregar a página. */
async function quitAndReplay(page: Page) {
  await page.keyboard.press('Escape');
  await page.getByRole('button', { name: /título/i }).click();
  await page.getByRole('button', { name: 'Salvar e voltar' }).click();
  await expect(page.locator('#game canvas')).toHaveCount(0);
  // Pelo teclado: um controle de jogo esquecido engoliria o Espaço.
  await page.getByRole('button', { name: 'Novo personagem' }).focus();
  await page.keyboard.press('Space');
  await page.getByLabel('Nome').fill('Bruna');
  await page.getByRole('button', { name: 'Começar' }).click();
  await expect(page.locator('#game canvas')).toHaveCount(1);
  await page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
}

test('voltar ao título e jogar de novo não deixa restos', async ({ page }) => {
  await enter(page);
  const cdp = await page.context().newCDPSession(page);
  const listeners = async () => {
    await cdp.send('HeapProfiler.collectGarbage');
    return ((await cdp.send('Memory.getDOMCounters')) as { jsEventListeners: number }).jsEventListeners;
  };
  await quitAndReplay(page);
  const before = await listeners();
  await page.keyboard.press('F1');
  await expect(page.getByText(/Ajuste de combate/)).toHaveCount(1);
  const foes = () => page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.enemies.size);
  const calm = await foes();
  await page.getByRole('button', { name: /20 goblins/ }).click();
  expect(await foes()).toBe(calm + 20);
  await page.keyboard.press('F1');
  await expect(page.getByText(/Ajuste de combate/)).toHaveCount(0);
  await quitAndReplay(page);
  await quitAndReplay(page);
  const after = await listeners();
  console.log(`ouvintes ${before} → ${after}`);
  expect(after).toBeLessThan(before + 8);
  await page.keyboard.press('Escape');
  await expect(page.getByRole('button', { name: 'Continuar' })).toBeVisible();
});

test('pausar logo após morrer não sobrepõe telas', async ({ page }) => {
  await enter(page);
  await page.evaluate(() => { (window.__game.scene.getScene('game') as GameScene).sim.player.hp = 1; });
  await bringGoblin(page, 55);
  await expect.poll(async () => (await read(page)).state, { timeout: 30_000, intervals: [20] }).toBe('dead');
  await page.keyboard.press('Escape');
  await expect(page.getByRole('button', { name: /renascer|levantar|voltar/i }).first()).toBeVisible({ timeout: 30_000 });
  await expect(page.getByRole('button', { name: 'Continuar' })).toHaveCount(0);
});

test('a criação de personagem funciona em janela baixa', async ({ page }) => {
  await page.setViewportSize({ width: 1024, height: 600 });
  await enter(page);
});

// Cobre a simulação, as vistas e os efeitos de uma partida. Não cobre memória de vídeo.
test('dez minutos de luta simulada, sem desenhar, não acumulam objetos nem memória', async ({ page }) => {
  await page.setViewportSize({ width: 640, height: 360 });
  await enter(page);
  // Roda pelas 80 habilidades: cada uma cria e tem de devolver seus efeitos.
  await page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.arsenal.unlockAll());
  const run = (steps: number) => page.evaluate((steps) => {
    const g = window.__game, s = g.scene.getScene('game') as GameScene, w = s.sim;
    g.loop.stop();
    const input = (s as unknown as { controls: { consume: () => PlayerCommand } }).controls;
    w.data.player.critChance = 0.5;
    const camp = w.map.spawnAreas[0];
    if (!camp) throw new Error('mapa sem inimigos');
    let t = performance.now();
    for (let i = 0; i < steps; i++) {
      // Alterna entre lutar no acampamento e se afastar, para haver mortes e reaparições.
      if (i % 1800 === 0) w.player.pos = { x: camp.x, y: camp.y };
      if (i % 1800 === 1000) w.player.pos = { ...w.map.playerSpawn };
      w.player.hp = w.player.maxHp; w.mana = w.maxMana;
      // As oito armas passam, uma de cada vez, pela tecla 1.
      const ids = Object.keys(w.data.weapons) as WeaponId[], turn = Math.floor(i / 90), weapon = ids[turn % ids.length] ?? 'sword', skill = w.data.weapons[weapon].skills[Math.floor(turn / ids.length) % 10]?.action.id;
      if (i % 90 === 0 && w.arsenal.quick[0] !== weapon) w.setQuick(0, weapon);
      const cast = i % 90 === 10 && w.arsenal.current === weapon && !!skill;
      if (cast && skill) { w.arsenal.equip(weapon, 0, skill); w.controller.onBlocked(); }
      const foe = [...w.enemies.values()].find((e) => e.actor.state !== 'dead' && Math.hypot(e.actor.pos.x - w.player.pos.x, e.actor.pos.y - w.player.pos.y) < 110);
      input.consume = () => ({ move: { x: 0, y: 0 }, aim: foe?.actor.pos ?? { x: 0, y: 0 }, attack: !!foe, block: false, sprint: false, attackPressed: false, dodgePressed: false, targetPressed: false, skillPressed: cast ? 0 : null, weaponPressed: i % 90 === 1 ? 0 : null, potionPressed: null });
      // Atualiza tudo menos o desenho: sem placa de vídeo, desenhar 36 mil quadros levaria muito tempo.
      g.scene.update(t += 1000 / 60, 1000 / 60);
    }
    return { objects: s.children.length, kills: w.kills, heapMb: (performance as unknown as { memory: { usedJSHeapSize: number } }).memory.usedJSHeapSize / 1048576 };
  }, steps);
  await run(1800);
  const cdp = await page.context().newCDPSession(page);
  const heap = async () => { await cdp.send('HeapProfiler.collectGarbage'); return ((await cdp.send('Runtime.getHeapUsage')) as { usedSize: number }).usedSize / 1048576; };
  // As 80 habilidades levam 7200 passos: as duas medidas terminam na mesma habilidade e no mesmo ponto do mapa.
  const before = await run(7200), h0 = await heap();
  const after = await run(28800), h1 = await heap();
  console.log(`abates ${after.kills}, objetos ${before.objects} → ${after.objects}, memória ${h0.toFixed(1)} → ${h1.toFixed(1)} MB`);
  expect(after.kills).toBeGreaterThan(before.kills + 10);
  // Com 28 minutos seguidos o total só oscila entre 391 e 411, conforme os inimigos vivos; um vazamento somaria centenas.
  expect(after.objects).toBeLessThan(before.objects + 30);
  expect(h1 - h0).toBeLessThan(6);
});

const hero = (page: Page) => page.evaluate(() => {
  const w = (window.__game.scene.getScene('game') as GameScene).sim;
  return { level: w.player.level, spent: w.hero.spent.agi, coins: w.inventory.coins, bag: w.inventory.bag.length, helmet: w.inventory.gear.helmet?.uid ?? null, x: Math.round(w.player.pos.x) };
});
/** Deixa cair um item aos pés do jogador, que o recolhe. */
const giveItem = (page: Page, kind: string) => page.evaluate((kind) => {
  const w = (window.__game.scene.getScene('game') as GameScene).sim;
  w.dropAt(w.player.pos, { kind: 'item', item: { uid: w.inventory.newUid(), base: `${kind}-1`, level: 1, rarity: 'common', main: 1, affixes: [] } });
}, kind);

test('recolhe, veste, gasta pontos, fecha a página e continua do mesmo ponto', async ({ page }) => {
  await enter(page, 'Feminino', 'Ladino');
  await giveItem(page, 'helmet');
  await page.evaluate(() => { const w = (window.__game.scene.getScene('game') as GameScene).sim; w.player.level = 4; w.dropAt(w.player.pos, { kind: 'coins', amount: 25 }); });
  await expect.poll(async () => (await hero(page)).coins, { timeout: 20_000 }).toBe(25);
  await expect.poll(async () => (await hero(page)).bag, { timeout: 20_000 }).toBe(1);

  await page.keyboard.press('i');
  await page.locator('.cells button.cell').first().click();
  await page.getByRole('button', { name: 'Vestir' }).click();
  await expect.poll(async () => (await hero(page)).helmet).not.toBeNull();
  await page.keyboard.press('c');
  await page.getByRole('button', { name: 'Mais 5 de Agilidade' }).click();
  await expect.poll(async () => (await hero(page)).spent).toBe(5);
  await page.keyboard.press('Escape');
  await expect(page.locator('.overlay')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await page.getByRole('button', { name: 'Voltar ao título' }).click();
  await page.getByRole('button', { name: 'Salvar e voltar' }).click();
  await expect(page.getByRole('button', { name: /Continuar/ })).toBeVisible();

  await page.reload();
  await page.getByRole('button', { name: /Continuar.*Aldren, nível 4/ }).click();
  await page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
  expect(await hero(page)).toMatchObject({ level: 4, spent: 5, coins: 25, bag: 0 });
  expect((await hero(page)).helmet).not.toBeNull();
});

test('a lista exporta, apaga só depois de confirmar e importa de volta', async ({ page }) => {
  await enter(page);
  await page.keyboard.press('Escape');
  await page.getByRole('button', { name: 'Voltar ao título' }).click();
  await page.getByRole('button', { name: 'Salvar e voltar' }).click();
  await page.getByRole('button', { name: 'Personagens' }).click();
  const [file] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: 'Exportar' }).click()]);
  const path = await file.path();
  await page.getByRole('button', { name: 'Apagar' }).click();
  await page.getByRole('button', { name: 'Manter' }).click();
  await expect(page.getByText('Aldren')).toBeVisible();
  await page.getByRole('button', { name: 'Apagar' }).click();
  await page.getByRole('button', { name: 'Apagar' }).click();
  await expect(page.getByText('Nenhum personagem salvo neste computador.')).toBeVisible();
  await page.locator('input[type=file]').setInputFiles(path);
  await expect(page.getByText('Aldren foi trazido.')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Jogar' })).toBeVisible();
});

/** Põe o jogador num ponto do mapa. */
const goTo = (page: Page, x: number, y: number) => page.evaluate(([x, y]) => {
  const p = (window.__game.scene.getScene('game') as GameScene).sim.player;
  p.pos = { x: x as number, y: y as number }; p.prev = { ...p.pos };
}, [x, y]);
const byNpc = (page: Page, id: string) => page.evaluate((id) => {
  const w = (window.__game.scene.getScene('game') as GameScene).sim, n = w.map.npcs.find((m) => m.id === id);
  if (!n) throw new Error(`sem ${id}`);
  w.player.pos = { x: n.x + 30, y: n.y + 58 }; w.player.prev = { ...w.player.pos };
}, id);

test('aceita uma missão, cumpre e recebe a recompensa', async ({ page }) => {
  await enter(page);
  await byNpc(page, 'maeve');
  await expect(page.getByText('Falar com Maeve')).toBeVisible();
  await page.keyboard.press('KeyG');
  await page.getByRole('button', { name: 'Aceitar missão' }).click();
  await expect(page.getByRole('dialog')).toBeHidden(); // aceitou, a janela sai da frente
  await expect(page.getByRole('list', { name: 'Missões' })).toContainText('0/6');
  await page.evaluate(() => { const q = (window.__game.scene.getScene('game') as GameScene).sim.quests; for (let i = 0; i < 6; i++) q.onKill({ id: 'slime', family: 'slime' }); });
  // Com a missão em andamento, a conversa mostra a fala, e a missão abre ao ser escolhida.
  await page.keyboard.press('KeyG');
  await expect(page.getByText('A fogueira da vila')).toBeVisible();
  await page.getByRole('button', { name: /Água turva/ }).click();
  await expect(page.getByText('Siga o caminho que sobe da vila')).toBeVisible();
  await page.keyboard.press('Escape');
  await page.evaluate(() => { (window.__game.scene.getScene('game') as GameScene).sim.quests.onRead('d-marco'); });
  // Cumprida, o quadro vem sozinho, longe de quem pediu. Deixar para depois não perde nada: fica no diário.
  const box = page.getByRole('dialog', { name: 'Água turva' }), tracker = page.getByRole('list', { name: 'Missões' });
  await expect(box).toBeVisible({ timeout: 30_000 });
  await page.keyboard.press('Escape');
  await expect(box).toBeHidden();
  await expect(tracker).toContainText('Recompensa no diário (J)');
  await page.keyboard.press('KeyJ');
  await page.getByRole('button', { name: 'Recolher recompensa' }).click();
  await expect(page.getByRole('button', { name: /Água turva/ })).toContainText('Concluída');
  // A seguinte se aceita dali mesmo, e a janela sai da frente. De quem mora onde não se esteve, nada aparece.
  await expect(page.getByRole('button', { name: /A roda parada/ })).toContainText('Ilda, nível 4');
  await page.getByRole('button', { name: /A roda parada/ }).click();
  await page.getByRole('button', { name: 'Aceitar missão' }).click();
  await expect(page.getByRole('dialog')).toBeHidden();
  await expect(tracker).toContainText('A roda parada');
});

test('a recompensa espera a luta acabar e se recolhe com uma tecla, sem voltar à vila', async ({ page }) => {
  test.setTimeout(120_000);
  await enter(page);
  await page.evaluate(() => { const w = (window.__game.scene.getScene('game') as GameScene).sim; w.player.maxHp = w.player.hp = 1e6; w.acceptQuest('q-slimes'); });
  await bringGoblin(page, 60, 1e6);
  const fighting = () => page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.hunted);
  await expect.poll(fighting).toBe(true);
  const clock = () => page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.timeMs), from = await clock();
  await page.evaluate(() => { const q = (window.__game.scene.getScene('game') as GameScene).sim.quests; for (let i = 0; i < 6; i++) q.onKill({ id: 'slime', family: 'slime' }); q.onRead('d-marco'); });
  await expect.poll(async () => (await clock()) - from > 2500, { timeout: 60_000 }).toBe(true);
  expect(await fighting()).toBe(true);
  await expect(page.getByRole('dialog')).toBeHidden();
  await page.evaluate(() => { const w = (window.__game.scene.getScene('game') as GameScene).sim; for (const id of [...w.enemies.keys()]) w.enemies.delete(id); w.map.spawnAreas.length = 0; });
  await expect(page.getByRole('dialog', { name: 'Água turva' })).toBeVisible({ timeout: 30_000 });
  const coins = () => page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.inventory.coins), before = await coins();
  await page.keyboard.press('KeyG');
  await expect(page.getByRole('dialog')).toBeHidden();
  expect(await coins() - before).toBe(30);
  await expect(page.getByText(/Ilda.*missão nova/)).toBeVisible();
});

test('X liga e desliga a corrida; o livro só aparece na luta', async ({ page }) => {
  test.setTimeout(120_000);
  await enter(page);
  const running = () => page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.player.sprinting === true);
  await page.keyboard.down('KeyS');
  await page.keyboard.press('KeyX'); await expect.poll(running).toBe(true);
  await page.keyboard.press('KeyX'); await expect.poll(running).toBe(false);
  await page.keyboard.press('KeyX'); await expect.poll(running).toBe(true);
  await page.keyboard.up('KeyS'); await expect.poll(running).toBe(false);
  await page.keyboard.down('KeyW'); await page.waitForTimeout(150); expect(await running()).toBe(false); await page.keyboard.up('KeyW');

  const book = () => page.evaluate(() => { const g = window.__game.scene.getScene('game') as GameScene, v = (g as unknown as { actors: Map<number, { weapon: { visible: boolean } }> }).actors.get(g.sim.player.id); return v?.weapon.visible; });
  await page.evaluate(() => { const { arsenal } = (window.__game.scene.getScene('game') as GameScene).sim; arsenal.quick[2] = 'book'; arsenal.switchTo('book'); });
  await expect.poll(book).toBe(false);
  await page.mouse.move(700, 300); await page.mouse.down(); await expect.poll(book).toBe(true); await page.mouse.up();
  // Guardar conta pelo tempo do jogo, que numa máquina sem placa de vídeo anda bem mais devagar que o relógio.
  const clock = () => page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.timeMs), from = await clock();
  await expect.poll(async () => !(await book()) || (await clock()) - from > 8000, { timeout: 75_000, intervals: [250] }).toBe(true);
  expect(await book()).toBe(false);
});

test('compra poção e arma, vende material', async ({ page }) => {
  await enter(page);
  await page.evaluate(() => { const i = (window.__game.scene.getScene('game') as GameScene).sim.inventory; i.coins = 1000; i.addStack('wolf-pelt', 3); });
  const bag = () => page.evaluate(() => { const i = (window.__game.scene.getScene('game') as GameScene).sim.inventory; return { coins: i.coins, bag: i.bag.length, potions: i.stacks['potion-health'], pelts: i.stacks['wolf-pelt'] ?? 0 }; });
  await byNpc(page, 'ilda');
  await expect(page.getByText('Falar com Ilda')).toBeVisible();
  await page.keyboard.press('KeyG');
  await page.getByRole('button', { name: 'Comprar e vender' }).click();
  await page.getByRole('button', { name: /^5/ }).first().click();
  await expect.poll(bag).toMatchObject({ coins: 930, potions: 8 });
  await page.keyboard.press('Escape');
  await byNpc(page, 'bram');
  await expect(page.getByText('Falar com Bram')).toBeVisible();
  await page.keyboard.press('KeyG');
  await page.getByRole('button', { name: 'Comprar e vender' }).click();
  await page.getByRole('button', { name: /Pele de lobo/ }).click();
  await expect.poll(bag).toMatchObject({ coins: 951, pelts: 0 });
  await page.getByRole('button', { name: /^Comprar \d/ }).click();
  await expect.poll(async () => (await bag()).bag).toBe(1);
});

test('Bram melhora a arma, e o nome e o preço mudam', async ({ page }) => {
  await enter(page);
  await page.evaluate(() => { const i = (window.__game.scene.getScene('game') as GameScene).sim.inventory; i.coins = 30; i.addStack('boar-tusk', 3); });
  await byNpc(page, 'bram');
  await expect(page.getByText('Falar com Bram')).toBeVisible();
  await page.keyboard.press('KeyG');
  await page.getByRole('button', { name: 'Melhorar o que você veste' }).click();
  await page.getByRole('button', { name: 'Melhorar', exact: true }).click();
  await expect(page.getByText(/Gast[ao]s? \+1/).first()).toBeVisible();
  // Gastou tudo: a segunda vez espera moedas e material.
  await expect(page.getByRole('button', { name: 'Melhorar', exact: true })).toBeDisabled();
  expect(await page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.inventory.coins)).toBe(0);
});

test('atravessa para outro mapa, o mapa mostra os dois lugares, e o jogo continua de lá', async ({ page }) => {
  await enter(page);
  const door = await page.evaluate(() => { const d = (window.__game.scene.getScene('game') as GameScene).sim.map.portals[0]; if (!d) throw new Error('sem passagem'); return { x: d.x + d.w / 2, y: d.y + d.h + 40 }; });
  await goTo(page, door.x, door.y);
  await page.keyboard.down('KeyW');
  const map = () => page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.map.id);
  await expect.poll(map, { timeout: 20_000 }).toBe('greenfall-02');
  await page.keyboard.up('KeyW');
  await expect(page.locator('.vitals')).toBeVisible();
  await page.keyboard.press('KeyM');
  await expect(page.getByRole('img', { name: 'Mapa: Campos e Mata do Norte' })).toBeVisible();
  await page.getByRole('button', { name: /Vale de Greenfall/ }).click();
  await expect(page.getByRole('img', { name: 'Mapa: Vale de Greenfall' })).toBeVisible();
  await expect(page.getByRole('button', { name: /Lugar desconhecido/ })).toHaveCount(6);
  await page.reload();
  await page.getByRole('button', { name: /Continuar/ }).click();
  await page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
  expect(await map()).toBe('greenfall-02');
});

test('lê um papel do chão e ele vai para o diário', async ({ page }) => {
  await enter(page);
  await page.evaluate(() => {
    const w = (window.__game.scene.getScene('game') as GameScene).sim, d = w.map.documents.find((x) => x.id === 'd-marco');
    if (!d) throw new Error('sem papel');
    for (const id of [...w.enemies.keys()]) w.enemies.delete(id);
    w.player.pos = { x: d.x, y: d.y + 40 }; w.player.prev = { ...w.player.pos };
  });
  await expect(page.getByText('Ler: Inscrição do marco')).toBeVisible();
  await page.keyboard.press('KeyG');
  await expect(page.getByRole('dialog', { name: 'Inscrição do marco' })).toBeVisible();
  await page.keyboard.press('Escape');
  await page.keyboard.press('KeyJ');
  await expect(page.getByRole('button', { name: /Inscrição do marco/ })).toBeVisible();
});

test('a fenda do salão leva a Mourning, e os quatro mapas abrem com seus inimigos', async ({ page }) => {
  await enter(page);
  const state = () => page.evaluate(() => { const w = (window.__game.scene.getScene('game') as GameScene).sim; return { map: w.map.id as string, enemies: w.enemies.size }; });
  const jump = (to: string, door: string) => page.evaluate(([to, door]) => { const w = (window.__game.scene.getScene('game') as GameScene).sim as unknown as { left: boolean; emit(e: unknown): void }; w.left = true; w.emit({ type: 'portal', to, door }); }, [to, door]);
  await jump('greenfall-04', 'norte');
  await expect.poll(async () => (await state()).map, { timeout: 20_000 }).toBe('greenfall-04');
  // Entra na fenda andando.
  const rift = await page.evaluate(() => { const w = (window.__game.scene.getScene('game') as GameScene).sim; w.player.maxHp = w.player.hp = 1e6; const d = w.map.portals.find((p) => p.id === 'norte'); if (!d) throw new Error('sem fenda'); return { x: d.x + d.w / 2, y: d.y + d.h + 40 }; });
  await goTo(page, rift.x, rift.y);
  await page.keyboard.down('KeyW');
  await expect.poll(async () => (await state()).map, { timeout: 20_000 }).toBe('mourning-01');
  await page.keyboard.up('KeyW');
  for (const [to, door] of [['mourning-02', 'sul'], ['mourning-03', 'norte'], ['mourning-04', 'sul']] as const) {
    await jump(to, door);
    await expect.poll(async () => (await state()).map, { timeout: 20_000 }).toBe(to);
    expect((await state()).enemies).toBeGreaterThan(15);
  }
});

test('a música: inimigo comum não a muda, mini boss e chefe sim, e depois volta ao ambiente', async ({ page }) => {
  // Um som qualquer no lugar das faixas: aqui importa a troca, não a música.
  await page.route('**/assets/audio/musicas.json', (r) => r.fulfill({ json: ['ambiente', 'combate', 'chefe'] }));
  await page.route(/audio\/(ambiente|combate|chefe)\.ogg/, (r) => r.fulfill({ path: 'public/assets/audio/golpes.ogg', contentType: 'audio/ogg' }));
  await enter(page);
  const playing = () => page.evaluate(() => (window as unknown as { __music: { heard: string[] } }).__music.heard.sort().join('+'));
  const alone = () => page.evaluate(() => { const w = (window.__game.scene.getScene('game') as GameScene).sim; for (const id of [...w.enemies.keys()]) w.enemies.delete(id); w.map.spawnAreas.length = 0; w.player.maxHp = w.player.hp = 1e6; });
  await alone();
  await expect.poll(playing, { timeout: 15_000 }).toBe('ambiente');

  const win = async () => {
    await page.mouse.move(900, 360);
    await expect.poll(async () => { await page.mouse.down(); await page.waitForTimeout(150); await page.mouse.up(); return page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.enemies.size === 0 || [...(window.__game.scene.getScene('game') as GameScene).sim.enemies.values()].every((e) => e.actor.state === 'dead')); }, { timeout: 20_000 }).toBe(true);
  };
  const bring = (id: string) => page.evaluate((id) => {
    const w = (window.__game.scene.getScene('game') as GameScene).sim, d = w.data.enemies[id];
    if (!d) throw new Error(`sem ${id}`);
    const { x, y } = w.player.pos;
    w.spawnEnemy(d, { x: x + 70, y }, { id: 'teste', enemyId: id, x, y, radius: 300, maxAlive: 0, respawnMs: 1e9 });
  }, id);
  await bringGoblin(page, 60);
  await expect.poll(() => page.evaluate(() => [...(window.__game.scene.getScene('game') as GameScene).sim.enemies.values()].some((e) => e.fighting))).toBe(true);
  await page.waitForTimeout(1500);
  expect(await playing()).toBe('ambiente');
  await alone();

  await bring('boar-old');
  await expect.poll(playing, { timeout: 10_000 }).toBe('combate');
  await page.evaluate(() => { for (const e of (window.__game.scene.getScene('game') as GameScene).sim.enemies.values()) e.actor.hp = 1; });
  await win();
  // Vencida a luta, ela ainda soa enquanto some; depois só o ambiente.
  expect(await playing()).toBe('combate');
  await expect.poll(playing, { timeout: 25_000 }).toBe('ambiente');

  // Grukk é o fim do vale: um elite que muda no meio da luta tem a música de chefe.
  for (const id of ['goblin-captain', 'aldric']) { await alone(); await bring(id); await expect.poll(playing, { timeout: 10_000 }).toBe('chefe'); }
  await alone();
  await expect.poll(playing, { timeout: 25_000 }).toBe('ambiente');

  await page.keyboard.press('Escape');
  await page.getByRole('button', { name: 'Configurações' }).click();
  await page.getByLabel('Música').fill('0');
  await expect.poll(playing).toBe('');
});
