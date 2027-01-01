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

const ready = (page: Page) => page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
async function openMap(page: Page) {
  await page.goto('/?teste');
  await page.getByRole('button', { name: 'Novo personagem' }).click();
  await page.getByLabel('Nome').fill('Aldren');
  await page.getByText('Masculino', { exact: true }).click();
  await page.getByText('Guerreiro', { exact: true }).click();
  await page.getByRole('button', { name: 'Começar' }).click();
  await ready(page);
  await page.keyboard.press('KeyM');
  await expect(page.getByRole('img', { name: 'Mapa: Vale de Greenfall' })).toBeVisible();
}
const compass = (page: Page) => page.evaluate(() => { const c = (window.__game.scene.getScene('game') as GameScene).sim.compass; return { names: c.markers.map((m) => m.name), kinds: c.markers.map((m) => m.kind as string), goal: c.guide?.name ?? null }; });
const world = (page: Page) => page.locator('.mundo').evaluate((e) => { const m = new DOMMatrix(getComputedStyle(e).transform); return { x: m.e, y: m.f, w: e.clientWidth }; });
/** Um ponto da vista, de 0 a 1. */
async function at(page: Page, x: number, y: number) {
  const b = await page.locator('.vista').boundingBox();
  if (!b) throw new Error('sem mapa');
  return { x: b.x + b.width * x, y: b.y + b.height * y };
}

test('o mapa aproxima com a roda e as teclas, arrasta, anda com as setas e volta para o jogador', async ({ page }) => {
  await openMap(page);
  const zoom = page.getByLabel('Aproximação');
  await expect(zoom).toHaveText('100%');
  const start = await world(page), p = await at(page, 0.6, 0.4);
  await page.mouse.move(p.x, p.y);
  await page.mouse.wheel(0, -120);
  await expect(zoom).toHaveText('125%');
  expect((await world(page)).w).toBeGreaterThan(start.w);
  await page.keyboard.press('-');
  await expect(zoom).toHaveText('100%');
  await page.getByRole('button', { name: 'Aproximar', exact: true }).click();
  await expect(zoom).toHaveText('125%');
  // Mais perto, para haver mapa a andar para todos os lados.
  for (let i = 0; i < 4; i++) await page.keyboard.press('+');
  await expect(zoom).toHaveText('305%');

  await page.keyboard.press('Home');
  const home = await world(page);
  await page.mouse.move(p.x, p.y);
  await page.mouse.down();
  await page.mouse.move(p.x - 60, p.y + 50, { steps: 4 });
  await page.mouse.up();
  await expect.poll(() => world(page)).toMatchObject({ x: home.x - 60, y: home.y + 50 });
  // Arrastar não marca.
  await expect(page.getByLabel('Nome do ponto')).toBeHidden();
  await page.keyboard.press('ArrowRight');
  await expect.poll(() => world(page)).toMatchObject({ x: home.x - 140, y: home.y + 50 });
  await page.getByRole('button', { name: 'Centrar em mim' }).click();
  await expect.poll(() => world(page)).toMatchObject({ x: home.x, y: home.y });
});

