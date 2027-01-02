// Uçaksavar mevzisi. Oyuncu topu fabrikada üretir (takım deposu), bataryanın yuvasına takar; çıkan top depoya döner.
// Yapay zekâ depo kullanmaz: `options` işleriyle (ekle, çevir) aynı parayı ve süreyi harcar. Araştırmayla yeni silahlar ve nişan aletleri açılır.
// Hafif/orta toplar gerçek izli mermi atar (havada görülür); ağır top zaman tapalı flak atar.
// Nişan hatası: mürettebat, telemetre, hesaplayıcı ve radar ile azalır. Arazi görüşü engellerse ateş edilemez.
//
// Silahlar gerçek sistemlerdir. Kaynaklar: Tactical and Technical Trends "Employment of German AAA" (savaş dönemi ABD
// istihbaratı: kendini imha süreleri, tapa sınırı, pratik atış hızı) ve Wikipedia'daki silah sayfaları.
//  - Menzil: izli merminin kendini imha ettiği yer. Ağır topta en büyük tapa ayarı.
//  - Tavan: ağır topta sürekli nişanlı atışın etkili tavanı = tapa tavanının ~1.800 m altı (88 mm: 9.900 → 8.000 m).
//  - Pratik atış hızı şarjörden çıkar: seri hızıyla boşalır, sonra değiştirilir.
//  - Hasar, parçacık yarıçapı ve 8,8 cm'in `aim`i: oyunun dengesine ayarlı, gerçek değerler değil. Hata kübüyle isabet: %13 az hata ~1,5 kat
//    düşürme. Hedef: düşürme başına mermi tarihî büyüklükte kalsın (npm run sim:flak).
// 2026-12-19'da eklenen on topun (DŞK, Type 96 ikiz, 37 mm M1A2, S-60, Type 88, 3-K, KS-19, QF 4,5 inç, 120 mm M1, Type 3) kaynakları:
//  - ABD: TM 9-235 (1942, 1944), TM 9-1901 (1944), FM 44-2 (1944), FM 44-4 (1945), FM 4-140, Catalog of Standard Ordnance Items (1944),
//    Ordu Tarihi Merkezi'nin Ordnance ciltleri (CMH 10-9, 10-10); TM 30-410 (1942, İngiliz ordusu); TM-E 30-480 (1944), Japanese Field
//    Artillery (1944), CINCPAC-CINCPOA 152-45 (1945), Catalog of Enemy Ordnance Materiel (1945; Japon toplarının balistik çizelgeleri).
//  - ABD Deniz Teknik Misyonu (Japonya, 1946): O-47(N)-2 (25 mm), O-56(N) (12 cm), O-44 (Japon ordusunun tavan ve menzil verisi).
//  - Sovyet: DŞK el kitabı (Voenizdat 1971), Traube, Справочник офицера-зенитчика (1946), 1941 uçaksavar topçusu savaş tüzüğü,
//    Lashkov (2025), pvo.guns.ru, NVA KS-19M2 verisi (1957–59 el kitapları), CIA raporları (1952, 1954), Jaeger Platoon (Fin ordusu).
//  - İngiliz: ra39-45.co.uk, historyofwar.org, NavWeaps. Rusça, Japonca ve İngilizce Vikipedi (yalnız orada olan değer tanımda söylenir).
//  Kaynaksız değerler (çoğunlukla dönüş hızı) tanımlarında "tahmin" diye yazılı; ağır topların etkili tavanı belgeli değilse kuraldan.
//
// Radarlı ve füzeli araçlar (2027-01-02; ikinci nesil jetlerin karşılığı, kaynakları tanımlarında):
//  - Gepard ve XM246: kendi atış kontrolüyle (`fcs`) kısa diziler (`burst`) atar. Arama radarları (`search`) gördüğü düşmanı, alçaktakini de, takımın
//    hava resmine bildirir. Mühimmatları sınırlıdır (`stock`): sakin anda ya da bitince yenilenir.
//  - Chaparral ve Strela-10M (`missile`): aynı anda tek hedef ve tek füze; sonucu belli olmadan yenisi atılmaz. Füze giden ya da başka bir füzeli
//    aracın hedef aldığı uçağa atılmaz, araçlar uçakları paylaşır. Dört füze bitince rampa baştan dolar. Yalnız ısı güdümlü: jeti arkadan uzaktan,
//    önden yakından görür; pistonluyu daha yakından.

import { Vector3 } from 'three';
import type { Structure } from './structure';
import type { World } from '../world';
import type { Aircraft } from '../aircraft/aircraft';
import type { Research } from '../tech';
import { lineOfSight } from '../terrain';
import { irSignal, launchFromRail, lockRange } from '../missiles';
import { MISSILES } from '../aircraft/stores';
import { AA_VEHICLE_GEO } from './aaVehicleGeo';
import { visibility } from '../ai/perception';
import { DEG, G } from '../../core/math';
import { L, lower } from '../../i18n';
import * as dm from '../dmath';
import { gauss, rand, rnd } from '../rng';

const NEED_RESEARCH = L('Araştırma gerekli', 'Research required');
const BUSY = L('Başka iş sürüyor', 'Another job is in progress');

// Silah tablosu ve mermi hesapları saf veri dosyasında (ansiklopedi de okur); burada aynen dışa aktarılır.
export * from './aaWeapons';
import { AA_WEAPONS, AA_WEAPON_ORDER, aaInNation, flightTime, shellDrag, vehicleFloor, vehicleMaxElev, vehicleWall, type AAWeaponDef, type AAWeaponId } from './aaWeapons';

/** Yavaşlayan merminin t saniyede düşüşü (m): boş uzaydaki ½gt²'den az. */
function shellDrop(w: AAWeaponDef, t: number): number {
  const T = 1 / (shellDrag(w) * w.muzzleVel);
  const u = t + T;
  return G * ((u * u - T * T) / 4 - ((T * T) / 2) * dm.log(u / T));
}

