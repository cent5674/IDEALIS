'use strict';
const { app, BrowserWindow, Menu, session, ipcMain, dialog } = require('electron');
const path = require('node:path');
const fs = require('node:fs/promises');
const { pathToFileURL } = require('node:url');
const title = 'Idealized Dynamics, Electromagnetism, And Light with Interactive Simulation';
const page = path.join(__dirname, 'index.html');
// Examples are provided outside the application; never copy or embed them.
let lastExperimentDirectory = null;
async function exampleFolder() {
  if (lastExperimentDirectory) {
    try { if ((await fs.stat(lastExperimentDirectory)).isDirectory()) return lastExperimentDirectory; } catch (_) {}
  }
  const exeDir = path.dirname(process.execPath);
  const downloads = app.getPath('downloads');
  const documents = app.getPath('documents');
  const version = app.getVersion();
  const roots = [
    ...(process.platform === 'darwin' ? [path.resolve(exeDir, '../../..')] : [exeDir]),
    process.cwd(),
    path.join(downloads, `IDEALIS-${version}-Windows-x64`),
    path.join(downloads, `IDEALIS-${version}-macOS-arm64`),
    path.join(downloads, `IDEALIS-${version}-macOS-x64`),
    downloads,
    path.join(documents, 'IDEALIS'),
    documents
  ];
  for (const root of roots) {
    const candidate = path.join(root, 'Examples');
    try { if ((await fs.stat(candidate)).isDirectory()) return candidate; } catch (_) {}
  }
  return downloads;
}
ipcMain.handle('idealis:open-experiment', async (event) => {
  // Only the local main renderer may invoke the file chooser.
  if (!event.senderFrame || event.senderFrame.parent !== null ||
      event.senderFrame.url !== pathToFileURL(page).href) throw new Error('Untrusted renderer');
  const owner = BrowserWindow.fromWebContents(event.sender);
  if (!owner) throw new Error('No parent window');
  const defaultPath = await exampleFolder();
  const result = await dialog.showOpenDialog(owner, {
    title: '실험 불러오기',
    defaultPath,
    properties: ['openFile'],
    filters: [{ name: 'IDEALIS 실험', extensions: ['json'] }]
  });
  if (result.canceled || !result.filePaths.length) return null;
  const selected = result.filePaths[0];
  const st = await fs.stat(selected);
  if (!st.isFile() || st.size > 32 * 1024 * 1024) throw new Error('Invalid experiment file');
  lastExperimentDirectory = path.dirname(selected);
  return fs.readFile(selected, 'utf8');
});
function createWindow() {
  const window = new BrowserWindow({
    width: 1440, height: 960, minWidth: 800, minHeight: 560,
    title, backgroundColor: '#efeee9',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false, contextIsolation: true, sandbox: true
    }
  });
  window.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  window.webContents.on('will-navigate', (event, url) => { if (url !== pathToFileURL(page).href) event.preventDefault(); });
  window.loadFile(page);
}
app.whenReady().then(() => {
  session.defaultSession.setPermissionRequestHandler((_contents, _permission, callback) => callback(false));
  const menu = [];
  const sendFileAction = (action) => (_item, focusedWindow) => {
    const owner = focusedWindow || BrowserWindow.getFocusedWindow();
    if (owner && !owner.isDestroyed() && !owner.webContents.isLoadingMainFrame())
      owner.webContents.send('idealis:file-action', action);
  };
  if (process.platform === 'darwin') menu.push({ role: 'appMenu' });
  menu.push({ label: '파일', submenu: [
    { label: '새 실험', click: sendFileAction('new') },
    { label: '저장', accelerator: 'CommandOrControl+S', click: sendFileAction('save') },
    { label: '실험 불러오기', accelerator: 'CommandOrControl+O', click: sendFileAction('open') },
    { type: 'separator' },
    { label: 'PNG로 내보내기', accelerator: 'CommandOrControl+E', click: sendFileAction('png') },
    { label: 'SVG로 내보내기', accelerator: 'CommandOrControl+Shift+E', click: sendFileAction('svg') }
  ] });
  menu.push({ label: '편집', submenu: [{ role: 'undo' }, { role: 'redo' }, { type: 'separator' }, { role: 'cut' }, { role: 'copy' }, { role: 'paste' }, { role: 'selectAll' }] });
  menu.push({ label: '보기', submenu: [{ role: 'resetZoom' }, { role: 'zoomIn' }, { role: 'zoomOut' }, { type: 'separator' }, { role: 'togglefullscreen' }] });
  menu.push({ role: 'windowMenu' });
  Menu.setApplicationMenu(Menu.buildFromTemplate(menu));
  createWindow();
  app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
