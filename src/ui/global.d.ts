export {};

declare global {
  interface Window {
    /** Só existe no aplicativo de desktop; no navegador fica indefinido. */
    ashenfall?: { quit(): void; saves: import('../services/save/backend').SaveBackend };
  }
}
