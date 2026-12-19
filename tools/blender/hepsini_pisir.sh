#!/bin/bash
# Uçak dokularını toplu yeniden pişirir (model ya da doku.py değişince): geometri → doku.py → sikistir.py → dokular.mjs.
#   tools/blender/hepsini_pisir.sh <iş klasörü> [tür ...]        türler verilmezse public/ucak'taki bütün uçaklar (MiG-15 hariç)
#   PARALEL=4 (aynı anda pişirme; her biri ~3 GB bellek), BLENDER=<blender.exe>, PLAYWRIGHT_REC=<tools/rec klasörü> (çalışma
#   kopyasında Playwright yoksa ana kopyanınki), PORT=5341 (geometri için vite).
# Çıktı: <iş>/geo/<tür>.json, <iş>/cikti/ (ham dokular), <iş>/log/, sonra public/ucak'a <tür>.glb ve üç webp. Bir tür
# başarısız olursa public/ucak'taki eski dosyaları kalır (günlükte "HATA").
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
W="$1"; shift
mkdir -p "$W/geo" "$W/cikti" "$W/log"
B="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.2/blender.exe}"
if [ $# -gt 0 ]; then KINDS="$*"; else KINDS="$(ls "$ROOT/public/ucak" | grep '\.glb$' | sed 's/\.glb$//' | grep -v '^mig15$' | tr '\n' ' ')"; fi
echo "türler: $KINDS"
# 1) Geometri (tek vite, tek tarayıcı)
node "$ROOT/tools/blender/geo_al.mjs" --hepsi "$W/geo" $KINDS --port="${PORT:-5341}" > "$W/log/_geo.log" 2>&1 || { echo "geometri HATA (log/_geo.log)"; exit 1; }
# 2) Pişirme, PARALEL kadar aynı anda; her tür bitince sıkıştırılır ve yayına kopyalanır
one() {
  k="$1"
  t0=$(date +%s)
  "$B" --background --factory-startup --python "$ROOT/tools/blender/doku.py" -- "$W/geo/$k.json" "$W/cikti" "$k" > "$W/log/$k.log" 2>&1
  if ! grep -q BITTI "$W/log/$k.log"; then echo "$k HATA pişirme"; return; fi
  "$B" --background --factory-startup --python "$ROOT/tools/blender/sikistir.py" -- "$W/cikti/${k}_skin.glb" "$W/cikti/$k.glb" 4 >> "$W/log/$k.log" 2>&1
  if [ ! -s "$W/cikti/$k.glb" ]; then echo "$k HATA sıkıştırma"; return; fi
  node "$ROOT/tools/blender/dokular.mjs" "$W/cikti" "$ROOT/public/ucak" "$k" >> "$W/log/$k.log" 2>&1 || { echo "$k HATA doku"; return; }
  cp "$W/cikti/$k.glb" "$ROOT/public/ucak/$k.glb"
  echo "$k tamam $(( $(date +%s) - t0 )) sn"
}
export -f one
export W B ROOT
printf '%s\n' $KINDS | xargs -P "${PARALEL:-4}" -I{} bash -c 'one {}'
echo BITTI
