const { app, BrowserWindow, ipcMain, net, protocol, session } = require('electron');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

const ROOT = path.join(__dirname, '..', 'dist');
// Protocolo próprio: file:// bloqueia o carregamento de mapas e atlas, e assim não há servidor local.
protocol.registerSchemesAsPrivileged([{ scheme: 'ashenfall', privileges: { standard: true, secure: true, supportFetchAPI: true } }]);

// O próprio Chromium tenta baixar coisas (dicionário ortográfico) por fora do webRequest.
// Sem resolver nenhum endereço e sem proxy, nada sai do computador.
app.commandLine.appendSwitch('host-resolver-rules', 'MAP * ~NOTFOUND');
app.commandLine.appendSwitch('no-proxy-server');

if (!app.requestSingleInstanceLock()) app.quit();

let win = null;

function createWindow() {
  win = new BrowserWindow({
    width: 1600, height: 900, minWidth: 1024, minHeight: 640, show: false,
    backgroundColor: '#14110f', autoHideMenuBar: true, title: 'Ashenfall',
    webPreferences: { preload: path.join(__dirname, 'preload.cjs'), contextIsolation: true, nodeIntegration: false, sandbox: true, spellcheck: false },
  });
  win.removeMenu();
  win.once('ready-to-show', () => { win.maximize(); win.show(); });
  win.webContents.on('before-input-event', (event, input) => {
    if (input.type === 'keyDown' && input.key === 'F11') { win.setFullScreen(!win.isFullScreen()); event.preventDefault(); }
  });
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('ashenfall://')) e.preventDefault(); });
  win.loadURL('ashenfall://jogo/index.html');
}

app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
app.on('window-all-closed', () => app.quit());
ipcMain.on('quit', () => app.quit());

app.whenReady().then(() => {
  protocol.handle('ashenfall', (req) => {
    const file = path.normalize(path.join(ROOT, decodeURIComponent(new URL(req.url).pathname)));
    if (file !== ROOT && !file.startsWith(ROOT + path.sep)) return new Response('Proibido', { status: 403 });
    return net.fetch(pathToFileURL(file).toString());
  });
  // O jogo é offline: qualquer tentativa de rede é recusada.
  session.defaultSession.setSpellCheckerLanguages([]);
  session.defaultSession.webRequest.onBeforeRequest({ urls: ['http://*/*', 'https://*/*', 'ws://*/*', 'wss://*/*'] }, (_d, cb) => cb({ cancel: true }));
  session.defaultSession.setPermissionRequestHandler((_wc, permission, cb) => cb(permission === 'clipboard-sanitized-write'));
  createWindow();
});
