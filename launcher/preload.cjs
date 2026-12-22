'use strict';
// Launcher penceresi: arayüzün ana süreçle konuştuğu dar yol (main.cjs, wsb:* kanalları).

const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('wsb', {
  durum: () => ipcRenderer.invoke('wsb:durum'),
  onDurum: (fn) => {
    ipcRenderer.on('wsb:durum', (_e, s) => fn(s));
  },
  oyna: () => ipcRenderer.invoke('wsb:oyna'),
  yeniden: () => ipcRenderer.invoke('wsb:yeniden'),
  durdur: () => ipcRenderer.invoke('wsb:durdur'),
  devam: () => ipcRenderer.invoke('wsb:devam'),
  dogrula: () => ipcRenderer.invoke('wsb:dogrula'),
  ayar: () => ipcRenderer.invoke('wsb:ayar'),
  ayarla: (k, v) => ipcRenderer.invoke('wsb:ayarla', k, v),
  sistem: () => ipcRenderer.invoke('wsb:sistem'),
  dil: (l) => ipcRenderer.send('wsb:dil', l),
  pencere: (a) => ipcRenderer.send('wsb:pencere', a),
  dis: (url) => ipcRenderer.send('wsb:dis', url),
  klasor: () => ipcRenderer.send('wsb:klasor'),
});
