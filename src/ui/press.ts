// Basılı öğe (2026-12-15): oyun akarken paneller ve pencereler saniyede birkaç kez baştan çizilir (innerHTML). Çizim fare düğmesi
// basılıyken gelirse basılan düğme silinip yenisi konur; tarayıcı basışla bırakışı aynı öğede görmediği için tıklamayı atar.
// Ölçüm (olağan 70–130 ms'lik tıklama, 30'ar deneme): seçili uçağın panelinde %73, üst çubuğun para ve araştırma kutularında
// %83, sol panelde, pencerelerde ve planlayıcıda %13–23 kayıp. Dokunuşta kayıp yoktu (tıklama parmak kalkınca aranır).
// Kural: içinde basılı öğe olan kap yeniden çizilmez, bırakınca kendi sırasında çizilir. Oyun akarken kendiliğinden çizilen ve
// içinde tıklanacak şey olan yeni bir kap da çizmeden önce `pressedIn` sorar; oyuncunun eyleminden gelen çizim sormaz.
// Çekilen kaydırıcı da basılı sayılır: o sırada canlı değişmesi gereken kısım varsa yalnız düğmelerin kabı sorulur
// (planlayıcının alt özeti).

/** Bırakma olayı gelmezse (düğme pencerenin dışında bırakıldı) çizim en çok bu kadar bekler (ms). */
const HOLD_MAX = 3000;

let pressed: Element | null = null;
let at = 0;

window.addEventListener('pointerdown', (e) => {
  pressed = e.target instanceof Element ? e.target : null;
  at = performance.now();
}, true);
for (const ev of ['pointerup', 'pointercancel']) window.addEventListener(ev, () => (pressed = null), true);

/** Kabın içinde fare düğmesi ya da parmak basılı mı: öyleyse şimdi baştan çizme. */
export function pressedIn(box: Element): boolean {
  return pressed !== null && performance.now() - at < HOLD_MAX && box.contains(pressed);
}
