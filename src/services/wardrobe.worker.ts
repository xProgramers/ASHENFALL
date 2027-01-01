import { Tailor } from '../shared/wardrobe/tailor';
import { Workshop, type FromWorkshop, type ToWorkshop } from '../shared/wardrobe/workshop';
import { loadFrom } from './wardrobeFiles';

/** Monta as folhas do personagem fora da linha principal. A primeira mensagem diz onde ficam os arquivos. */
const post = (m: FromWorkshop) => (self as unknown as { postMessage(m: FromWorkshop, give: Transferable[]): void }).postMessage(m, 'part' in m ? [m.part.rgba.buffer] : []);
let shop: Workshop | null = null;
self.onmessage = (e: MessageEvent<{ folder: string } | ToWorkshop>) => {
  const m = e.data;
  if ('folder' in m) shop = new Workshop(new Tailor(loadFrom(m.folder), (t) => console.warn(t)), post, 24);
  else shop?.receive(m);
};