/** Batarya seviyesi yükseltme: gereken araştırma, süre ve maliyet (seviye 2, 3, 4; 2026-11-11'de ×1,5). */
const LEVELS: { req: string; time: number; cost: number }[] = [
  { req: 'hd_fort1', time: 60, cost: 2400 },
  { req: 'hd_fort2', time: 90, cost: 4750 },
  { req: 'hd_fort3', time: 140, cost: 8700 },
];

export type AASensorId = 'rangefinder' | 'predictor' | 'gunRadar' | 'proximity';

export interface AASensorDef {
  id: AASensorId;
  name: string;
  desc: string;
  requires: string;
  installTime: number;
  cost: number;
}

export const AA_SENSORS: Record<AASensorId, AASensorDef> = {
  rangefinder: {
    id: 'rangefinder', name: L('Optik telemetre', 'Optical rangefinder'), requires: 'hd_rangefinder', installTime: 30, cost: 1450,
    desc: L('Nişan hatası %15–25 azalır, hedef 1 sn daha çabuk alınır.', 'Aiming error drops by 15–25%, targets are acquired 1 s sooner.'),
  },
  predictor: {
    id: 'predictor', name: L('Mekanik atış hesaplayıcı', 'Mechanical predictor'), requires: 'hd_predictor', installTime: 40, cost: 2850,
    desc: L('Orta ve ağır toplarda ön nişan otomatik: hata %30–40 azalır.', 'Automatic lead for medium and heavy guns: error drops by 30–40%.'),
  },
  gunRadar: {
    id: 'gunRadar', name: L('Atış kontrol radarı', 'Gun-laying radar'), requires: 'hd_gunradar', installTime: 60, cost: 5550,
    desc: L('Hedefi gözle görmeden tam menzilde izler; ağır topların hatası yarıya iner.', 'Tracks targets at full range without seeing them; heavy gun error is halved.'),
  },
  proximity: {
    id: 'proximity', name: L('Yakınlık tapası', 'Proximity fuze'), requires: 'hd_vt', installTime: 30, cost: 4000,
    desc: L('Orta ve ağır mermiler hedefin yanında patlar: öldürücü yarıçap %50 büyür.', 'Medium and heavy shells burst next to the target: lethal radius grows by 50%.'),
  },
};

export interface AAMount {
  weapon: AAWeaponId;
  cooldown: number;
  /** Şarjörde kalan. */
  rounds: number;
  /** Takılmasına kalan süre (sn): bitene kadar ateş edemez. */
  install: number;
  installTotal: number;
  targetId: number | null;
  /** Hedef alma süresi (s). */
  acquire: number;
  retarget: number;
  /** Render için namlu yönü (radyan). */
  yaw: number;
  pitch: number;
  lastFire: number;
  /** Atılan mermi sayacı (kayda yazılmaz): çizim hangi namlunun ateşlediğini ve karede kaç atış olduğunu bundan bulur. */
  shots: number;
  /** Çukur numarası (0'dan): oyuncu topu istediği boş çukura koyabilir (2026-12-01); listedeki sıra değil. */
  pit: number;
  /** Mühimmatı sınırlı araç (`stock`): hedefsiz geçen süre (sn), yenilenen birimin dolan payı, boşaldığı için ateş edemiyor mu. */
  idle: number;
  fill: number;
  empty: boolean;
  /** Dizide kalan mermi (`burst`). */
  series: number;
  /** Havadaki füzesi (yoksa −1). */
  shotId: number;
}

export interface UpgradeOption {
  key: string;
  label: string;
  detail: string;
  time: number;
  /** Maliyet (kr). */
  cost: number;
  enabled: boolean;
  reason?: string;
}

interface UpgradeJob {
  key: string;
  label: string;
  left: number;
  total: number;
}

/** Görsel tespit menzili (m): tek avcı boyutunda hedef. Büyük uçak, sıkı kol ve yoğuşma izi çok daha uzaktan görülür. */
const VISUAL_RANGE = 5500;

/** Rampa hedefin bu kadar üstüne kalkar (rad): füze hızlanana dek alçalıp yere değmesin. */
const LOFT = 8 * DEG;
/** Füzenin ortalama hızının azamisine oranı (9M37M: 517 / 700 m/sn): uzaklaşan hedefe yetişebileceği mesafe. */
const MEAN_SPEED = 0.74;

const _aim = new Vector3();
const _v = new Vector3();
const _gun = new Vector3();
const _dir = new Vector3();
const _perp1 = new Vector3();
const _perp2 = new Vector3();
const _rel = new Vector3();

function wrapPi(a: number): number {
  return a - Math.round(a / (Math.PI * 2)) * Math.PI * 2;
}

export class AASite {
  level = 1;
  readonly mounts: AAMount[] = [];
  readonly sensors = new Set<AASensorId>();
  job: UpgradeJob | null = null;
  /** Mürettebat eğitimi (0.8 … 1.2). */
  crew = 0.8 + rnd() * 0.4;
  /** Takım geneli araştırmaların çarpanları (topçu okulu, gelişmiş mühimmat). */
  private crewMul = 1;
  private ammoMul = 1;
  /** Çalışan arama radarı (birden çoksa en uzun menzillisi). Haritadaki kapsama katmanı ve panel için; kurallar okumaz. */
  search: AAWeaponDef['search'];
  shotsFired = 0;
  /** İsabet ettirdiği uçak sayısı (mermi ya da patlama parçası; panel ve kayıt) ve düşürdüğü uçak sayısı. */
  hits = 0;
  kills = 0;
  /** Ateş anında hedefin bataryaya göre açısal hızı (rad/sn): takip gecikmesi. */
  private omega = 0;
  /** Arama radarının dönüşünün bitmesine kalan süre (sn). */
  private sweep = 0;

