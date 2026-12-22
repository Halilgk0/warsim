'use strict';
// Erken erişim sürümünün paketleri (npm run dist:erken, Linux'ta npm run dist:erken:linux): package.json'daki ayarlar, üstüne
// ayrı ad, kimlik ve çıktı klasörü. Uygulama erken.warsimbox.com'a bağlanır (main.cjs EDITION); ana sürümle yan yana kurulur,
// verisi ayrı klasörde. Linux'ta paket adı da ayrı (warsimbox-erken): iki deb birlikte kurulabilir.
const builder = require('electron-builder');
const base = require('./package.json').build;
const linux = process.argv[2] === 'linux';

builder
  .build({
    targets: linux
      ? builder.Platform.LINUX.createTarget(['AppImage', 'deb'], builder.Arch.x64)
      : builder.Platform.WINDOWS.createTarget(['nsis'], builder.Arch.x64),
    publish: 'never',
    config: {
      ...base,
      appId: `${base.appId}.erken`,
      productName: 'WarSimBox Erken',
      extraMetadata: linux
        ? { wsbEdition: 'erken', productName: 'WarSimBox Erken', name: 'warsimbox-erken' }
        : { wsbEdition: 'erken', productName: 'WarSimBox Erken' },
      directories: { ...(base.directories || {}), output: 'dist-erken' },
      win: { ...base.win, artifactName: 'WarSimBox-Erken-Kurulum-${version}.${ext}' },
      nsis: { ...base.nsis, shortcutName: 'WarSimBox Erken' },
      linux: { ...base.linux, executableName: 'warsimbox-erken', artifactName: 'WarSimBox-Erken-${version}.${ext}' },
    },
  })
  .then((out) => console.log(out.join('\n')))
  .catch((e) => {
    console.error(e);
    process.exit(1);
  });