test('marca com nome, segue, muda, continua depois de salvar e recarregar, e remove', async ({ page }) => {
  await openMap(page);
  await expect(page.getByText('Clique no mapa para marcar um ponto.')).toBeVisible();
  const p = await at(page, 0.6, 0.75), field = page.getByLabel('Nome do ponto');
  // Esc desiste do ponto, mas o mapa continua aberto; as letras do nome não abrem outras telas.
  await page.mouse.click(p.x, p.y);
  await expect(field).toBeFocused();
  await page.keyboard.type('mkij');
  await page.keyboard.press('Escape');
  await expect(field).toBeHidden();
  await expect(page.getByRole('img', { name: 'Mapa: Vale de Greenfall' })).toBeVisible();
  expect((await compass(page)).names).toEqual([]);

  await page.mouse.click(p.x, p.y);
  await field.fill('Cogumelos raros');
  await page.getByRole('button', { name: 'Erva' }).click();
  await page.getByRole('button', { name: 'Marcar e seguir' }).click();
  expect(await compass(page)).toEqual({ names: ['Cogumelos raros'], kinds: ['herb'], goal: 'Cogumelos raros' });
  await expect(page.locator('.aro')).toHaveCount(1);
  await expect(page.locator('.mundo line').first()).toBeAttached();

  const row = page.getByRole('button', { name: /^Seu ponto:/ });
  await row.click();
  await field.fill('Só cogumelos');
  await page.getByRole('button', { name: 'Perigo' }).click();
  await page.getByRole('button', { name: 'Parar de seguir' }).click();
  expect(await compass(page)).toEqual({ names: ['Só cogumelos'], kinds: ['danger'], goal: null });
  await row.click();
  await page.getByRole('button', { name: 'Seguir', exact: true }).click();
  expect((await compass(page)).goal).toBe('Só cogumelos');

  await page.keyboard.press('Escape');
  await expect(page.locator('.overlay')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await page.getByRole('button', { name: 'Voltar ao título' }).click();
  await page.getByRole('button', { name: 'Salvar e voltar' }).click();
  await expect(page.getByRole('button', { name: /Continuar/ })).toBeVisible();
  await page.reload();
  await page.getByRole('button', { name: /Continuar/ }).click();
  await ready(page);
  await page.keyboard.press('KeyM');
  await expect(page.getByRole('button', { name: 'Seu ponto: Só cogumelos. Seguindo' })).toBeVisible();
  await page.getByRole('button', { name: /^Seu ponto:/ }).click();
  await page.getByRole('button', { name: 'Remover' }).click();
  expect(await compass(page)).toEqual({ names: [], kinds: [], goal: null });
  await expect(page.getByText('0 de 60')).toBeVisible();
});

test('o botão direito segue um lugar, e de novo no destino para; Enter marca no centro', async ({ page }) => {
  await openMap(page);
  const p = await at(page, 0.6, 0.75);
  await page.mouse.click(p.x, p.y, { button: 'right' });
  await expect(page.locator('.aro')).toHaveCount(1);
  expect((await compass(page)).goal).not.toBeNull();
  await page.mouse.click(p.x, p.y, { button: 'right' });
  expect((await compass(page)).goal).toBeNull();

  await page.locator('.vista').focus();
  for (let i = 0; i < 3; i++) await page.keyboard.press('+');
  for (let i = 0; i < 3; i++) await page.keyboard.press('ArrowRight');
  await page.keyboard.press('Enter');
  await expect(page.getByLabel('Nome do ponto')).toBeFocused();
  await page.keyboard.press('Enter');
  expect((await compass(page)).names).toEqual(['Bandeira']);
});

test('o mapa abre inteiro e parado: quem muda de lugar é o sinal do jogador, e a volta não se marca', async ({ page }) => {
  await openMap(page);
  const me = () => page.locator('.marca.eu').evaluate((e) => ({ x: parseFloat((e as HTMLElement).style.left), y: parseFloat((e as HTMLElement).style.top) }));
  const spot = () => page.evaluate(() => ({ ...(window.__game.scene.getScene('game') as GameScene).sim.player.pos }));
  const before = await world(page), from = await me(), start = await spot();
  const edge = await at(page, 0.02, 0.5);
  await page.mouse.click(edge.x, edge.y);
  await expect(page.getByLabel('Nome do ponto')).toBeHidden();
  await expect.poll(() => page.locator('.volta').evaluate((e) => (e as HTMLImageElement).naturalWidth)).toBe(2600);
  await page.keyboard.press('KeyM');
  await page.evaluate(() => { const p = (window.__game.scene.getScene('game') as GameScene).sim.player; p.pos = { x: p.pos.x + 900, y: p.pos.y - 600 }; });
  await page.waitForTimeout(300);
  await page.keyboard.press('KeyM');
  await expect(page.locator('.marca.eu')).toBeVisible();
  expect(await world(page)).toEqual(before);
  const to = await me(), end = await spot(), scale = before.w / (await page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.map.width));
  expect(Math.hypot(end.x - start.x, end.y - start.y)).toBeGreaterThan(300);
  expect(Math.abs(to.x - from.x - (end.x - start.x) * scale)).toBeLessThan(2);
  expect(Math.abs(to.y - from.y - (end.y - start.y) * scale)).toBeLessThan(2);
});