  constructor(initial: AAWeaponId[] = ['mg', 'mg']) {
    for (const w of initial) this.addMount(w);
  }

  /**
   * Yeni bataryanın topları tarafın ülkesinin başlangıç topu olur (ülke ağaçları, 2026-12-23: Alman bataryası 2 cm Flak ile kurulur).
   * Yuvalar yerinde değişir: ortak rastgele akışa yeniden dokunulmaz.
   */
  starterGuns(w: AAWeaponId): void {
    for (const m of this.mounts) {
      m.weapon = w;
      m.rounds = AA_WEAPONS[w].mag;
    }
  }

  /** Yuva sayısı: başta 2, tahkimatla 4. Seviye 3 ve 4 dayanıklılık verir; eski kayıtlarda fazla yuvası olan batarya onları korur. */
  get maxMounts(): number {
    return Math.max(this.mounts.length, this.level >= 2 ? 4 : 2);
  }

  /** Yuvaya depodaki topu tak: eski top varsa geri verilir, yenisi takma süresi boyunca ateş edemez. */
  placeGun(slot: number, w: AAWeaponId): AAWeaponId | null {
    const time = AA_WEAPONS[w].installTime;
    const m = this.mountAt(slot);
    if (!m) {
      this.addMount(w, slot);
      const n = this.mounts[this.mounts.length - 1];
      n.install = time;
      n.installTotal = time;
      return null;
    }
    const old = m.weapon;
    AASite.rearm(m, w);
    if (AA_WEAPONS[w].vehicle) AASite.restPose(m);
    m.install = time;
    m.installTotal = time;
    m.targetId = null;
    return old;
  }

  /** Çukurdaki top (yoksa undefined). */
  mountAt(pit: number): AAMount | undefined {
    return this.mounts.find((m) => m.pit === pit);
  }

  /** Top ekle: verilen çukura, verilmezse ilk boş çukura. */
  addMount(w: AAWeaponId, pit?: number): void {
    if (this.mounts.length >= 8) return;
    let p = pit ?? 0;
    if (pit === undefined) while (this.mounts.some((m) => m.pit === p)) p++;
    const m: AAMount = { pit: p, weapon: w, cooldown: rnd(), rounds: AA_WEAPONS[w].mag, install: 0, installTotal: 0, targetId: null, acquire: 0, retarget: 0, yaw: 0, pitch: 0.3, lastFire: -1e9, shots: 0, idle: 0, fill: 0, empty: false, series: 0, shotId: -1 };
    if (AA_WEAPONS[w].vehicle) AASite.restPose(m);
    this.mounts.push(m);
  }

  /**
   * Araçlı uçaksavarın gövdesinin pusula açısı (rad; namlu açısıyla aynı ölçü: 0 = -z, artı +x'e): araç yuvada önü batarya merkezine
   * dönük durur (siperine ileri girer, arkası ve yanları toprak setle korunur; kabinin üstündeki ölü bölge merkeze bakar).
   */
  static hullYaw(pit: number): number {
    const [ox, oz] = AASite.mountOffset(pit);
    return dm.atan2(-ox, oz);
  }

  /** Namlu pusula açısının araç gövdesine göre yönü (rad; 0 ileri, artı aracın soluna: aaVehicleGeo ölü bölge tablosunun ölçüsü). */
  static vehicleAz(yaw: number, pit: number): number {
    return wrapPi(AASite.hullYaw(pit) - yaw);
  }

  /**
   * Aracın dinlenme duruşu: namlular geriye (bataryanın dışına), yoksa ölü bölgesi en alçak yöne; 0,3 rad'dan ve ölü bölgeden yüksekte.
   */
  static restPose(m: AAMount): void {
    let best = Math.PI;
    let low = vehicleFloor(m.weapon, Math.PI);
    for (let k = 1; k <= 36 && low > 0.25; k++) {
      // Arkadan başlayıp iki yana açılarak ara
      const az = Math.PI + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * (Math.PI / 18);
      const f = vehicleFloor(m.weapon, az);
      if (f < low) {
        low = f;
        best = az;
      }
    }
    m.yaw = wrapPi(AASite.hullYaw(m.pit) - best);
    m.pitch = Math.min(vehicleMaxElev(m.weapon), Math.max(0.3, low + 0.05));
  }

  /** Silah çukurunun batarya merkezine göre yeri (m): komuta mevzisi çevresinde altıgen düzen. */
  static mountOffset(i: number): [number, number] {
    if (i >= 6) {
      // 4. seviyenin iki ek yuvası dış halkada
      const a = (i === 6 ? 0.5 : 3.64) + Math.PI / 6;
      return [dm.cos(a) * 66, dm.sin(a) * 66];
    }
    const a = (i / 6) * Math.PI * 2 + 0.5;
    return [dm.cos(a) * 42, dm.sin(a) * 42];
  }

  /**
   * Simde merminin çıktığı ve nişanın alındığı nokta: çukurun 2,5 m üstü. Çizim iz mermisini buradan modelin namlu ucuna
   * kaydırır (gameRenderer.ts tracerShift); sim namlunun yerini bilmez.
   */
  static gunPoint(s: Structure, pit: number, out: Vector3): Vector3 {
    const [ox, oz] = AASite.mountOffset(pit);
    return out.set(s.pos.x + ox, s.pos.y + 2.5, s.pos.z + oz);
  }

