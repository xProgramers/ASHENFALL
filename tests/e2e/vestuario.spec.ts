import { existsSync } from 'node:fs';
import { expect, test, type Page } from '@playwright/test';
import type { GameScene } from '../../src/game/scenes/GameScene';

test.skip(!existsSync('public/assets/wardrobe/hero-m/torso-2b.ves'), 'as folhas do vestuário ainda não foram geradas');
// Parado, o personagem da mochila fica num quadro só: dá para comparar.
test.use({ contextOptions: { reducedMotion: 'reduce' } });

const errors = new WeakMap<Page, string[]>();
test.beforeEach(({ page }) => {
  const list: string[] = [];
  errors.set(page, list);
  page.on('console', (m) => { if (m.type() === 'error' || m.text().startsWith('Vestuário')) list.push(m.text()); });
  page.on('pageerror', (e) => list.push(e.message));
});
test.afterEach(({ page }) => { expect(errors.get(page)).toEqual([]); });

const inBag = (page: Page) => page.evaluate(() => document.querySelector<HTMLCanvasElement>('.nicho canvas')?.toDataURL() ?? null);
/** Corpo, pernas e espada que o jogo desenha agora, e quantas texturas do vestuário existem. */
const inGame = (page: Page) => page.evaluate(() => {
  const s = window.__game.scene.getScene('game') as GameScene;
  const shot = (layer: string) => {
    const used = new Set(s.children.list.flatMap((o) => { const k = (o as Phaser.GameObjects.Sprite).texture?.key; return k?.startsWith(`roupa-${layer}-`) ? [k] : []; }));
    if (used.size !== 1) return `${used.size} texturas em uso`;
    const f = s.textures.getFrame([...used][0] as string, 'idle/S/00'), c = document.createElement('canvas');
    if (!f) return 'sem quadro';
    c.width = f.cutWidth; c.height = f.cutHeight;
    c.getContext('2d')?.drawImage(f.source.image as HTMLCanvasElement, -f.cutX, -f.cutY);
    return c.toDataURL();
  };
  return { body: shot('body'), legs: shot('legs'), sword: shot('sword'), textures: s.textures.getTextureKeys().filter((k) => k.startsWith('roupa-')).length };
});

test('vestir uma peça muda o personagem na mochila e no jogo, e tirar desfaz', async ({ page }) => {
  await page.goto('/?teste');
  await page.getByRole('button', { name: 'Novo personagem' }).click();
  await expect(page.locator('.palco canvas')).toBeVisible();
  await page.getByLabel('Nome').fill('Aldren');
  await page.getByRole('button', { name: 'Começar' }).click();
  await page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
  await page.evaluate(() => {
    const w = (window.__game.scene.getScene('game') as GameScene).sim;
    w.player.level = 10;
    w.inventory.bag.push({ uid: 101, base: 'chest-2', level: 4, rarity: 'uncommon', main: 1, affixes: [] }, { uid: 102, base: 'sword-3', level: 4, rarity: 'rare', main: 1, affixes: [] });
  });
  await page.keyboard.press('i');
  await expect(page.locator('.nicho canvas')).toBeVisible();
  await expect.poll(async () => (await inGame(page)).textures).toBe(10);
  const bag = await inBag(page), game = await inGame(page);
  expect(game.body).toMatch(/^data:/); expect(game.legs).toMatch(/^data:/);

  await page.locator('.cells button.cell[aria-label^="Cota"]').dblclick();
  await expect.poll(() => inBag(page)).not.toBe(bag);
  await expect.poll(async () => (await inGame(page)).body).not.toBe(game.body);
  expect((await inGame(page)).legs).toBe(game.legs);

  await page.locator('[data-casa=chest]').click();
  await page.getByRole('button', { name: 'Tirar' }).click();
  await expect.poll(() => inBag(page)).toBe(bag);
  await expect.poll(async () => (await inGame(page)).body).toBe(game.body);
  // As texturas antigas foram soltas.
  await expect.poll(async () => (await inGame(page)).textures).toBe(10);

  // Trocar de arma muda só a arma, no jogo e na mochila.
  const old = await inGame(page);
  await page.locator('.cells button.cell[aria-label^="Espada"]').dblclick();
  await expect.poll(() => inBag(page)).not.toBe(bag);
  await expect.poll(async () => (await inGame(page)).sword).not.toBe(old.sword);
  const armed = await inGame(page);
  expect(armed.sword).toMatch(/^data:/); expect(armed.body).toBe(old.body); expect(armed.legs).toBe(old.legs);
  await expect.poll(async () => (await inGame(page)).textures).toBe(10);
});
