// Peças das maquetes. Só para docs/interface; o jogo usa React.
export const ico = (id, p = '') => `<i class="ico ${p}" data-ico="${id}"></i>`;
export const miudo = (id) => `<i class="miudo ${id}"></i>`;
export const pino = (id, p = '') => `<i class="pino ${id} ${p}"></i>`;
export const tecla = (t) => `<kbd>${t}</kbd>`;
export const recado = { seta: (bom) => miudo(bom ? 'sobe' : 'desce') };

const ABAS = [['Mochila', 'I'], ['Atributos', 'C'], ['Habilidades', 'K'], ['Missões', 'J'], ['Mapa', 'M']];
export const abas = (atual) => `<header class="cabeca"><nav class="abas" aria-label="Telas do personagem">${ABAS.map(([n, k]) => `<button class="aba"${n === atual ? ' aria-current="page"' : ''}>${n} ${tecla(k)}</button>`).join('')}</nav><button class="botao fechar">Fechar ${tecla('Esc')}</button></header>`;

export const casa = (id, { cls = '', extra = '', tag = 'div', p = '' } = {}) => `<${tag} class="casa ${cls}">${id ? ico(id, p) : ''}${extra}</${tag}>`;
export const item = (id, raridade, nivel, { cls = '', seta = '', extra = '' } = {}) => casa(id, { tag: 'button', cls: `item ${raridade} ${cls}`, extra: `<b>${nivel}</b><i class="joia ${raridade}"></i>${seta ? miudo(seta) : ''}${extra}` });

export const barra = (cls, nome, v, valor) => `<div class="barra ${cls}" style="--v:${v}">${cls === 'vida' ? `<i class="rastro" style="--v:${v + .05}"></i>` : ''}<i class="cheia"></i><span>${nome}</span><b>${valor}</b></div>`;

export const medalhao = (nivel, acesos) => `<div class="medalhao"><b>${nivel}</b><small>nível</small>${[0, 1, 2, 3, 4].map((i) => `<i class="engaste${i < acesos ? ' aceso' : ''}" style="--a:${(i - 2) * 36}deg"></i>`).join('')}</div>`;

const PODERES = [['bolt', 9, 'Q'], ['iceLance', 8, 'E'], ['chain', 12, 'R'], ['meteor', 34, 'F']];
export function cinto() {
  const arma = (id, k, na) => casa(id, { cls: na ? 'acesa' : '', extra: `${na ? '<u style="--v:.62"></u>' : ''}${tecla(k)}` });
  const poder = ([id, custo, k], i) => casa(id, { cls: ['', 'recarga', '', 'sem-mana'][i], extra: `${i === 1 ? '<s style="--giro:130deg"></s><strong>2,4</strong>' : ''}<b class="custo">${custo}</b>${tecla(k)}` });
  return `<div class="cinto quadro"><div class="vitals">${medalhao(12, 2)}<div class="bars">${barra('vida', 'Vida', .72, '248 / 344')}${barra('mana', 'Mana', .34, '31 / 92')}<div class="barra fina brasa" style="--v:.55"><i class="cheia"></i></div></div></div>
  <span class="poste"></span><div class="grupo">${arma('staff', 1, true)}${arma('book', 2)}${arma('spear', 3)}</div><span class="poste"></span><div class="grupo">${PODERES.map(poder).join('')}</div><span class="poste"></span>
  <div class="grupo">${casa('potion-health', { extra: `<b>3</b>${tecla(4)}` })}${casa('potion-mana', { cls: 'apagada', extra: `<b>0</b>${tecla(5)}` })}</div></div>`;
}

/** Desenha o quadro parado da folha de verdade, com a arma na mão. */
export async function heroi(tela, sexo = 'f', arma = 'staff', dir = 'S') {
  const F = '/assets/characters/', ctx = tela.getContext('2d'); tela.width = tela.height = 96;
  for (const parte of ['legs', 'body', arma]) {
    const nome = `${F}hero-${sexo}-${parte}`, im = new Image(); im.src = `${nome}.png`;
    const [atlas] = await Promise.all([fetch(`${nome}.json`).then((r) => r.json()), im.decode()]);
    const f = atlas.frames[`idle/${dir}/00`]; if (!f) continue;
    const { x, y, w, h } = f.frame, s = f.spriteSourceSize; ctx.save();
    if (f.rotated) { ctx.translate(s.x, s.y + h); ctx.rotate(-Math.PI / 2); ctx.drawImage(im, x, y, h, w, 0, 0, h, w); } else ctx.drawImage(im, x, y, w, h, s.x, s.y, w, h);
    ctx.restore();
  }
}

export function monta(html, { fundo = 'fundo', escuro = false } = {}) {
  document.body.style.backgroundImage = `url(/docs/interface/${fundo}.webp)`;
  document.getElementById('ui').innerHTML = (escuro ? '<div class="veu"></div>' : '') + html;
}