  options(research: Research): UpgradeOption[] {
    const out: UpgradeOption[] = [];
    // Ülke seçen taraf yalnız kendi ülkesinin toplarını (ve ülke ağaçlarından önce araştırdıklarını) takar
    // (füzeli araç yalnız fabrikadan: sayısı üs başına sınırlı, world.ts missileVehicles)
    const listed = (id: AAWeaponId) => !AA_WEAPONS[id].missile && (aaInNation(research.nation, id) || (!!AA_WEAPONS[id].requires && research.has(AA_WEAPONS[id].requires!)));
    const busy = this.job !== null;
    const free = this.mounts.length < this.maxMounts;
    for (const id of AA_WEAPON_ORDER) {
      if (!listed(id)) continue;
      const w = AA_WEAPONS[id];
      const unlocked = research.has(w.requires ?? undefined);
      out.push({
        key: `add:${id}`, label: L(`${w.short} ekle`, `Add ${w.short}`), detail: w.name, time: w.installTime, cost: w.cost,
        enabled: !busy && free && unlocked,
        reason: !unlocked ? NEED_RESEARCH : !free ? L('Boş yuva yok', 'No free slot') : busy ? BUSY : undefined,
      });
    }
    // En zayıf yuvayı yükselt
    let weakest = -1;
    for (let i = 0; i < this.mounts.length; i++) {
      if (weakest < 0 || AA_WEAPONS[this.mounts[i].weapon].rank < AA_WEAPONS[this.mounts[weakest].weapon].rank) weakest = i;
    }
    // Tek tip batarya: bütün yuvaları aynı topa çevir (değişen toplar iş bitene kadar ateş edemez)
    for (const id of AA_WEAPON_ORDER) {
      const w = AA_WEAPONS[id];
      const change = this.mounts.filter((m) => m.weapon !== id).length;
      if (!change || !listed(id) || !research.has(w.requires ?? undefined)) continue;
      out.push({
        key: `all:${id}`, label: L(`Hepsi ${w.short}`, `All ${w.short}`),
        detail: L(`Bütün yuvalar ${w.name} olur. İş bitene kadar değişen toplar ateş edemez.`, `All slots become ${w.name}. The guns being changed cannot fire until the job is done.`),
        time: Math.round(w.installTime * 0.8 * (1 + (change - 1) * 0.5)), cost: Math.round((w.cost * 0.85 * change) / 50) * 50, enabled: !busy, reason: busy ? BUSY : undefined,
      });
    }
    if (weakest >= 0) {
      const cur = AA_WEAPONS[this.mounts[weakest].weapon];
      for (const id of AA_WEAPON_ORDER) {
        const w = AA_WEAPONS[id];
        if (w.rank <= cur.rank || !listed(id) || !research.has(w.requires ?? undefined)) continue;
        out.push({
          key: `rep:${weakest}:${id}`, label: `${cur.short} → ${w.short}`, detail: L(`${weakest + 1}. yuvayı yenile`, `Replace slot ${weakest + 1}`),
          time: Math.round(w.installTime * 0.8), cost: Math.round((w.cost * 0.85) / 50) * 50, enabled: !busy, reason: busy ? BUSY : undefined,
        });
      }
    }
    for (const sid of Object.keys(AA_SENSORS) as AASensorId[]) {
      const sd = AA_SENSORS[sid];
      if (this.sensors.has(sid)) continue;
      const unlocked = research.has(sd.requires);
      out.push({
        key: `sen:${sid}`, label: L(`${sd.name} kur`, `Install ${lower(sd.name)}`), detail: sd.desc, time: sd.installTime, cost: sd.cost,
        enabled: !busy && unlocked, reason: !unlocked ? NEED_RESEARCH : busy ? BUSY : undefined,
      });
    }
    if (this.level < 4) {
      const lv = LEVELS[this.level - 1];
      const unlocked = research.has(lv.req);
      out.push({
        key: 'lvl', label: this.level === 1 ? L('Yuva sayısını 4 yap', 'Raise to 4 gun pits') : L(`Mevzi tahkimatı ${this.level}`, `Fortification ${this.level}`),
        detail: this.level === 1 ? L('İki yeni silah çukuru ve beton siper', 'Two new gun pits and concrete cover') : L('Batarya bomba ve rokete karşı dayanıklı olur: hasar −%15', 'The battery resists bombs and rockets better: damage −15%'),
        time: lv.time, cost: lv.cost, enabled: !busy && unlocked,
        reason: !unlocked ? NEED_RESEARCH : busy ? BUSY : undefined,
      });
    }
    return out;
  }

  start(key: string, research: Research): boolean {
    const opt = this.options(research).find((o) => o.key === key);
    if (!opt || !opt.enabled) return false;
    this.job = { key, label: opt.label, left: opt.time, total: opt.time };
    return true;
  }

  /** Yuvaya yeni silah: dolu gelir. */
  private static rearm(m: AAMount, w: AAWeaponId): void {
    m.weapon = w;
    m.rounds = AA_WEAPONS[w].mag;
    m.idle = m.fill = m.series = 0;
    m.empty = false;
    m.shotId = -1;
  }

  /** Boşalan aracın yeniden ateş edebilmesine kalan süre (sn; hazırsa 0). */
  reloadLeft(m: AAMount): number {
    const w = AA_WEAPONS[m.weapon];
    if (!w.stock || !m.empty) return 0;
    return (Math.max(0, w.mag * w.stock.ready - m.rounds - m.fill) * w.reload) / (w.mag * this.crew * this.crewMul);
  }

  /** Aracın eksik mühimmatının dolma süresi (sn, acemi mürettebatla; mühimmatı sınırsız topta 0). */
  static refillTime(m: AAMount): number {
    const w = AA_WEAPONS[m.weapon];
    return w.stock ? (Math.max(0, w.mag - m.rounds - m.fill) * w.reload) / w.mag : 0;
  }

  /** Depodan eksik gelen araç: dolmasına bu kadar süre var (world.ts installGun). */
  static setLoad(m: AAMount, left: number, empty: boolean): void {
    const w = AA_WEAPONS[m.weapon];
    const have = Math.max(0, w.mag - (left * w.mag) / w.reload);
    m.rounds = Math.floor(have);
    m.fill = have - m.rounds;
    m.empty = empty || m.rounds <= 0;
  }

