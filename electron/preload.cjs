const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('ashenfall', { quit: () => ipcRenderer.send('quit') });
