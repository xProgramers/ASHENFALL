/** Arquivos de personagem: um por personagem, gravados por troca segura, com as versões anteriores ao lado. */
const fs = require('node:fs');
const path = require('node:path');

const VERSIONS = 5, MAX_BYTES = 4 * 1024 * 1024;
const ID = /^[a-z0-9-]{8,64}$/;

/** `<id>.json` é a versão atual; `<id>.1.json` a `<id>.4.json`, as anteriores, da mais nova para a mais velha. */
function file(dir, id, n = 0) {
  if (typeof id !== 'string' || !ID.test(id)) throw new Error('Identificador inválido.');
  return path.join(dir, n ? `${id}.${n}.json` : `${id}.json`);
}

function list(dir) {
  if (!fs.existsSync(dir)) return [];
  const ids = fs.readdirSync(dir).map((f) => /^([a-z0-9-]{8,64})(\.\d)?\.json$/.exec(f)?.[1]).filter(Boolean);
  return [...new Set(ids)];
}

function read(dir, id) {
  const out = [], all = Array.from({ length: VERSIONS }, (_, n) => file(dir, id, n));
  for (const f of all) try { out.push(fs.readFileSync(f, 'utf8')); } catch (e) { if (e.code !== 'ENOENT') out.push(''); }
  return out;
}

function write(dir, id, text) {
  if (typeof text !== 'string' || Buffer.byteLength(text) > MAX_BYTES) throw new Error('Conteúdo inválido.');
  fs.mkdirSync(dir, { recursive: true });
  const now = file(dir, id), tmp = `${now}.tmp`, fd = fs.openSync(tmp, 'w');
  try { fs.writeFileSync(fd, text, 'utf8'); fs.fsyncSync(fd); } finally { fs.closeSync(fd); }
  if (fs.readFileSync(tmp, 'utf8') !== text) throw new Error('A gravação não confere.');
  for (let n = VERSIONS - 1; n > 1; n--) if (fs.existsSync(file(dir, id, n - 1))) fs.renameSync(file(dir, id, n - 1), file(dir, id, n));
  // Copia, em vez de mover: assim nunca há um instante sem a versão atual.
  if (fs.existsSync(now)) fs.copyFileSync(now, file(dir, id, 1));
  fs.renameSync(tmp, now);
}

function remove(dir, id) { for (let n = 0; n < VERSIONS; n++) fs.rmSync(file(dir, id, n), { force: true }); fs.rmSync(`${file(dir, id)}.tmp`, { force: true }); }

module.exports = { VERSIONS, list, read, write, remove };
