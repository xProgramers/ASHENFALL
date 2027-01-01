import { expect, test, type Page } from '@playwright/test';
import type { GameScene } from '../../src/game/scenes/GameScene';

const errors = new WeakMap<Page, string[]>();
test.beforeEach(({ page }) => {
  const list: string[] = [];
  errors.set(page, list);
  page.on('console', (m) => { if (m.type() === 'error') list.push(m.text()); });
  page.on('pageerror', (e) => list.push(e.message));
});
test.afterEach(({ page }) => { expect(errors.get(page)).toEqual([]); });

async function enter(page: Page, classe = 'Guerreiro') {
  await page.goto('/?teste');
  await page.getByRole('button', { name: 'Novo personagem' }).click();
  await page.getByLabel('Nome').fill('Aldren');
  await page.getByText(classe, { exact: true }).click();
  await page.getByRole('button', { name: 'Começar' }).click();
  await page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
}
const byNpc = (page: Page, id: string) => page.evaluate((id) => {
  const w = (window.__game.scene.getScene('game') as GameScene).sim, n = w.map.npcs.find((m) => m.id === id);
  if (!n) throw new Error(`sem ${id}`);
  w.player.pos = { x: n.x + 30, y: n.y + 58 }; w.player.prev = { ...w.player.pos };
}, id);

test('segue a missão no mapa e para de seguir', async ({ page }) => {
  await enter(page);
  const guide = () => page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.compass.guide?.name ?? null);
  await page.evaluate(() => { const q = (window.__game.scene.getScene('game') as GameScene).sim.quests; q.accept('q-slimes'); });
  await page.keyboard.press('KeyJ');
  await page.getByRole('button', { name: 'Seguir no mapa' }).click();
  await expect.poll(guide).toBe('Água turva');
  await page.getByRole('button', { name: 'Parar de seguir' }).click();
  await expect.poll(guide).toBeNull();
  // Cumprida, a seta some, e no lugar dela o diário oferece a recompensa.
  await page.getByRole('button', { name: 'Seguir no mapa' }).click();
  await page.keyboard.press('Escape');
  await page.evaluate(() => { const q = (window.__game.scene.getScene('game') as GameScene).sim.quests; for (let i = 0; i < 6; i++) q.onKill({ id: 'slime', family: 'slime' }); q.onRead('d-marco'); });
  await page.keyboard.press('KeyJ');
  await expect(page.getByRole('button', { name: 'Recolher recompensa' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Seguir no mapa' })).toBeHidden();
  expect(await guide()).toBeNull();
});

test('arrasta uma habilidade até a tecla; soltar fora não muda nada', async ({ page }) => {
  await enter(page, 'Mago');
  await page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.arsenal.unlockAll());
  await page.keyboard.press('KeyK');
  const drag = async (x: number, y: number) => {
    const from = await page.getByRole('button', { name: /^Meteoro/ }).boundingBox();
    if (!from) throw new Error('sem Meteoro');
    await page.mouse.move(from.x + 60, from.y + 30);
    await page.mouse.down();
    await page.mouse.move(x, y, { steps: 6 });
    await page.mouse.up();
  };
  await drag(5, 5);
  await expect(page.getByRole('button', { name: /^Tecla .: Meteoro/ })).toHaveCount(0);
  const key = await page.getByRole('button', { name: /^Tecla E:/ }).boundingBox();
  if (!key) throw new Error('sem tecla E');
  await drag(key.x + key.width / 2, key.y + key.height / 2);
  await expect(page.getByRole('button', { name: 'Tecla E: Meteoro' })).toBeVisible();
  // Depois do arrasto, um clique volta a escolher.
  await page.getByRole('button', { name: /^Raio em Cadeia/ }).click();
  await expect(page.getByText('Em qual tecla fica Raio em Cadeia?')).toBeVisible();
});

test('a loja diz quanto falta, e a mochila cheia não deixa comprar', async ({ page }) => {
  await enter(page);
  await page.evaluate(() => { const w = (window.__game.scene.getScene('game') as GameScene).sim; w.stock.items.length = 1; w.inventory.coins = 0; });
  await byNpc(page, 'bram');
  await expect(page.getByText('Falar com Bram')).toBeVisible();
  await page.keyboard.press('KeyG');
  await page.getByRole('button', { name: 'Comprar e vender' }).click();
  const buy = page.getByRole('button', { name: /^Comprar \d/ });
  await expect(buy).toBeDisabled();
  const price = Number(((await buy.textContent()) ?? '').replace(/\D/g, ''));
  await expect(page.getByText(`Faltam ${price} moedas.`)).toBeVisible();
  await page.keyboard.press('Escape');
  await page.evaluate(() => {
    const i = (window.__game.scene.getScene('game') as GameScene).sim.inventory;
    i.coins = 5000;
    while (!i.full) i.add({ uid: i.newUid(), base: 'helmet-1', level: 1, rarity: 'common', main: 1, affixes: [] });
  });
  await page.keyboard.press('KeyG');
  await page.getByRole('button', { name: 'Comprar e vender' }).click();
  await expect(page.getByText('A mochila está cheia.')).toBeVisible();
  await expect(buy).toBeDisabled();
});
