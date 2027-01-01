/** Lê arquivos de uma pasta do jogo. */
export const loadFrom = (folder: string) => async (path: string): Promise<Uint8Array<ArrayBuffer>> => {
  const res = await fetch(folder + path);
  if (!res.ok) throw new Error(`arquivo ausente (${res.status})`);
  return new Uint8Array(await res.arrayBuffer());
};
