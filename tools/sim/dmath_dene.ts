// Çalıştırma: node tools/sim/calistir.mjs dmath_dene [girdi sayısı, işlev başına; 2000000] [işlev…]
// src/sim/dmath.ts'i Node'un Math.*'ı ile bit bit karşılaştırır (NaN'ler eşit, ±0 ayrı). Node'un V8'inde tan, asin, acos, atan,
// atan2, exp, log, log2, hypot 0 ayrışma vermeli. sin/cos Chrome'un glibc kopyasıdır (Node fdlibm kullanır: ayrışma beklenir,
// Chromium'a karşı denetim tools/sim/motorlar.mjs); pow V8 13'ten beri platformun std::pow'u (son bitte ayrışma beklenir).
// wave (|hata| < 6e-8), acosFast ve atan2Fast (< 2,2e-8 rad) yaklaşıktır: Math.*'tan ayrışırlar, yalnız özetleri önemli.
// Özet sütunu her motorda aynı çıkmalı (motorlar.mjs aynı girdilerle tarayıcılarda da hesaplar).
import { dmathCompare } from './dmath_ortak';

const N = Number(process.argv[2] ?? 2_000_000);
const only = process.argv.slice(3);
const t0 = performance.now();
for (const r of dmathCompare(N, only)) {
  const pct = ((r.diff / r.n) * 100).toFixed(4);
  console.log(`${r.name.padEnd(7)} ${String(r.n).padStart(9)} girdi, ayrışan ${String(r.diff).padStart(7)} (%${pct}${r.diff ? `, en çok ${r.maxUlp} ULP` : ''}) özet ${r.digest}${r.example ? `  örnek: ${r.example}` : ''}`);
}
console.log(`süre ${((performance.now() - t0) / 1000).toFixed(1)} sn`);
