'use strict';
// Erken erişim sürümünün kurulumu (npm run dist:erken): package.json'daki ayarlar, üstüne ayrı ad, kimlik ve çıktı klasörü.
// Uygulama erken.warsimbox.com'a bağlanır (main.cjs EDITION); ana sürümle yan yana kurulur, verisi ayrı klasörde.
const builder = require('electron-builder');
const base = require('./package.json').build;

builder
  .build({
    targets: builder.Platform.WINDOWS.createTarget(['nsis'], builder.Arch.x64),
    config: {
      ...base,
      appId: `${base.appId}.erken`,
      productName: 'WarSimBox Erken',
      extraMetadata: { wsbEdition: 'erken', productName: 'WarSimBox Erken' },
      directories: { ...(base.directories || {}), output: 'dist-erken' },
      win: { ...base.win, artifactName: 'WarSimBox-Erken-Kurulum-${version}.${ext}' },
      nsis: { ...base.nsis, shortcutName: 'WarSimBox Erken' },
    },
  })
  .then((out) => console.log(out.join('\n')))
  .catch((e) => {
    console.error(e);
    process.exit(1);
  });