  private finishJob(): string {
    const job = this.job!;
    this.job = null;
    const [kind, a, b] = job.key.split(':');
    if (kind === 'add') this.addMount(a as AAWeaponId);
    else if (kind === 'rep') {
      AASite.rearm(this.mounts[Number(a)], b as AAWeaponId);
    }
    else if (kind === 'all') {
      for (const m of this.mounts) {
        if (m.weapon === a) continue;
        AASite.rearm(m, a as AAWeaponId);
      }
    } else if (kind === 'sen') this.sensors.add(a as AASensorId);
    else if (kind === 'lvl') this.level++;
    return job.label;
  }

  /** Bakım/yükseltme altındaki yuva ateş edemez. */
  private isOffline(i: number): boolean {
    if (!this.job) return false;
    const [kind, a] = this.job.key.split(':');
    if (kind === 'rep') return i === Number(a);
    return kind === 'all' && this.mounts[i].weapon !== a;
  }

  /** Takılmakta olan yuva. */
  private installing(i: number): boolean {
    return this.mounts[i].install > 0;
  }

  /** Bütün yuvalarda aynı top varsa o; karışık ya da boş bataryada yok. */
  get uniformGun(): AAWeaponId | null {
    const first = this.mounts[0]?.weapon ?? null;
    return first && this.mounts.every((m) => m.weapon === first) ? first : null;
  }

  update(world: World, s: Structure, dt: number): void {
    if (this.job && s.active) {
      this.job.left -= world.instant(s.team, 'build') ? this.job.left : dt;
      if (this.job.left <= 0) {
        // İş bir kez bitirilir (L iki dilin metnini de kurar)
        const done = this.finishJob();
        world.log(L(`${s.name}: ${done} tamamlandı`, `${s.name}: ${done} complete`), s.team, 'defense');
      }
    }
    if (!s.active) return;
    const research = world.teams[s.team].research;
    this.crewMul = research.has('hd_crew') ? 1.22 : 1;
    this.ammoMul = research.has('hd_ammo') ? 1.15 : 1;
    const effective = Math.ceil(this.mounts.length * (s.hp / s.maxHp));
    const down = this.downMask(effective);
    const intel = world.teams[s.team].intel;
    let eye: AAWeaponDef['search'];
    for (let i = 0; i < this.mounts.length; i++) {
      // Sandbox anında inşaat: top takma da beklemez (yükseltme işleri gibi)
      if (this.mounts[i].install > 0) this.mounts[i].install = world.instant(s.team, 'build') ? 0 : Math.max(0, this.mounts[i].install - dt);
      const m = this.mounts[i];
      const w = AA_WEAPONS[m.weapon];
      if (down & (1 << i) || this.isOffline(i) || this.installing(i)) {
        // Susan füzeli aracın hedefi ötekilere kalır
        if (w.missile) m.targetId = null;
        continue;
      }
      if (w.search && (!eye || w.search.range > eye.range)) eye = w.search;
      AASite.gunPoint(s, m.pit, _gun);
      m.cooldown = Math.max(m.cooldown - dt, -0.05);
      if (w.stock && this.resupply(world, s, m, w, dt)) continue;
      const waiting = !!w.missile && this.shotAway(world, m, w);
      m.retarget -= dt;
      if (m.retarget <= 0 && !waiting) {
        m.retarget = 0.5 + rnd() * 0.3;
        const t = this.pickTarget(world, s, w, m.targetId, m);
        if (t?.id !== m.targetId) {
          m.targetId = t?.id ?? null;
          let acq = (w.react ?? 4) / (this.crew * this.crewMul);
          if (w.react) {
            // Kendi tepki süresi olan araç: hava resminde olan hedefi daha çabuk bulur
            if (t && intel.contacts.has(t.id)) acq *= 0.75;
            m.series = w.burst?.n ?? 0;
          } else {
            if (this.sensors.has('rangefinder')) acq -= 1;
            if (this.sensors.has('predictor') && w.medium) acq -= 0.5;
            if (this.sensors.has('gunRadar')) acq -= 1.5;
            if (t && intel.contacts.has(t.id)) acq -= 1;
          }
          m.acquire = Math.max(0.8, acq);
        }
      }
      const tgt = m.targetId !== null ? world.aircraftById(m.targetId) : undefined;
      if (!tgt || tgt.status !== 'flying') {
        m.targetId = null;
        continue;
      }
      this.leadPoint(_gun, tgt, w, _aim);
      _dir.subVectors(_aim, _gun);
      // Namlu dönüş hızıyla sınırlı: hızla yakından geçen uçağa yetişemez (alçak taarruzun uçaksavara karşı üstünlüğü)
      const wantYaw = dm.atan2(_dir.x, -_dir.z);
      let wantPitch = dm.atan2(_dir.y, dm.hypot2(_dir.x, _dir.z)) + (w.missile ? LOFT : 0);
      const step = w.slew * DEG * dt;
      const rise = w.slewEl ? w.slewEl * DEG * dt : step;
      let dy = wrapPi(wantYaw - m.yaw);
      let blocked = false;
      if (w.vehicle) {
        // Araç: namlu kabinin ve gövdenin üstünden ancak ölü bölgenin üstünde geçer (önce yükselir, sonra döner); hedef ölü bölgede
        // ya da beşiğin sınırının üstündeyse ateş edemez
        const hull = AASite.hullYaw(m.pit);
        const top = vehicleMaxElev(m.weapon);
        const floorWant = vehicleFloor(m.weapon, wrapPi(hull - wantYaw));
        blocked = wantPitch < floorWant || wantPitch > top;
        wantPitch = Math.min(top, Math.max(floorWant, wantPitch));
        // Hiç geçilemeyen dilim kısa yoldaysa uzun yoldan dön
        if (vehicleWall(m.weapon)) {
          for (let k = 1; k <= 18; k++) {
            if (vehicleFloor(m.weapon, wrapPi(hull - (m.yaw + (dy * k) / 18))) > top) {
              dy += dy > 0 ? -Math.PI * 2 : Math.PI * 2;
              break;
            }
          }
        }
        const next = wrapPi(m.yaw + Math.max(-step, Math.min(step, dy)));
        const floorNext = vehicleFloor(m.weapon, wrapPi(hull - next));
        // Namlu ancak ölü bölgenin üstündeyken döner; ölü bölgenin içinde kalmışsa (eski kayıt, beşik sınırı) alçalan yöne çıkabilir
        if (floorNext <= m.pitch + 0.002 || floorNext < vehicleFloor(m.weapon, wrapPi(hull - m.yaw))) m.yaw = next;
        m.pitch += Math.max(-rise, Math.min(rise, Math.max(wantPitch, floorNext) - m.pitch));
      } else {
        const dp = wantPitch - m.pitch;
        m.yaw = wrapPi(m.yaw + Math.max(-step, Math.min(step, dy)));
        m.pitch += Math.max(-step, Math.min(step, dp));
      }
      const off = dm.hypot2(wrapPi(wantYaw - m.yaw) * dm.cos(wantPitch), wantPitch - m.pitch);
      if (m.acquire > 0) {
        m.acquire -= dt;
        continue;
      }
      if (w.missile) {
        if (!waiting && !blocked && off < 4 * DEG && m.cooldown <= 0 && this.missileReaches(w, tgt)) this.launch(world, s, m, w, tgt);
        continue;
      }
      if (blocked || off > (w.kind === 'flak' ? 3 : 1.5) * DEG) continue;
      tgt.velocity(_v);
      _rel.subVectors(tgt.pos, _gun);
      this.omega = _perp1.crossVectors(_rel, _v).length() / Math.max(_rel.lengthSq(), 1);
      while (m.cooldown <= 0) {
        m.cooldown += (1 / w.rate) * rand(0.85, 1.15);
        this.fire(world, s, m, w, i);
        if (w.kind === 'tracer') tgt.aaFireTime = world.time;
        if (w.burst && --m.series <= 0) {
          m.series = w.burst.n;
          m.cooldown += w.burst.pause;
        }
        if (w.stock) {
          if (--m.rounds > 0) continue;
          m.empty = true;
          break;
        }
        if (w.mag > 0 && --m.rounds <= 0) {
          // Şarjör bitti: eğitimli mürettebat daha çabuk değiştirir
          m.rounds = w.mag;
          m.cooldown += w.reload / (this.crew * this.crewMul);
        }
      }
    }
    this.search = eye;
    if (eye) {
      this.sweep -= dt;
      if (this.sweep <= 0) {
        this.sweep = eye.turn;
        this.scan(world, s, eye);
      }
    }
  }

