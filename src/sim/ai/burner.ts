// Art yakıcı kararı (2026-12-25, J57 sınıfı motorlu F-100D ve F8U-2). Davranışlar art yakıcı ister (FlyCommand.afterburner); pilot
// yakıtına bakıp yakar ya da keser. Art yakıcı itkiyi yarıdan fazla artırır ama yakıtı dört kat hızlı bitirir: deniz seviyesinde
// F-100D'nin iç deposu tam alevde ~14 dakika yeter.
//
//  - Dövüşte (ve kalkışta): 45 sn daha yaktıktan sonra da dönüş yakıtı kalıyorsa.
//  - Kalkıştan sonra alev, tırmanış hızına (kaldırma hızının 1,75 katı; F-100D'de ~560 km/sa) dek, en çok bir dakika açık kalır:
//    pistten 220 m yukarıda kesince dik tırmanan uçak hız kaybediyor, tırmanış hızına bir buçuk dakikada çıkıyordu.
//  - Yolda (önleme koşusu, kola yetişme; burnerDash): bunun üstünde deponun %30'u da dövüşe kalıyorsa.
//  - Yakılan alev en az 3 sn yanar, kesilen 2,5 sn beklenir: egzoz ağzı her saniye açılıp kapanmaz. Gaz kısılınca hemen kesilir.
//  - Arkasından ısı güdümlü füze gelen pilot art yakıcıyı keser: başlığın gördüğü sıcak alev küçülür (ai/missiles.ts).

import type { Aircraft } from '../aircraft/aircraft';
import type { FlyCommand } from '../aircraft/pilot';
import type { World } from '../world';
import { fuelFlowAt } from '../aircraft/aero';
import { rotateSpeed } from '../aircraft/flightModel';

const MIN_ON = 3;
const MIN_OFF = 2.5;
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
    const keep = fuelFlowAt(s, Math.max(ac.pos.y, 0), BURNING, ac.mods) * KEEP_S;
    b.ok = !world.isBingo(ac, keep / s.cruiseFlow);
    b.spare = b.ok && !world.isBingo(ac, (keep + ac.fuelCap * KEEP_TANK) / s.cruiseFlow);
  }
  // Hız tutan uçak alevi ancak istediği hızın belirgin altındayken ister
  const slow = cmd.throttle === null && cmd.speed !== null && cmd.speed < ac.speed + (b.on ? 3 : 12);
  const cut = (cmd.throttle !== null && cmd.throttle < 0.95) || cmd.diveBrake || cmd.airBrake || cmd.flaps;
  if (ac.brain.ops.mode === 'climbout') b.lift = t;
  else if (ac.speed >= rotateSpeed(ac) * LIFT_V) b.lift = -1e9;
  const lift = t - b.lift < LIFT_S;
  const want = (cmd.afterburner || lift) && !cut && (lift || !slow) && (cmd.burnerDash && !lift ? b.spare : b.ok);
  if (want !== b.on && (cut || t - b.since > (b.on ? MIN_ON : MIN_OFF))) {
    b.on = want;
    b.since = t;
  }
  cmd.afterburner = b.on;
  // Yanan alev, davranış bu adımda gazı biraz kısmak istese de en az süresini doldurur
  if (b.on && cmd.throttle === null) {
    cmd.throttle = 1;
    cmd.speed = null;
  }
}
