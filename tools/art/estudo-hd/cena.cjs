const L = require('../tour/lib.cjs'), fs = require('fs'); const S = __dirname + '/';
(async () => {
  const sexo = process.argv[2], conj = process.argv[3], vs = process.argv[4].split(',');
  const { b, p } = await L.open(1920, 1080); await p.goto('http://localhost:5230/?teste');
  await p.getByRole('button', { name: 'Novo personagem' }).click(); await p.getByLabel('Nome').fill('Aldren');
  if (sexo === 'f') await p.getByRole('radio', { name: /hero[ií]na|mulher|femin/i }).first().check({ force: true });
  await p.getByRole('radio', { name: 'Guerreiro' }).check({ force: true }); await p.getByRole('button', { name: 'Começar' }).click();
  await p.waitForFunction(() => window.__game?.scene.getScene('game')?.sim, undefined, { timeout: 60000 }); await p.waitForTimeout(2500);
  if (conj === '3c') await L.sim(p, (s, a, c) => { s.player.level = 60; let u = 9000; for (const k of ['chest', 'gloves', 'pants', 'boots', 'sword']) { const i = { uid: u++, base: k + '-3', rarity: 'rare', level: 1, main: 1, affixes: [] }; s.inventory.add(i); s.equipItem(i.uid); } c.refreshViews(); s.player.hp = s.player.stats?.maxHp ?? s.player.hp; });
  await p.waitForTimeout(3500); await p.screenshot({ path: `${S}cena-${sexo}-${conj}-atual.png` });
  for (const e of vs) {
    const png = 'data:image/png;base64,' + fs.readFileSync(`${S}sp-${e}-${sexo}-${conj}.png`).toString('base64');
    await p.evaluate(async ([png, e]) => { const c = window.__game.scene.getScene('game'), P = c.sim.player; window.__i?.destroy();
      for (const o of c.children.list) if (o.type === 'Sprite' && Math.abs(o.x - P.pos.x) < 3 && Math.abs(o.y - P.pos.y) < 3 && /^roupa/.test(o.texture.key) && !o.__h) { o.__h = 1; Object.defineProperty(o, 'renderFlags', { get: () => 0, set() {} }); }
      const w = await new Promise((r) => { const im = new Image(); im.onload = () => { c.textures.addImage('novo-' + e, im); r(im.width); }; im.src = png; });
      c.textures.get('novo-' + e).setFilter(0); window.__i = c.add.image(P.pos.x, P.pos.y, 'novo-' + e).setOrigin(.5, .69).setScale(192 / w).setDepth(P.pos.y + .05); }, [png, e]);
    await p.waitForTimeout(600); await p.screenshot({ path: `${S}cena-${sexo}-${conj}-${e}.png` });
  }
  await b.close();
})();
