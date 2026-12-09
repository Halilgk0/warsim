// Hazır yükler askı sınırlarına uyuyor mu (bütün araştırmalar açık sayılır): node tools/sim/calistir.mjs hazir_yuk
// Oyun hazır yükü denetlemeden uçurur, ama oyuncu aynı yükü serbest yüklemede açınca planlayıcı hata verip kalkışı kapatır.
// Yeni uçak ya da yük eklenince, askı ve azami yük değişince çalıştır.
import { STORE_TABLE, checkPlacement } from '../../src/sim/aircraft/stores';
import { SPECS } from '../../src/sim/aircraft/specs';

let bad = 0;
for (const spec of Object.values(SPECS)) {
  for (const p of STORE_TABLE[spec.id]?.presets ?? []) {
    const r = checkPlacement(spec, p.place, () => true);
    if (!r.errors.length) continue;
    bad++;
    console.log(`${spec.id} ${p.id}: ${r.errors.join(' · ')} (${Math.round(r.kg)} / ${spec.maxLoad} kg)`);
  }
}
console.log(bad ? `${bad} hazır yük sınırı aşıyor` : 'bütün hazır yükler sınırların içinde');
process.exit(bad ? 1 : 0);
