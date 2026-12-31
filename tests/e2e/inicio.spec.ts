import { expect, test, type Page } from '@playwright/test';
import type { GameScene } from '../../src/game/scenes/GameScene';

const errors = new WeakMap<Page, string[]>();

test.beforeEach(async ({ page }) => {
  const list: string[] = [];
  errors.set(page, list);
  page.on('console', (m) => { if (m.type() === 'error') list.push(m.text()); });
  page.on('pageerror', (e) => list.push(e.message));
  page.on('requestfailed', (r) => list.push(`falhou: ${r.url()}`));
});
test.afterEach(({ page }) => { expect(errors.get(page)).toEqual([]); });

async function enter(page: Page) {
  await page.goto('/?teste');
  await page.getByRole('button', { name: 'Novo personagem' }).click();
  await page.getByLabel('Nome').fill('Aldren');
  await page.getByRole('button', { name: 'Começar' }).click();
  await page.waitForFunction(() => (window.__game?.scene.getScene('game') as GameScene | undefined)?.sim, undefined, { timeout: 45_000 });
}

test('na lista, só o personagem escolhido mostra as ações, e o primeiro Esc desiste de apagar', async ({ page }) => {
  await enter(page);
  await page.keyboard.press('Escape');
  await page.getByRole('button', { name: 'Voltar ao título' }).click();
  await page.getByRole('button', { name: 'Salvar e voltar' }).click();
  await page.getByRole('button', { name: 'Personagens' }).click();
  const [file] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: 'Exportar' }).click()]);
  await page.locator('input[type=file]').setInputFiles(await file.path());
  await expect(page.getByText('Aldren foi trazido.')).toBeVisible();

  const rows = page.getByRole('button', { name: /^Aldren/ });
  await expect(rows).toHaveCount(2);
  await expect(rows.first()).toContainText('em Vale de Greenfall');
  await expect(page.getByRole('button', { name: 'Jogar' })).toHaveCount(1);
  await rows.nth(1).click();
  await expect(rows.nth(1)).toHaveAttribute('aria-pressed', 'true');
  await expect(page.getByRole('button', { name: 'Jogar' })).toHaveCount(1);

  await page.getByRole('button', { name: 'Apagar' }).click();
  await expect(page.getByRole('button', { name: 'Manter' })).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('button', { name: 'Manter' })).toHaveCount(0);
  await expect(rows.nth(1)).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('button', { name: 'Personagens' })).toBeFocused();
});

test('os controles mostram o minimapa e o mapa, e as setas rolam a lista', async ({ page }) => {
  await enter(page);
  await page.keyboard.press('Escape');
  await page.getByRole('button', { name: 'Controles' }).click();
  const last = page.getByText('Pausar e continuar');
  await expect(page.getByText('Marque pontos e escolha um destino.')).toBeAttached();
  await expect(last).not.toBeInViewport();
  for (let i = 0; i < 20; i++) await page.keyboard.press('ArrowDown');
  await expect(last).toBeInViewport();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('button', { name: 'Controles' })).toBeFocused();
});

test('no aplicativo, Sair fecha o jogo', async ({ page }) => {
  await page.addInitScript(() => { Object.assign(window, { ashenfall: { quit: () => { document.title = 'saiu'; } } }); });
  await page.goto('/?teste');
  await page.getByRole('button', { name: 'Sair' }).click();
  await expect(page).toHaveTitle('saiu');
});
