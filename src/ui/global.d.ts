export {};

declare global {
  interface Window {
    /** Só existe no aplicativo de desktop; no navegador fica indefinido. */
    ashenfall?: { quit(): void };
  }
}
