// Art yakıcı kararı (2026-12-25, J57 sınıfı motorlu F-100D ve F8U-2). Davranışlar art yakıcı ister (FlyCommand.afterburner); pilot
// yakıtına bakıp yakar ya da keser. Art yakıcı itkiyi yarıdan fazla artırır ama yakıtı dört kat hızlı bitirir: deniz seviyesinde
// F-100D'nin iç deposu tam alevde ~14 dakika yeter.
//
//  - Dövüşte (ve kalkışta): 45 sn daha yaktıktan sonra da dönüş yakıtı kalıyorsa.
//  - Kalkıştan sonra alev, tırmanış hızına (kaldırma hızının 1,75 katı; F-100D'de ~560 km/sa) dek, en çok bir dakika açık kalır:
//    pistten 220 m yukarıda kesince dik tırmanan uçak hız kaybediyor, tırmanış hızına bir buçuk dakikada çıkıyordu.
//  - Yolda (önleme koşusu, kola yetişme; burnerDash): bunun üstünde deponun %30'u da dövüşe kalıyorsa.
//  - Alev düğme gibi açılıp kapanmaz (2026-12-26, kullanıcı: "çok hızlı açılıp kapanıyor"). Pilot isteği biraz sürünce yakar, yaktığını
//    en az MIN_ON sn yanık tutar, kestikten sonra MIN_OFF sn beklemeden yeniden yakmaz. Yanarken gazı biraz kısmak istemesi alevi
//    kesmez (J57'nin art yakıcısı zaten askerî gücün altında da yanık kalırdı). Eskiden hedefe yaklaşırken her gaz ayarında sönüp iki
//    buçuk saniye sonra yeniden yanıyordu: dalaşta uçak başına dakikada iki kez.
//  - Hemen kesilen haller: fren ya da flap açılması, hedefin üstüne fazla hızla binme, arkadan gelen ısı güdümlü füze (başlığın gördüğü
//    sıcak alev küçülür; ai/missiles.ts).

import type { Aircraft } from '../aircraft/aircraft';
import type { FlyCommand } from '../aircraft/pilot';
import type { World } from '../world';
import { fuelFlowAt } from '../aircraft/aero';
import { stallSpeed } from '../aircraft/flightModel';

const MIN_ON = 7;
const MIN_OFF = 6;
const MIN_YOUNG = 4.5;
/** İstek (ya da vazgeçme) bu kadar sürmeden alev yakılmaz (kesilmez): bir anlık kararlar geçer (sn). */
const HOLD_ON = 0.7;
const HOLD_OFF = 1.6;
/** Dövüşe izin için dönüş yakıtının üstünde kalması gereken art yakıcı süresi (sn). */
const KEEP_S = 45;
/** Kalkıştan sonra alevin en çok açık kalacağı süre (sn) ve kesileceği hız (kaldırma hızının katı). */
const LIFT_S = 60;
const LIFT_V = 1.75;
/** Yolda yakmak için ayrıca kalması gereken depo payı. */
const KEEP_TANK = 0.3;

const BURNING = { throttle: 1, spool: 1, wep: false, afterburner: true };

export function burnerControl(ac: Aircraft, world: World, cmd: FlyCommand): void {
  const s = ac.spec;
  if (!s.engine.abKn) {
    cmd.afterburner = false;
    return;
  }
  const b = ac.burner;
  const t = world.time;
  if (t - b.checked >= 1) {
    b.checked = t;
    // Yakmak için kesmekten biraz çok yakıt gerekir: sınırdaki depo alevi açıp kapatmasın
    const keep = fuelFlowAt(s, Math.max(ac.pos.y, 0), BURNING, ac.mods) * KEEP_S * (b.on ? 1 : 1.4);
    b.ok = !world.isBingo(ac, keep / s.cruiseFlow);
    b.spare = b.ok && !world.isBingo(ac, (keep + ac.fuelCap * KEEP_TANK) / s.cruiseFlow);
  }
  const thr = cmd.throttle;
  // Hız tutan uçak alevi ancak istediği hızın belirgin altındayken ister, hızı biraz geçince bırakır
  const slow = thr === null && cmd.speed !== null && cmd.speed < ac.speed + (b.on ? -6 : 20);
  // Gazı kısmak isteyen: yanan alev ancak belirgin kısınca bırakılır
  const easy = thr !== null && thr < (b.on ? 0.7 : 0.95);
  // Beklemeden kesilen haller: fren, flap, dibine kadar kısılan gaz (hedefin üstüne binen avcı, füzeden kaçan uçak). Yeni yanan alev
  // gaz kısmasıyla ilk saniyelerinde kesilmez (füzeden kaçan hariç): iki saniyelik parlamalar olmasın.
  const young = b.on && t - b.since < MIN_YOUNG && ac.brain.ir.threat < 0;
  const cut = cmd.diveBrake || cmd.airBrake || (cmd.flaps && ac.brain.ops.mode !== 'climbout') || (thr !== null ? thr < 0.45 && !young : cmd.speed !== null && ac.speed > cmd.speed + 45 && !(ac.brain.ops.mode === 'climbout'));
  if (ac.brain.ops.mode === 'climbout') b.lift = t;
  else if (ac.speed >= stallSpeed(ac) * 1.15 * LIFT_V) b.lift = -1e9;
  const lift = t - b.lift < LIFT_S;
  const want = (cmd.afterburner || lift) && !cut && (lift || !(slow || easy)) && (cmd.burnerDash && !lift ? b.spare : b.ok);
  if (want !== b.want) {
    b.want = want;
    b.wantAt = t;
  }
  const held = t - b.wantAt;
  if (want !== b.on && (cut || (lift && want) || (b.on ? t - b.since > MIN_ON && held > HOLD_OFF : t - b.since > MIN_OFF && held > HOLD_ON))) {
    b.on = want;
    b.since = t;
  }
  cmd.afterburner = b.on;
  // Yanan alev, davranış bu adımda gazı biraz kısmak istese de en az süresini doldurur
  if (b.on) {
    cmd.throttle = 1;
    cmd.speed = null;
  }
}
