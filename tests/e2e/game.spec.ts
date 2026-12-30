import { expect, test, type Page } from '@playwright/test';
import type { GameScene } from '../../src/game/scenes/GameScene';
import type Phaser from 'phaser';

declare global { interface Window { __game: Phaser.Game } }

const errors = new WeakMap<Page, string[]>();

test.beforeEach(async ({ page }) => {
  const list: string[] = [];
  errors.set(page, list);
  page.on('console', (m) => { if (m.type() === 'error') list.push(m.text()); });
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
  const e = w.spawnEnemy(d, { x: w.player.pos.x + (dx as number), y: w.player.pos.y });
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

test('perder o foco com a tecla apertada para o personagem', async ({ page }) => {
  await enter(page);
  await page.keyboard.down('KeyD');
  await expect.poll(async () => (await read(page)).state).toBe('moving');
  await page.evaluate(() => window.dispatchEvent(new Event('blur')));
  await expect.poll(async () => (await read(page)).state).toBe('idle');
});

test('ataque, esquiva, bloqueio, Estocada e projétil respondem', async ({ page }) => {
  await enter(page);
  await page.mouse.move(900, 330);
  const seen = async (state: string) => expect.poll(async () => (await read(page)).state, { intervals: [20] }).toBe(state);
  await page.mouse.down(); await seen('attacking'); await page.mouse.up(); await seen('idle');
  await page.keyboard.down('ShiftLeft'); await seen('blocking'); await page.keyboard.up('ShiftLeft'); await seen('idle');
  await page.mouse.down({ button: 'right' }); await seen('blocking'); await page.mouse.up({ button: 'right' }); await seen('idle');
  await page.keyboard.press('Space'); await seen('dodging'); await seen('idle');
  await page.keyboard.press('KeyQ'); await seen('attacking'); await seen('idle');
  await page.keyboard.press('KeyE');
  await expect.poll(async () => (await read(page)).projectiles, { intervals: [20] }).toBe(1);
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
  await page.waitForTimeout(2500);
  await page.keyboard.press('Enter');
  await expect.poll(async () => (await read(page)).state).toBe('idle');
  expect((await read(page)).hp).toBe((await read(page)).maxHp);
});

test('voltar ao título e jogar de novo não deixa restos', async ({ page }) => {
  await enter(page);
  await page.keyboard.press('Escape');
  await page.getByRole('button', { name: /título/i }).click();
  await expect(page.locator('#game canvas')).toHaveCount(0);
  await page.getByRole('button', { name: 'Novo personagem' }).click();
  await page.getByLabel('Nome').fill('Bruna');
  await page.getByRole('button', { name: 'Começar' }).click();
  await expect(page.locator('#game canvas')).toHaveCount(1);
  await page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
});
