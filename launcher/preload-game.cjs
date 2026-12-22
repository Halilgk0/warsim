'use strict';
// Oyun penceresi: oyunun masaüstünü tanıdığı yol (src/platform.ts DESKTOP). Tam ekran pencerenin kendisi; durum değişince
// sayfaya 'wsbfullscreen' olayı gider (src/ui/fullscreen.ts onFullscreenChange).

const { contextBridge, ipcRenderer } = require('electron');

let full = ipcRenderer.sendSync('wsb:tamekran?');
ipcRenderer.on('wsb:tamekran', (_e, on) => {
  full = !!on;
  window.dispatchEvent(new Event('wsbfullscreen'));
});

contextBridge.exposeInMainWorld('wsbDesktop', {
  platform: 'windows',
  isFullscreen: () => full,
  setFullscreen: (on) => ipcRenderer.send('wsb:tamekran', !!on),
  quit: () => ipcRenderer.send('wsb:cik'),
});
