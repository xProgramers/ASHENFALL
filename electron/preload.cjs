const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('ashenfall', {
  quit: () => ipcRenderer.send('quit'),
  saves: {
    list: () => ipcRenderer.invoke('saves:list'),
    read: (id) => ipcRenderer.invoke('saves:read', id),
    write: (id, text) => ipcRenderer.invoke('saves:write', id, text),
    remove: (id) => ipcRenderer.invoke('saves:remove', id),
    /** Só ao fechar a janela: espera a gravação terminar. */
    writeNow: (id, text) => ipcRenderer.sendSync('saves:write-now', id, text),
  },
});