  /** Aracın mühimmatı: hedefsiz kalınca ya da boşalınca birer birer yenilenir. Ateş edemiyorsa (yeniden doluyorsa) true. */
  private resupply(world: World, s: Structure, m: AAMount, w: AAWeaponDef, dt: number): boolean {
    const st = w.stock!;
    if (m.empty) m.targetId = null;
    m.idle = m.targetId === null ? m.idle + dt : 0;
    if (m.rounds < w.mag && (m.empty || m.idle > st.quiet)) {
      // Sandbox ikmali: boşalan araç son füzesinin sonucu belli olunca dolu
      m.fill += world.instant(s.team, 'supply') ? (m.shotId >= 0 && world.missileById(m.shotId) ? 0 : w.mag) : (dt * w.mag * this.crew * this.crewMul) / w.reload;
      while (m.fill >= 1 && m.rounds < w.mag) {
        m.fill--;
        m.rounds++;
      }
      if (m.rounds >= w.mag) m.fill = 0;
      if (m.empty && m.rounds >= w.mag * st.ready) m.empty = false;
    }
    return m.empty;
  }

  /** Atılan füze hâlâ hedefini izliyor mu. Sonuç belli olunca (vurdu, kaçırdı, kilidi koptu) nişancı hedefi yeniden alır. */
  private shotAway(world: World, m: AAMount, w: AAWeaponDef): boolean {
    if (m.shotId < 0) return false;
    const f = world.missileById(m.shotId);
    if (f && f.targetId >= 0) return true;
    m.shotId = -1;
    m.retarget = 0;
    m.acquire = (w.react! * 0.5) / (this.crew * this.crewMul);
    return false;
  }

  /** Bu uçağa dost bir füze gidiyor mu, ya da başka bir füzeli araç onu hedef aldı mı (araçlar uçakları paylaşır). */
  private claimed(world: World, s: Structure, m: AAMount, ac: Aircraft): boolean {
    for (const f of world.missiles) if (f.team === s.team && f.targetId === ac.id) return true;
    for (const o of world.structures) {
      if (!o.aa || o.team !== s.team || !o.active) continue;
      for (const q of o.aa.mounts) if (q !== m && q.targetId === ac.id && AA_WEAPONS[q.weapon].missile) return true;
    }
    return false;
  }

  /** Füze hedefe yetişir mi (uzaklaşan hedefin aldığı yol da sayılır) ve başlığı onu görüyor mu. _gun rampanın yeri. */
  private missileReaches(w: AAWeaponDef, tgt: Aircraft): boolean {
    const def = MISSILES[w.missile!.id];
    _rel.subVectors(tgt.pos, _gun);
    const d = _rel.length();
    if (d < w.missile!.min) return false;
    _rel.divideScalar(d);
    tgt.velocity(_v);
    const away = Math.max(0, _v.dot(_rel));
    return d <= w.range * (1 - away / (w.muzzleVel * MEAN_SPEED)) && lockRange(def, irSignal(tgt, _rel, def)) >= d;
  }

