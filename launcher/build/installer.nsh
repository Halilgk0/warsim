; Kaldırınca launcher'ın indirdiği oyun dosyaları da silinir (%LOCALAPPDATA%\<ürün adı>\oyun, ~140 MB; erken sürümde "WarSimBox Erken").
; Klasörün adı ürün adıdır: main.cjs NAME ile aynı olmalı.
; Launcher'ın yeni sürümü kurulurken eskisi sessizce kaldırılır: o zaman dosyalar kalır (yeniden inmesin).
; Profil (oturum, kayıtların bu bilgisayardaki kopyası, ayarlar) kalır: bağlantısızken yazılıp henüz yüklenmemiş kayıt olabilir.
!macro customUnInstall
  ${ifNot} ${isUpdated}
    RMDir /r "$LOCALAPPDATA\${PRODUCT_NAME}\oyun"
  ${endIf}
!macroend
