'use strict';
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('idealisDesktop', Object.freeze({
  openExperiment: () => ipcRenderer.invoke('idealis:open-experiment'),
  onFileAction: (callback) => {
    if (typeof callback !== 'function') return;
    ipcRenderer.on('idealis:file-action', (_event, action) => {
      if (['new', 'save', 'open', 'png', 'svg'].includes(action)) callback(action);
    });
  }
}));