  private launch(world: World, s: Structure, m: AAMount, w: AAWeaponDef, tgt: Aircraft): void {
    const def = MISSILES[w.missile!.id];
    const cp = dm.cos(m.pitch);
    const dir = new Vector3(dm.sin(m.yaw) * cp, dm.sin(m.pitch), -dm.cos(m.yaw) * cp);
    m.shotId = launchFromRail(world, s, def, tgt, AASite.railPoint(s, m, w.mag - m.rounds, new Vector3()), dir, w.missile!.rail).id;
    m.lastFire = world.time;
    m.shots++;
    this.shotsFired++;
    m.cooldown = 1;
    if (--m.rounds <= 0) m.empty = true;
    const km = (tgt.pos.distanceTo(_gun) / 1000).toFixed(1);
    world.log(L(`${s.name}: ${def.short} ateşledi, hedef ${tgt.callsign} (${km.replace('.', ',')} km)`, `${s.name}: ${def.short} away at ${tgt.callsign} (${km} km)`), s.team, 'combat');
  }

  /** k. füzenin rampadaki yeri: kulenin ve rampanın açısıyla, modelin ölçüsünden (aaVehicleGeo; yoksa çukurun 2,5 m üstü). */
  static railPoint(s: Structure, m: AAMount, k: number, out: Vector3): Vector3 {
    AASite.gunPoint(s, m.pit, out);
    const g = AA_VEHICLE_GEO[m.weapon];
    if (!g) return out;
    const [px, py, pz] = g.pitch;
    const [tx, ty, tz] = g.tips[k % g.tips.length];
    const sy = dm.sin(m.yaw);
    const cy = dm.cos(m.yaw);
    const sp = dm.sin(m.pitch);
    const cp = dm.cos(m.pitch);
    // Araçta +x sol, +z ileri: ileri = (sin yaw, −cos yaw), sol = (−cos yaw, −sin yaw)
    const fwd = pz + tz * cp - ty * sp;
    const left = px + tx;
    return out.set(out.x + sy * fwd - cy * left, s.pos.y + py + tz * sp + ty * cp, out.z - cy * fwd - sy * left);
  }

  /** Arama radarının bir dönüşü: menzildeki, huzmenin altındaki ve arazinin saklamadığı düşmanlar takımın hava resmine girer. */
  private scan(world: World, s: Structure, r: NonNullable<AAWeaponDef['search']>): void {
    const intel = world.teams[s.team].intel;
    for (const ac of world.aircraft) {
      if (ac.team === s.team || !ac.airborne || ac.santa) continue;
      if (AASite.searchSees(s, r, ac.pos.x, ac.pos.y, ac.pos.z)) intel.report(ac, 'radar', world.time);
    }
  }

  /** Arama radarı bu noktayı görüyor mu (menzil, huzmenin üst açısı, arazi): tarama ve haritadaki kapsama aynı kuralı kullanır. */
  static searchSees(s: Structure, r: NonNullable<AAWeaponDef['search']>, x: number, y: number, z: number): boolean {
    const d = dm.hypot2(x - s.pos.x, z - s.pos.z);
    if (d > r.range || dm.atan2(y - s.pos.y, d) > r.elev * DEG) return false;
    return lineOfSight(s.pos.x, s.pos.y + 4, s.pos.z, x, y, z);
  }

  /**
   * Hasarlı bataryada susan yuvalar (bit maskesi; susan sayısı bataryanın hasarıyla orantılı): önce korunmasız silahlar (toplar,
   * kamyonlar, açık platformlar), sonra zırhlı araçlar, en son kapalı taretliler; aynı korunmadakiler listenin sonundan. Toplarda
   * eskisiyle aynı (listenin sonundan).
   */
  private downMask(effective: number): number {
    let down = this.mounts.length - effective;
    let mask = 0;
    for (let a = 0; a <= 2 && down > 0; a++) {
      for (let i = this.mounts.length - 1; i >= 0 && down > 0; i--) {
        if ((AA_WEAPONS[this.mounts[i].weapon].vehicle?.armor ?? 0) !== a) continue;
        mask |= 1 << i;
        down--;
      }
    }
    return mask;
  }

  /** Bataryanın etkili menzili ve tavanı (en uzun menzilli yuvaya göre): uçakların rota planı için. */
  envelope(): { range: number; ceiling: number } {
    let range = 0;
    let ceiling = 0;
    let top = 0;
    let missile = false;
    for (const m of this.mounts) {
      const w = AA_WEAPONS[m.weapon];
      top = Math.max(top, w.ceiling);
      if (w.missile) missile = true;
      if (w.range > range) {
        range = w.range;
        ceiling = w.ceiling;
      }
    }
    // Füzeli aracın menzili yanındaki toptan uzun, tavanı alçak olabilir
    return { range, ceiling: missile ? top : ceiling };
  }

