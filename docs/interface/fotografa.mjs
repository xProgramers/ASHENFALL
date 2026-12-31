// Fotografa as maquetes: `npx vite --port 5201` e, em outro terminal, `node docs/interface/fotografa.mjs [tela]`.
import { existsSync, writeFileSync } from 'node:fs';
import { chromium } from '@playwright/test';

const TELAS = ['hud', 'mapa', 'inventario', 'inventario?livre', 'atributos', 'habilidades', 'pausa', 'pecas'], so = process.argv[2];
(async () => {
  const pronto = '/opt/pw-browsers/chromium'; // mesma regra de playwright.config.ts
  const b = await chromium.launch(existsSync(pronto) ? { executablePath: pronto } : {});
  for (const [w, h] of [[1920, 1080], [1280, 720]]) {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    p.on('pageerror', (e) => console.log('erro:', e.message)); p.on('requestfailed', (r) => console.log('falhou:', r.url()));
    for (const t of TELAS.filter((t) => !so || so === t)) {
      await p.goto(`http://localhost:5201/docs/interface/${t.replace('?', '.html?').replace(/^([^.]*)$/, '$1.html')}`, { waitUntil: 'networkidle' });
      await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
      const folha = await p.$('.pecas-folha'); const png = await (folha || p).screenshot();
      // WebP: um quarto do peso do PNG, sem estragar as cores.
      const webp = await p.evaluate(async (b64) => {
        const im = await createImageBitmap(await (await fetch(`data:image/png;base64,${b64}`)).blob()), c = new OffscreenCanvas(im.width, im.height);
        c.getContext('2d').drawImage(im, 0, 0);
        return Array.from(new Uint8Array(await (await c.convertToBlob({ type: 'image/webp', quality: 0.9 })).arrayBuffer()));
      }, png.toString('base64'));
      writeFileSync(`${import.meta.dirname}/${t.replace('?', '-')}-${h}.webp`, Buffer.from(webp));
      const fora = await p.evaluate(() => [...document.querySelectorAll('#ui *')].filter((e) => e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).display !== 'inline' && e.clientWidth && !e.closest('.vista, .mini-vista, .medalhao, .casa')).map((e) => `${e.className || e.tagName} ${e.scrollWidth}>${e.clientWidth}`).slice(0, 6));
      const tela = await p.evaluate(() => { const e = document.querySelector('.tela, .pausa'); if (!e) return ''; const r = e.getBoundingClientRect(); return `${Math.round(r.top)}..${Math.round(r.bottom)} de ${innerHeight}`; });
      console.log(t, h, tela, fora.join(' | '));
    }
  }
  await b.close();
})();
