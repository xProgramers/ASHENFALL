import { existsSync } from 'node:fs';
import { defineConfig } from '@playwright/test';

// Ambientes de nuvem já trazem um Chromium; nos demais, vale o que o Playwright instala.
const bundled = '/opt/pw-browsers/chromium';

export default defineConfig({
  testDir: 'tests/e2e',
  timeout: 90_000,
  workers: 2,
  fullyParallel: true,
  use: {
    baseURL: 'http://localhost:5199', viewport: { width: 1280, height: 720 },
    launchOptions: {
      ...(existsSync(bundled) ? { executablePath: bundled } : {}), args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] },
  },
  webServer: { command: 'npx vite preview --port 5199 --strictPort', port: 5199, reuseExistingServer: false },
});