  private pickTarget(world: World, s: Structure, w: AAWeaponDef, current: number | null, m: AAMount): Aircraft | null {
    // Kendi radarı olan araç (M163, ZSU-23-4) bataryanın radarı gibi görüşten bağımsız bulur
    const radar = this.sensors.has('gunRadar') || !!w.radar;
    const hull = w.vehicle ? AASite.hullYaw(m.pit) : 0;
    // Füzeli araç yaklaşan hedefi menzile girmeden izlemeye başlar
    const reach = w.missile ? w.range * 1.15 : w.range;
    let best: Aircraft | null = null;
    let bestScore = Infinity;
    for (const ac of world.aircraft) {
      // Noel Baba'yı yalnız uçaklar düşürebilir (santa.ts)
      if (ac.team === s.team || !ac.airborne || ac.santa) continue;
      const above = ac.pos.y - s.pos.y;
      if (above < 25 || above > w.ceiling) continue;
      const d = ac.pos.distanceTo(s.pos);
      if (d > reach) continue;
      // Optik nişan: yüksekteki bombardıman kutusu (büyük, kalabalık, yoğuşma izli) 15 km'den görülür; ağır flak ancak
      // böyle iş görürdü (eski sabit 5,5–7,4 km'lik menzilde 7 km'deki B-17'yi neredeyse tepeden geçerken görüyordu)
      const seeRange = radar ? reach : VISUAL_RANGE * Math.sqrt(ac.spec.size / 6.5) * visibility(ac);
      if (d > seeRange) continue;
      if (w.missile && this.claimed(world, s, m, ac)) continue;
      if (!lineOfSight(s.pos.x, s.pos.y + 3, s.pos.z, ac.pos.x, ac.pos.y, ac.pos.z)) continue;
      let score = d;
      // Namlunun izleyemeyeceği kadar hızlı kayan hedef (yakından geçen alçak uçak) seçilmez
      ac.velocity(_v);
      _rel.subVectors(ac.pos, s.pos);
      const om = _perp1.crossVectors(_rel, _v).length() / Math.max(_rel.lengthSq(), 1);
      if (om > w.slew * DEG * 1.2) score *= 3;
      if (ac.spec.role !== 'fighter') score *= 0.7;
      if (ac.id === current) score *= 0.6;
      // Füzenin şu an yetişemeyeceği ya da görmediği hedef sonraya kalır
      if (w.missile && !this.missileReaches(w, ac)) score *= 2.5;
      if (w.vehicle) {
        // Aracın ölü bölgesindeki hedef (alçaktan kabinin üstünden gelen) ancak oradan çıkınca vurulur: başkası yeğlenir
        const dx = ac.pos.x - _gun.x;
        const dz = ac.pos.z - _gun.z;
        const el = dm.atan2(ac.pos.y - _gun.y, dm.hypot2(dx, dz));
        // Beşiğin yükselemeyeceği kadar dik duran hedef de (Sd.Kfz. 251/21: en çok 49°)
        if (el < vehicleFloor(w.id, wrapPi(hull - dm.atan2(dx, -dz))) || el > vehicleMaxElev(w.id)) score *= 4;
      }
      if (score < bestScore) {
        bestScore = score;
        best = ac;
      }
    }
    return best;
  }

  /** Merminin uçuş süresine göre ön nişan noktası (yerçekimi düşüşü dahil). */
  private leadPoint(gun: Vector3, tgt: Aircraft, w: AAWeaponDef, out: Vector3): Vector3 {
    if (w.missile) return out.copy(tgt.pos);
    tgt.velocity(_v);
    let tof = flightTime(w, tgt.pos.distanceTo(gun));
    for (let k = 0; k < 2; k++) {
      out.copy(tgt.pos).addScaledVector(_v, tof);
      tof = flightTime(w, out.distanceTo(gun));
    }
    if (w.kind === 'tracer') out.y += shellDrop(w, tof);
    return out;
  }

  private errorMul(w: AAWeaponDef): number {
    let m = 1 / (this.crew * this.crewMul);
    if (this.sensors.has('rangefinder')) m *= w.kind === 'flak' ? 0.75 : 0.85;
    if (this.sensors.has('predictor') && w.medium) m *= 0.62;
    if (this.sensors.has('gunRadar') || w.radar) m *= w.kind === 'flak' ? 0.45 : 0.7;
    return m;
  }

  private fire(world: World, s: Structure, m: AAMount, w: AAWeaponDef, mi: number): void {
    m.lastFire = world.time;
    m.shots++;
    this.shotsFired++;
    const prox = this.sensors.has('proximity') && w.medium && !w.fcs;
    if (w.kind === 'flak') {
      const d = _aim.distanceTo(_gun);
      const err = (20 + d * 0.02) * this.errorMul(w) * (w.aim ?? 1);
      const burst = _aim.clone();
      burst.x += gauss() * err;
      burst.y += gauss() * err * 0.7;
      burst.z += gauss() * err;
      world.scheduleFlak(burst, flightTime(w, d), s.team, w.damage * this.ammoMul, w.burstRadius * (prox ? 1.5 : 1), s.name, s.id);
      return;
    }
    // İzli mermi: nişan yönüne açısal hata ekle
    _dir.subVectors(_aim, _gun).normalize();
    // Takip gecikmesi: açısal hızla kayan hedefte nişancı hep biraz geride (~0,1 sn)
    const sigma = w.fcs
      ? (w.dispersion + w.fcs.err) / (this.crew * this.crewMul) + this.omega * w.fcs.lag
      : (w.dispersion + 0.014) * this.errorMul(w) + this.omega * 0.1;
    _perp1.set(-_dir.z, 0, _dir.x);
    if (_perp1.lengthSq() < 1e-6) _perp1.set(1, 0, 0);
    _perp1.normalize();
    _perp2.crossVectors(_dir, _perp1);
    _dir.addScaledVector(_perp1, gauss() * sigma).addScaledVector(_perp2, gauss() * sigma).normalize();
    const flight = flightTime(w, Math.min(_aim.distanceTo(_gun) * 1.25, w.range * 1.1));
    world.spawnShot({
      pos: _gun.clone(),
      vel: _dir.clone().multiplyScalar(w.muzzleVel),
      life: w.burstRadius > 0 ? flight : flightTime(w, w.range),
      drag: shellDrag(w),
      team: s.team,
      ownerId: -s.id,
      damage: w.damage * this.ammoMul,
      caliber: w.caliber,
      burstRadius: w.burstRadius * (prox ? 1.5 : 1),
      proximity: prox,
      tracer: true,
      sourceName: s.name,
      mount: mi,
      shot: m.shots,
      born: world.time,
    });
  }
}
