import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

export default defineConfig({
  base: './',
  plugins: [react()],
  build: { target: 'es2022', chunkSizeWarningLimit: 2500 },
  test: { include: ['tests/sim/**/*.test.ts', 'tests/unit/**/*.test.ts', 'tools/balance/**/*.test.ts'] },
});
