import { expect, test, type Page } from '@playwright/test';
import type { GameScene } from '../../src/game/scenes/GameScene';

const errors = new WeakMap<Page, string[]>();
test.beforeEach(({ page }) => {
  const list: string[] = [];
  errors.set(page, list);
  page.on('console', (m) => { if (m.type() === 'error' || /has no frame|Missing|not found/i.test(m.text())) list.push(m.text()); });
  page.on('pageerror', (e) => list.push(e.message));
});
test.afterEach(({ page }) => { expect(errors.get(page)).toEqual([]); });

async function enter(page: Page) {
  await page.goto('/?teste');
  await page.getByRole('button', { name: 'Novo personagem' }).click();
  await page.getByLabel('Nome').fill('Aldren');
  await page.getByRole('button', { name: 'Começar' }).click();
  await page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
  // Sem inimigos por perto: aqui importa o HUD.
  await page.evaluate(() => { const w = (window.__game.scene.getScene('game') as GameScene).sim; for (const id of [...w.enemies.keys()]) w.enemies.delete(id); });
}
const minimap = (page: Page) => page.getByRole('button', { name: 'Abrir o mapa' });
const attacking = (page: Page) => page.evaluate(() => (window.__game.scene.getScene('game') as GameScene).sim.player.state === 'attacking');

test('clicar no minimapa abre o mapa sem dar um golpe, e M o fecha', async ({ page }) => {
  await enter(page);
  const box = await minimap(page).boundingBox();
  if (!box) throw new Error('sem minimapa');
  expect(Math.abs(box.width - box.height)).toBeLessThan(1);
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.waitForTimeout(250);
  expect(await attacking(page)).toBe(false);
  await page.mouse.up();
  await expect(page.getByRole('img', { name: 'Mapa: Vale de Greenfall' })).toBeVisible();
  await page.keyboard.press('KeyM');
  await expect(page.locator('.overlay')).toHaveCount(0);
  // Logo abaixo, a plaquinha não segura o golpe.
  const plate = await page.locator('.placa.lugar').boundingBox();
  if (!plate) throw new Error('sem plaquinha');
  await page.mouse.move(plate.x + 20, plate.y + 20);
  await page.mouse.down();
  await expect.poll(() => attacking(page), { intervals: [20] }).toBe(true);
  await page.mouse.up();
});

test('teclas e roda aproximam o minimapa, e a escolha fica guardada', async ({ page }) => {
  await enter(page);
  const zoom = () => page.evaluate(() => (JSON.parse(localStorage.getItem('ashenfall.settings') ?? '{}') as { minimapZoom?: number }).minimapZoom);
  await page.keyboard.press('Equal');
  await expect.poll(zoom).toBe(2);
  await page.keyboard.press('Minus');
  await page.keyboard.press('Minus');
  await page.keyboard.press('Minus');
  await expect.poll(zoom).toBe(0);
  await minimap(page).hover();
  await page.mouse.wheel(0, -100);
  await expect.poll(zoom).toBe(1);
});

test('o destino aparece na plaquinha, diz por qual mapa ir e some ao chegar', async ({ page }) => {
  await enter(page);
  const plate = page.locator('.placa.lugar');
  await expect(plate).toContainText('Vila de Greenfall');
  const follow = (map: string, name: string) => page.evaluate(([map, name]) => {
    const w = (window.__game.scene.getScene('game') as GameScene).sim, p = w.player.pos;
    w.compass.guide = { map: map ?? '', name: name ?? '', x: p.x + 640, y: p.y, marker: null };
  }, [map, name]);
  await follow('greenfall-02', 'Além da mata');
  await expect(plate).toContainText('Além da mata');
  await expect(plate).toContainText('Por Campos e Mata do Norte');
  await follow('greenfall-01', 'Cogumelos raros');
  await expect(plate).toContainText('20 passos');
  // Nada sai da tela, e a base do meio fica livre.
  const { width, height } = page.viewportSize() ?? { width: 0, height: 0 };
  for (const part of ['.minimapa', '.placa.lugar', '.arsenal', '.canto']) {
    const b = await page.locator(part).boundingBox();
    if (!b) throw new Error(`${part} não aparece`);
    expect(b.x).toBeGreaterThanOrEqual(0);
    expect(b.x + b.width).toBeLessThanOrEqual(width);
    expect(b.y + b.height).toBeLessThanOrEqual(height);
    expect(b.x < width / 2 && b.x + b.width > width / 2).toBe(false);
  }
  await expect(page.locator('.arsenal .acesa')).toHaveCount(1);
  await expect(page.locator('.arsenal .guardada')).toHaveCount(2);
  await page.evaluate(() => { const w = (window.__game.scene.getScene('game') as GameScene).sim; w.player.pos.x += 600; w.player.prev = { ...w.player.pos }; });
  await expect(page.locator('.dica.aviso')).toHaveText('Você chegou: Cogumelos raros');
  await expect(plate).not.toContainText('Cogumelos raros');
});
