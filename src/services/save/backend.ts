/** Onde os personagens ficam guardados: arquivos no aplicativo, IndexedDB no navegador. */
export interface SaveBackend {
  list(): Promise<string[]>;
  /** Versões do personagem, da mais nova para a mais velha. */
  read(id: string): Promise<string[]>;
  write(id: string, text: string): Promise<void>;
  remove(id: string): Promise<void>;
  /** Última gravação, com a janela já fechando. */
  writeNow(id: string, text: string): void;
}

const VERSIONS = 5, STORE = 'personagens';

function browserBackend(): SaveBackend {
  let opening: Promise<IDBDatabase> | null = null;
  const open = () => (opening ??= new Promise((ok, fail) => {
    const r = indexedDB.open('ashenfall', 1);
    r.onupgradeneeded = () => r.result.createObjectStore(STORE);
    r.onsuccess = () => ok(r.result);
    r.onerror = () => { opening = null; fail(r.error); };
  }));
  const run = async <T>(mode: IDBTransactionMode, work: (s: IDBObjectStore, done: (v: T) => void) => void): Promise<T> => {
    const db = await open();
    return new Promise((ok, fail) => {
      const t = db.transaction(STORE, mode);
      let value: T;
      t.oncomplete = () => ok(value);
      t.onerror = t.onabort = () => fail(t.error);
      work(t.objectStore(STORE), (v) => { value = v; });
    });
  };
  const write = (id: string, text: string) => run<void>('readwrite', (s) => {
    const r = s.get(id);
    r.onsuccess = () => s.put([text, ...((r.result as string[] | undefined) ?? [])].slice(0, VERSIONS), id);
  });
  return {
    list: () => run<string[]>('readonly', (s, done) => { const r = s.getAllKeys(); r.onsuccess = () => done(r.result.map(String)); }),
    read: (id) => run<string[]>('readonly', (s, done) => { const r = s.get(id); r.onsuccess = () => done((r.result as string[] | undefined) ?? []); }),
    write, remove: (id) => run<void>('readwrite', (s) => { s.delete(id); }),
    writeNow: (id, text) => { write(id, text).catch(() => {}); },
  };
}

export function defaultBackend(): SaveBackend { return globalThis.window?.ashenfall?.saves ?? browserBackend(); }
