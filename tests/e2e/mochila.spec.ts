import { expect, test, type Locator, type Page } from '@playwright/test';
import type { GameScene } from '../../src/game/scenes/GameScene';

const errors = new WeakMap<Page, string[]>();
test.beforeEach(async ({ page }) => {
  const list: string[] = [];
  errors.set(page, list);
  page.on('console', (m) => { if (m.type() === 'error') list.push(m.text()); });
  page.on('pageerror', (e) => list.push(e.message));
});
test.afterEach(({ page }) => { expect(errors.get(page)).toEqual([]); });

/** Entra no jogo com peças vestidas e na mochila, e abre a mochila. A mais recente vem primeiro: elmo 104, anel 103, botas 102, luvas 101. */
async function openBag(page: Page) {
  await page.goto('/?teste');
  await page.getByRole('button', { name: 'Novo personagem' }).click();
  await page.getByLabel('Nome').fill('Aldren');
  await page.getByText('Guerreiro', { exact: true }).click();
  await page.getByRole('button', { name: 'Começar' }).click();
  await page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
  await page.evaluate(() => {
    const w = (window.__game.scene.getScene('game') as GameScene).sim, i = w.inventory;
    type Piece = (typeof i.bag)[number];
    const piece = (uid: number, base: string, level: number, affixes: Piece['affixes'] = []): Piece => ({ uid, base: `${base}-1`, level, rarity: affixes.length ? 'uncommon' : 'common', main: 1, affixes });
    w.player.level = 10;
    Object.assign(i.gear, { helmet: piece(90, 'helmet', 2, [{ id: 'vit', roll: 1 }]), chest: piece(91, 'chest', 2), ring1: piece(92, 'ring', 2), ring2: piece(93, 'ring', 3) });
    i.bag.push(piece(101, 'gloves', 4), piece(102, 'boots', 4), piece(103, 'ring', 8), piece(104, 'helmet', 8));
  });
  await page.keyboard.press('i');
  await expect(page.locator('.cells button.cell')).toHaveCount(4);
  await expect(page.locator('.nicho canvas')).toBeVisible();
}
const worn = (page: Page) => page.evaluate(() => {
  const w = (window.__game.scene.getScene('game') as GameScene).sim, g = w.inventory.gear;
  return { helmet: g.helmet?.uid, chest: g.chest?.uid, gloves: g.gloves?.uid, boots: g.boots?.uid, ring1: g.ring1?.uid, ring2: g.ring2?.uid, bag: w.inventory.bag.length, quick: [...w.arsenal.quick] };
});
const cell = (page: Page, name: string) => page.locator(`.cells button.cell[aria-label^="${name}"]`);
const box = async (l: Locator) => { const b = await l.boundingBox(); if (!b) throw new Error('fora da tela'); return b; };
const overlap = (a: { x: number; y: number; width: number; height: number }, b: typeof a) => a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;

for (const size of [{ width: 1920, height: 1080 }, { width: 1280, height: 720 }, { width: 1280, height: 900 }, { width: 1024, height: 640 }]) {
  test(`compara sem cobrir o personagem nem a mochila em ${size.width}x${size.height}`, async ({ page }) => {
    await page.setViewportSize(size);
    await openBag(page);
    const bag = await box(page.locator('.bolsa'));
    for (const part of ['.resumo', '.armas', '.nicho']) expect(overlap(bag, await box(page.locator(part)))).toBe(false);
    const before = await box(page.locator('.tela .painel'));
    await page.locator('.cells button.cell').first().hover();
    const cards = page.locator('.fichas .ficha');
    // Na menor janela pode não sobrar altura para a peça vestida.
    if (size.height > 640) { await expect(cards.filter({ visible: true })).toHaveCount(2); await expect(cards.last()).toContainText('Vestido agora'); }
    await expect(cards.first().locator('.melhor').first()).toBeVisible();
    await expect(cards.first().locator('.pior').first()).toBeVisible();
    for (const card of await cards.filter({ visible: true }).all()) {
      const c = await box(card);
      for (const other of ['.nicho', '.nicho canvas', '.bolsa .grade', '.boneco']) expect(overlap(c, await box(page.locator(other)))).toBe(false);
      expect(c.x + c.width).toBeLessThanOrEqual(size.width);
      expect(c.y + c.height).toBeLessThanOrEqual(size.height);
    }
    expect(await box(page.locator('.tela .painel'))).toEqual(before);

    await page.locator('[data-casa=ring2]').hover();
    await expect(cards).toHaveCount(1);
    expect(overlap(await box(cards.first()), await box(page.locator('.boneco')))).toBe(false);
  });
}

test('veste com clique duplo, botão direito, arrasto e Enter; tira e troca a tecla da arma', async ({ page }) => {
  await openBag(page);
  await page.locator('.cells button.cell').first().dblclick();
  await expect.poll(async () => (await worn(page)).helmet).toBe(104);

  await cell(page, 'Botas').click({ button: 'right' });
  await expect.poll(async () => (await worn(page)).boots).toBe(102);

  // O anel vai para o dedo escolhido, e não para o da melhor troca.
  const ring = page.locator('.cells button.cell[aria-label*="Anel"][aria-label*="nível 8"]');
  const from = await box(ring), to = await box(page.locator('[data-casa=ring2]'));
  await page.mouse.move(from.x + 20, from.y + 20);
  await page.mouse.down();
  await page.mouse.move(to.x + 60, to.y + 60, { steps: 5 });
  await expect(page.locator('.boneco .alvo')).toHaveCount(2);
  await page.mouse.move(to.x + 20, to.y + 20, { steps: 3 });
  await page.mouse.up();
  await expect.poll(async () => { const w = await worn(page); return [w.ring1, w.ring2]; }).toEqual([92, 103]);

  const gloves = page.locator('.cells button.cell[aria-label*="nível 4"]');
  await gloves.focus();
  await page.keyboard.press('Enter');
  expect((await worn(page)).gloves).toBeUndefined();
  await page.keyboard.press('Enter');
  await expect.poll(async () => (await worn(page)).gloves).toBe(101);

  await page.locator('[data-casa=chest]').click();
  await page.getByRole('button', { name: 'Tirar' }).click();
  await expect.poll(async () => (await worn(page)).chest).toBeUndefined();

  await page.locator('[data-casa=bow]').click();
  await page.getByRole('button', { name: /^Tecla 1/ }).click();
  await expect.poll(async () => (await worn(page)).quick[0]).toBe('bow');
  await page.keyboard.press('3');
  await expect.poll(async () => (await worn(page)).quick[2]).toBe('bow');
  await expect(page.locator('[data-casa=bow] kbd')).toHaveText('3');
});

test('desmontar pede confirmação, e a mochila cheia não deixa tirar', async ({ page }) => {
  await openBag(page);
  await page.locator('.cells button.cell').first().focus();
  await page.keyboard.press('Delete');
  await expect(page.getByRole('button', { name: /Desmontar mesmo/ })).toBeVisible();
  expect((await worn(page)).bag).toBe(4);
  await page.keyboard.press('Delete');
  await expect.poll(async () => (await worn(page)).bag).toBe(3);

  await page.evaluate(() => { const i = (window.__game.scene.getScene('game') as GameScene).sim.inventory; i.size = i.bag.length; });
  await page.locator('[data-casa=ring1]').click();
  await page.keyboard.press('i');
  await page.keyboard.press('i');
  await page.locator('[data-casa=ring1]').dblclick();
  await expect(page.getByText('A mochila está cheia.')).toBeVisible();
  expect((await worn(page)).ring1).toBe(92);
});
