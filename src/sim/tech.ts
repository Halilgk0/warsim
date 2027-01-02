// Araştırma: üç ağaç ve üç eşzamanlı araştırma hattı.
//
//  - Teknoloji (modifikasyonlar): dönem dönem motor, gövde, silah, nişan ve yakıt geliştirmeleri. Araştıran tarafın
//    uygun uçaklarına etki eder (mods.ts).
//  - Hava savunma: toplar, nişan aletleri, tahkimat, gözcü ve radar. Kendi hattında ilerler, uçak geliştirmelerini bekletmez.
//  - Araç ağacı: gerçek uçaklar, hat hat (dönüş avcısı, enerji avcısı, ağır avcı, taarruz, pike, bombardıman).
//    Bir uçağı açmak için yalnız temel şeyler gerekir: hattaki önceki uçak ve uçağı mümkün kılan motor/kanat
//    teknolojisi. Donanım (nişangâh, hidrolik kumanda, kabarcık kokpit, acil güç, silah geliştirmeleri…) uçağı açmaz,
//    araştırıldıkça uçağın değerlerine eklenir. Her taraf (oyuncu ya da bot) kendi araştırmasını yapar.
//
// Araştırma oyun zamanında süre alır; savaştan kazanılan puan (düşürme, isabet, görev) havuzda birikir ve
// araştırmayı en fazla iki kat hızlandırır.

import { computeMods, type ModEffects } from './mods';
import { SPECS, type AircraftSpec } from './aircraft/specs';
import { EN, L } from '../i18n';
import { TECH_EN } from './techEn';
import { NATION_HIDE, NATION_NODES, NATION_REQ, NATION_TEXT, type NationNode } from './nationTech';
import type { NationId } from './nations';
import { AA_NATION_GUNS, AA_STARTER, AA_WEAPONS, AA_WEAPON_ORDER, aaStarter, type AAClass, type AAWeaponId } from './structures/aaWeapons';

export type TechKind = 'mod' | 'aircraft' | 'aa' | 'radar';
export type ModCategory = 'motor' | 'govde' | 'silah' | 'nisan' | 'menzil' | 'maden';
export type AircraftLine = 'hafif' | 'enerji' | 'agir' | 'taarruz' | 'pike' | 'bombardiman';
export type AAGroup = 'silah' | 'nisan' | 'tahkimat';
export type Era = 1 | 2 | 3 | 4;
export type Slot = 'tech' | 'vehicle' | 'defense';
export const SLOT_ORDER: Slot[] = ['tech', 'vehicle', 'defense'];

export interface TechNode {
  id: string;
  name: string;
  kind: TechKind;
  era: Era;
  cat?: ModCategory;
  line?: AircraftLine;
  rank?: number;
  specId?: string;
  group?: AAGroup;
  /** Hava savunma/radar ağacındaki sütun. */
  tier: number;
  time: number;
  requires: string[];
  desc: string;
  /** Kısa etki özeti (kartta gösterilir). */
  effect?: string;
  /** Başlangıçta açık. */
  starting?: boolean;
  /** Bu sürümde araştırılamaz (sonraki aşama). */
  future?: boolean;
  /** Araştırma panosu aşaması (yoksa nesilden: pervaneli 1, jet 2). */
  stage?: number;
  /** Yeni eklenen uçak (erken erişim listesi): panoda kartın köşesinde sarı kuşak. */
  fresh?: boolean;
  /** Yalnız bu ülkeyi seçen tarafın mühendislik düğümü (erken erişim, nationTech.ts). */
  nation?: NationId;
  /**
   * Ortak ağaçtaki (ülke yollarından önceki) önkoşullar ve pano aşaması. Ülkesiz (karışık) harekât bunlarla oynar: eski kayıtlar
   * ülke seçimine geçmeden eski ağaçla aynen sürer (2026-12-10). Yalnız ülke yollarının değiştirdiği uçak düğümlerinde var.
   */
  shared?: { requires: string[]; stage?: number };
}

export const ERA_NAMES: Record<Era, string> = {
  1: L('Erken pervaneli dönem · 1936–1941', 'Early piston era · 1936–1941'),
  2: L('Gelişmiş pervaneli dönem · 1941–1945', 'Late piston era · 1941–1945'),
  3: L('İlk jetler · 1944–1955', 'First jets · 1944–1955'),
  4: L('İkinci nesil jetler ve füzeler · 1955–1978', 'Second-generation jets and missiles · 1955–1978'),
};

export const CAT_NAMES: Record<ModCategory, string> = {
  motor: L('Motor', 'Engine'),
  govde: L('Gövde ve zırh', 'Airframe and armour'),
  silah: L('Silah', 'Weapons'),
  nisan: L('Nişan ve elektronik', 'Sights and electronics'),
  menzil: L('Yakıt ve menzil', 'Fuel and range'),
  maden: L('Maden', 'Mining'),
};

export const CAT_ICONS: Record<ModCategory, string> = { motor: '⚙', govde: '⛨', silah: '✦', nisan: '◎', menzil: '⛽', maden: '⛏' };

export const LINE_NAMES: Record<AircraftLine, string> = {
  hafif: L('Avcı · dönüş', 'Fighter · turn'),
  enerji: L('Avcı · enerji', 'Fighter · energy'),
  agir: L('Ağır avcı · avcı-bombardıman', 'Heavy fighter · fighter-bomber'),
  taarruz: L('Taarruz', 'Ground attack'),
  pike: L('Pike bombardıman', 'Dive bomber'),
  bombardiman: L('Bombardıman', 'Bomber'),
};

export const LINE_ORDER: AircraftLine[] = ['hafif', 'enerji', 'agir', 'taarruz', 'pike', 'bombardiman'];

export const RANK_NAMES: Record<number, string> = {
  1: 'I · 1936–40', 2: 'II · 1940–42', 3: 'III · 1942–44', 4: 'IV · 1944–45', 5: L('V · ilk jetler', 'V · first jets'), 6: L('VI · ok kanat', 'VI · swept wing'),
  7: L('VII · ikinci nesil', 'VII · second generation'), 8: L('Sonraki aşama', 'Next stage'),
};

export const AA_GROUP_NAMES: Record<AAGroup, string> = {
  silah: L('Silahlar', 'Guns'), nisan: L('Nişan ve atış kontrolü', 'Sighting and fire control'), tahkimat: L('Tahkimat', 'Fortification'),
};

const mod = (
  id: string, name: string, era: Era, cat: ModCategory, time: number, requires: string[], desc: string, effect: string,
): TechNode => ({ id, name, kind: 'mod', era, cat, tier: era, time, requires, desc, effect });

const ac = (
  specId: string, line: AircraftLine, rank: number, time: number, requires: string[], o: Partial<TechNode> = {},
): TechNode => ({
  id: `ac_${specId}`, name: specId, kind: 'aircraft', era: rank <= 1 ? 1 : rank <= 4 ? 2 : rank <= 6 ? 3 : 4,
  line, rank, specId, tier: rank, time, requires, desc: '', ...o,
});

/** Ülkeye özel mühendislik düğümü (nationTech.ts). */
const nationMod = (n: NationNode): TechNode => ({
  id: n.id, name: n.name, kind: 'mod', era: n.era, cat: n.cat, tier: n.era, time: n.time, requires: n.requires, desc: n.desc, effect: n.effect, nation: n.nation,
});

/** Erken erişimin uçakları ana oyunda yok: panoda "yeni" diye işaretlenir (kullanıcı, 2026-12-09). */
const fresh = (list: TechNode[]): TechNode[] => list.map((t) => ({ ...t, fresh: true }));

export const TECH: TechNode[] = [
  // ================================================================ Modifikasyonlar — 1. dönem
  mod('m_vp_prop', 'Sabit devirli pervane', 1, 'motor', 60, [],
    'Pervane palalarının açısı uçuşta otomatik ayarlanır: kalkış, tırmanış ve alçak hızda çok daha fazla itki.', '+%18 statik itki'),
  mod('m_v12', 'Gelişmiş V12 sıra motor', 1, 'motor', 110, ['m_vp_prop'],
    'Sıvı soğutmalı V12 motorlarda daha yüksek devir ve sıkıştırma. Spitfire, Bf 109 F ve Bf 110 hattını açar.', 'Sıra motorlar +%6 güç'),
  mod('m_100oct', '100 oktan yakıt', 1, 'motor', 90, ['m_v12'],
    'Yüksek oktanlı yakıtla süperşarj basıncı artırılır: kritik irtifanın altında belirgin güç artışı.', 'Alçakta +%14 güç'),
  mod('m_radial1', 'Çift sıra radyal motor', 1, 'motor', 110, ['m_vp_prop'],
    'Hava soğutmalı, dayanıklı 14 silindirli radyal motorlar.', 'Radyal motorlar +%6 güç'),
  mod('self_sealing', 'Kendini sızdırmaz yakıt deposu', 1, 'govde', 80, [],
    'Kauçuk katmanlı depo mermi deliğini kendiliğinden kapatır: sızıntı, yangın ve depo infilakı ihtimali çok azalır. 1941 sonrası tasarımlarda fabrikadan gelir (Japon uçakları hariç); bu araştırma eski ve korumasız uçaklara uygular.', 'Sızıntı/yangın ×0,4'),
  mod('pilot_armor', 'Pilot zırhı ve zırhlı ön cam', 1, 'govde', 70, [],
    'Koltuk arkasında çelik plaka, önde kurşun geçirmez cam. Arkadan gelen mermiler pilotu çok daha az yaralar.', 'Pilot isabeti ×0,4'),
  mod('a_metal', 'Gerilimli metal kaplama', 1, 'govde', 90, [],
    'Kumaş kaplama yerine yük taşıyan alüminyum kaplama: gövde isabetlere daha dayanıklı.', '+%12 gövde dayanımı'),
  mod('w_mg8', 'Kanat makineli bataryası', 1, 'silah', 60, [],
    'Kanatlarda daha büyük mühimmat kutuları ve ısıtmalı makineliler.', 'Makineli mühimmatı +%25'),
  mod('w_20mm', '20 mm kanat topu', 1, 'silah', 110, ['w_mg8'],
    'Patlayıcı mermili 20 mm toplar; tamburlu besleme yerine daha büyük şarjörler. Toplu avcıları açar.', 'Top mühimmatı +%30'),
  mod('w_turret', 'Çift namlulu savunma makineli', 1, 'silah', 90, [],
    'Bombardıman ve pike uçaklarının nişancı yerlerinde çift namlu.', 'Taret atış hızı +%40'),
  mod('n_reflector', 'Refleks nişangâh', 1, 'nisan', 60, [],
    'Ön camdaki ışıklı nişan halkası: pilot hedefe daha isabetli nişan alır.', 'Avcı nişan hatası −%15'),
  mod('bombsight2', 'Gelişmiş bomba nişangâhı', 1, 'nisan', 110, [],
    'Rüzgâr ve sürüklenme hesaplayan jiroskoplu nişangâh: yatay bombardımanda isabet iki katına çıkar.', 'Yatay bombardıman hatası ×0,5'),
  mod('n_divesight', 'Pike nişangâhı ve otomatik toparlanma', 1, 'nisan', 90, [],
    'Dalış açısı göstergesi ve bombayı bırakınca uçağı otomatik toparlayan sistem.', 'Pike isabet hatası −%40'),
  mod('n_recon', 'Hedef keşif fotoğrafları', 1, 'nisan', 100, ['bombsight2'],
    'Keşif uçuşlarında çekilen hedef fotoğraflarıyla brifing: pilotlar hedefi önceden tanır. Bütün saldırı görevlerinde başarı ihtimalini artırır.', 'Saldırı nişan hatası −%25'),
  mod('drop_tanks', 'Atılabilir yakıt tankı', 1, 'menzil', 60, [],
    'Avcılara gövde altı yakıt tankı. Çatışmaya girerken tank atılır.', 'Dış tank kullanılabilir'),
  // ================================================================ Modifikasyonlar — 2. dönem
  mod('m_2stage', 'İki kademeli süperşarj', 2, 'motor', 150, ['m_100oct'],
    'İki kademeli, ara soğutuculu süperşarj: motor yüksek irtifada da tam güç verir. Spitfire IX ve P-51D’yi açar.', 'Sıra motorlar +600 m kritik irtifa'),
  mod('m_wep', 'Su-metanol enjeksiyonu (acil güç)', 2, 'motor', 120, ['m_100oct'],
    'Kısa süre (en fazla 5 dk) fazladan güç: kaçarken ya da dalaşta kullanılır.', 'Acil güç açılır'),
  mod('m_radial2', '2000 bg radyal motor', 2, 'motor', 150, ['m_radial1'],
    '18 silindirli dev radyal motorlar. Fw 190, P-47 ve ağır bombardıman uçaklarını açar.', 'Radyal motorlar +%6 güç'),
  mod('m_turbo', 'Turbo süperşarj', 2, 'motor', 160, ['m_2stage', 'm_radial2'],
    'Egzozla dönen türbin: radyal motor 9 km’ye kadar deniz seviyesi gücünü korur. P-47D ve B-17E’yi açar.', 'Turbo süperşarjlı uçaklar'),
  mod('a_bubble', 'Kabarcık kokpit', 2, 'govde', 90, ['a_metal'],
    'Damla biçimli tek parça kanopi: pilot arkasını görebilir, sürpriz dalışlar daha erken fark edilir.', 'Arka görüş +%15'),
  mod('a_tub', 'Zırhlı kokpit küveti', 2, 'govde', 120, ['pilot_armor'],
    'Motoru, pilotu ve depoyu saran tek parça çelik küvet. Il-2 hattını açar.', 'Taarruz zırhı +0,1'),
  mod('p_gsuit', 'G elbisesi', 2, 'govde', 110, ['pilot_armor'],
    'Sert dönüşte bacak ve karına basınç uygulayan şişme elbise: kan beyinden çekilmez, pilot yüksek G’ye daha uzun dayanır. ABD avcı pilotları 1944’ten, Kore’de F-86 pilotları kullandı; MiG-15 pilotlarında yoktu.', 'Avcı pilotu: G yorgunluğu eşiği +1 G, birikim yarıya'),
  mod('a_laminar', 'Laminer akış kanadı', 2, 'govde', 140, ['a_metal'],
    'Akışın kanat yüzeyinde daha uzun düzgün kaldığı profil: yüksek hızda düşük sürükleme. P-51D’yi açar.', 'P-51D hattı'),
  mod('a_diveflap', 'Delikli pike flapları', 2, 'govde', 80, ['n_divesight'],
    'Dalışta hızı sınırlayan delikli flaplar: dalış kararlı ve isabetli. SBD ve Ju 88’i açar.', 'Pike uçakları'),
  mod('w_hispano', 'Hispano 20 mm (kayışlı)', 2, 'silah', 100, ['w_20mm'],
    'Yüksek namlu hızlı, kayışla beslenen 20 mm top: daha uzun ve öldürücü seriler.', 'Top hasarı +%12'),
  mod('rockets', 'Havadan karaya roket', 2, 'silah', 100, ['w_20mm'],
    'Kanat altı roket rayları: RS-82, RP-3, HVAR. Taarruz uçaklarına ve avcı-bombardımanlara roket yükü.', 'Roket yükleri'),
  mod('n_rocketsight', 'Roket nişangâhı ve taarruz eğitimi', 2, 'nisan', 110, ['rockets'],
    'Roket atışı için düzeltilmiş nişangâh ve alçak irtifa taarruz eğitimi: roketler hedefe çok daha toplu düşer.', 'Roket dağılması −%40'),
  mod('w_heavybomb', 'Ağır bomba askısı', 2, 'silah', 90, ['bombsight2'],
    '1000 kg / 1000 lb bombalar için güçlendirilmiş askı ve bomba bölmesi.', 'Ağır bomba yükleri'),
  mod('w_30mm', '30 mm MK 108 top', 2, 'silah', 120, ['w_hispano'],
    'Kısa namlulu, çok ağır mermili top: üç isabet bir bombardıman uçağını düşürür.', '30 mm silah seçenekleri'),
  mod('w_power_turret', 'Hidrolik güç taretleri', 2, 'silah', 120, ['w_turret'],
    'Motorlu, çift 12,7 mm taretler: nişancı hedefi çok daha iyi izler.', 'Taret nişan hatası −%28'),
  mod('n_gyro', 'Jiroskoplu nişangâh (K-14)', 2, 'nisan', 140, ['n_reflector'],
    'Dönüş hızından ön nişanı hesaplayan nişangâh: sapma atışlarında büyük isabet artışı.', 'Nişan hatası −%22, menzil +%20'),
  mod('f_bigtank', 'Büyük atılabilir tanklar', 2, 'menzil', 80, ['drop_tanks'],
    '108 galonluk tanklar: eskort avcıları bombardıman uçaklarına hedefe kadar eşlik eder.', 'Dış tank +%60'),
  mod('f_internal', 'Gövde içi ek yakıt tankı', 2, 'menzil', 90, ['f_bigtank'],
    'Kokpit arkasına ek tank (dolu iken ağırlık merkezi arkaya kayar).', 'İç yakıt +%15'),
  // ================================================================ Modifikasyonlar — 3. dönem
  mod('j_centrifugal', 'Santrifüj akışlı turbojet', 3, 'motor', 220, ['m_2stage'],
    'Sağlam, basit santrifüj kompresörlü jet motoru. Meteor ve Canberra’yı açar.', 'Jet çağı'),
  mod('j_axial', 'Eksenel akışlı turbojet', 3, 'motor', 240, ['m_2stage', 'm_wep'],
    'İnce, güçlü ama hassas eksenel kompresörlü jet motoru. Me 262 ve F-84’ü açar.', 'Jet çağı'),
  mod('j_nene', 'Yüksek itkili turbojet', 3, 'motor', 220, ['j_centrifugal'],
    '2,5 tonluk itki sınıfı motorlar (Nene / VK-1 / J47).', 'Jet itkisi +%5'),
  mod('j_swept', 'Ok kanat (35°)', 3, 'govde', 260, ['j_centrifugal', 'a_laminar'],
    'Geriye açılı kanat sıkıştırılabilirliği geciktirir: ses hızına yaklaşan avcılar.', 'MiG-15 ve F-86'),
  mod('j_eject', 'Fırlatma koltuğu', 3, 'govde', 120, ['a_bubble'],
    'Yüksek hızda bile pilot kurtulur. Yalnız jetlere takılır.', 'Jet pilotu kurtulma ihtimali artar'),
  mod('j_hydraulic', 'Hidrolik güç destekli kumandalar', 3, 'govde', 150, ['j_swept'],
    'Kanatçıklar yüksek hızda ağırlaşmaz: jetler transonikte de çevik yuvarlanır. Jeti açmak için gerekmez; araştırılınca tarafın bütün jetlerine eklenir.', 'Jet yuvarlanması yüksek hızda ×1,7'),
  mod('j_37mm', '37 mm hava topu', 3, 'silah', 120, ['w_30mm'],
    'Bombardıman uçaklarına karşı ağır top.', 'MiG-15 silahı'),
  mod('j_radarsight', 'Radar telemetreli nişangâh', 3, 'nisan', 160, ['n_gyro'],
    'Burun radarı mesafeyi ölçer, nişangâh ön nişanı tam verir (F-86’nın A-1CM’i). Yalnız jet avcılarına sığar; uçağı açmak için gerekmez, araştırılınca eklenir.', 'Jet avcısı nişan hatası −%28'),
  mod('j_tiptank', 'Kanat ucu yakıt tankları', 3, 'menzil', 90, ['f_bigtank'],
    'Jetler için kanat ucu tankları.', 'Jet dış tankları'),
  // Ülkeye özel mühendislik (2026-12-10, nationTech.ts); yalnız o ülkeyi seçen tarafa görünür
  ...NATION_NODES.map(nationMod),

  // ================================================================ Araç ağacı
  ac('hurricane1', 'hafif', 1, 0, [], { starting: true }),
  ac('spitfire1', 'hafif', 2, 150, ['ac_hurricane1', 'a_metal', 'm_v12']),
  ac('spitfire5', 'hafif', 3, 170, ['ac_spitfire1', 'm_100oct']),
  ac('spitfire9', 'hafif', 4, 210, ['ac_spitfire5', 'm_2stage']),
  ac('meteor3', 'hafif', 5, 260, ['ac_spitfire9', 'j_centrifugal']),
  ac('f86f', 'hafif', 6, 320, ['ac_meteor3', 'j_swept']),
  ac('bf109e', 'enerji', 1, 0, [], { starting: true }),
  ac('bf109f', 'enerji', 2, 150, ['ac_bf109e', 'm_100oct']),
  ac('bf109g', 'enerji', 3, 180, ['ac_bf109f']),
  ac('p51d', 'enerji', 4, 220, ['ac_bf109g', 'a_laminar', 'm_2stage']),
  ac('me262', 'enerji', 5, 270, ['ac_p51d', 'j_axial']),
  ac('mig15', 'enerji', 6, 320, ['ac_me262', 'j_swept', 'j_nene']),
  ac('bf110c', 'agir', 2, 140, ['m_v12']),
  ac('fw190a5', 'agir', 3, 180, ['ac_bf110c', 'm_radial2']),
  ac('p47d', 'agir', 4, 220, ['ac_fw190a5', 'm_turbo']),
  ac('f84g', 'agir', 6, 280, ['ac_p47d', 'j_axial']),
  ac('il2', 'taarruz', 2, 140, ['a_tub']),
  ac('il2m3', 'taarruz', 3, 160, ['ac_il2']),
  ac('typhoon', 'taarruz', 4, 190, ['ac_il2m3', 'm_100oct']),
  ac('il10', 'taarruz', 4, 190, ['ac_il2m3']),
  ac('ju87b', 'pike', 1, 0, [], { starting: true }),
  ac('sbd3', 'pike', 2, 140, ['ac_ju87b', 'a_diveflap', 'm_radial1']),
  ac('ju87d', 'pike', 3, 160, ['ac_sbd3']),
  ac('sb2c', 'pike', 4, 190, ['ac_ju87d', 'm_radial2']),
  ac('he111', 'bombardiman', 1, 0, [], { starting: true }),
  ac('ju88a4', 'bombardiman', 2, 170, ['ac_he111', 'a_diveflap']),
  ac('b25j', 'bombardiman', 3, 220, ['ac_ju88a4', 'm_radial2']),
  ac('b17g', 'bombardiman', 4, 280, ['ac_b25j', 'm_turbo']),
  ac('canberra', 'bombardiman', 6, 300, ['ac_b17g', 'j_centrifugal']),
  // Jet dönemiyle aynı yıllarda yapılmış son pervaneliler (ilk nesil jetler aşamasında)
  ac('seafury', 'hafif', 5, 240, ['ac_typhoon', 'm_radial2'], { stage: 2 }),
  ac('f8f', 'enerji', 5, 230, ['ac_p51d', 'm_radial2'], { stage: 2 }),
  ac('f4u4', 'agir', 5, 240, ['ac_p47d'], { stage: 2 }),
  ac('ad4', 'pike', 5, 260, ['ac_sb2c'], { stage: 2 }),
  ac('a26b', 'taarruz', 5, 250, ['ac_il10', 'ac_b25j'], { stage: 2 }),
  ac('b29', 'bombardiman', 5, 360, ['ac_b17g'], { stage: 2 }),
  // Çeşitlilik: aynı hatlarda başka ülkelerin uçakları
  ac('i16', 'hafif', 1, 90, ['m_vp_prop']),
  ac('blenheim', 'bombardiman', 1, 90, ['m_vp_prop']),
  ac('a6m2', 'hafif', 2, 150, ['ac_i16', 'm_radial1']),
  // Ülke ağaçları için eklenen uçaklar (2026-12-06'dan). Ülkesiz (karışık) tarafın ağacında yokturlar (techVisible: fresh).
  // Şerit ve basamak burada; panodaki yeri yılından, uçak önkoşulu ülke yolundan (nationPaths: ülkesinin bir önceki uçağı).
  ...fresh([
    ac('ki43', 'hafif', 1, 100, ['m_vp_prop']),
    // Japon saldırı uçaklarının başı (He 111 ve Blenheim ile aynı basamak): B5N2, D3A1 ve Ki-51 bunun ardından gelir; avcılar A6M2'den
    ac('ki21', 'bombardiman', 1, 100, ['m_vp_prop']),
    ac('ki44', 'enerji', 2, 150, ['m_radial1']),
    ac('ki61', 'enerji', 3, 190, ['m_v12']),
    // Ordunun ağır avcısı: Bf 110 C ve P-40E ile aynı basamak (Japonya'nın ağır şeridinin başı)
    ac('ki45', 'agir', 2, 150, ['m_radial1']),
    ac('ki84', 'enerji', 4, 220, ['m_radial2']),
    // Donanmanın Shiden-Kai'si: enerji şeridinde Ki-84 ile F-86F-40 arasında (1944'ün bir üst basamağı)
    ac('n1k2', 'enerji', 5, 240, ['m_radial2']),
    // Basamak A6M2 ile aynı (aynı yıl ve basamak: biri ötekinin önkoşulu olmaz)
    ac('d3a1', 'pike', 2, 130, ['a_diveflap', 'm_radial1']),
    // Basamak A6M2 ve D3A1 ile aynı: aynı yıl ve basamaktaki uçak birbirinin önkoşulu olmaz (Sıfır B5N'e bağlanmasın)
    ac('b5n2', 'bombardiman', 2, 150, ['m_radial1']),
    // Japon taarruz şeridinin başı; basamak A6M2, D3A1 ve B5N2 ile aynı (aynı yılın uçakları birbirine bağlanmasın)
    ac('ki51', 'taarruz', 2, 130, ['m_radial1']),
    ac('yak1', 'hafif', 2, 140, ['m_v12']),
    // MiG-3 (1941): Sovyet enerji şeridinin başı (yüksek irtifa önleme avcısı), Yak-1 ile aynı basamak; La-7 bunun ardından
    ac('mig3', 'enerji', 2, 140, ['m_v12']),
    // LaGG-3 (1941): enerji şeridinde MiG-3 ile La-7 arasında (La-5 ve La-7 bu gövdeden doğdu)
    ac('lagg3', 'enerji', 3, 160, ['m_v12']),
    // La-5FN (1943): enerji şeridinde LaGG-3 ile La-7 arasında (aynı gövde, yıldız motor; Bf 109 G ve Fw 190 A-5 ile aynı basamak)
    ac('la5fn', 'enerji', 3, 180, ['m_radial2']),
    // Il-4 (1941): Sovyet bombardıman şeridinin başı (uzun menzilli gece bombardımanı), Ju 88 A-4 ve B5N2 ile aynı basamak; ülke yolunda Pe-2'nin ardından
    ac('il4', 'bombardiman', 2, 160, ['m_radial1']),
    // Pe-8 (1941): Sovyet bombardıman şeridinde Il-4'ün ardından dört motorlu ağır bombardıman (B-17E, Lancaster ve He 177 ile aynı basamak)
    ac('pe8', 'bombardiman', 4, 280, ['m_v12']),
    // Tu-2 (1944): Sovyet bombardıman şeridinde Pe-8'in ardından hızlı orta bombardıman (Il-28'in öncülü; B-17E ve He 177 ile aynı basamak)
    ac('tu2', 'bombardiman', 4, 260, ['m_radial2']),
    // Tu-4 (1949): Sovyet bombardıman şeridinde Pe-8'in ardından, B-29'un kopyası (B-29 ile aynı basamak)
    ac('tu4', 'bombardiman', 5, 360, ['m_radial2', 'm_turbo']),
    // Yak-9P (1946): dönüş avcısı şeridinde Yak-3'ün ardından (Sea Fury ve Vampire ile aynı basamak)
    ac('yak9p', 'hafif', 5, 230, ['m_v12']),
    // Su-9 (1946 prototipi): Sovyet enerji şeridinde La-7'nin ardından, ilk Sovyet jetlerinden (Me 262 ile aynı basamak); MiG-15'in öncülü değil
    ac('su9', 'enerji', 5, 270, ['j_axial']),
    // MiG-9 (1946): Sovyet enerji şeridinde La-7'nin ardından, MiG-15'in öncülü (Su-9 ile aynı basamak)
    ac('mig9', 'enerji', 5, 250, ['j_axial']),
    // Doğu Almanya'nın MiG-15bis'i (1956): Almanya'nın enerji şeridinde He 162'nin ardından, MiG-15 ve F-86F ile aynı basamak
    ac('mig15ddr', 'enerji', 6, 320, ['j_swept', 'j_nene']),
    ac('g4m2', 'bombardiman', 3, 230, ['m_radial2']),
    // Hs 129 B-2 (1942): Almanya'nın taarruz şeridinin başı; zırhlı küvetle (Il-2 gibi), Il-2M3 ile aynı basamak
    ac('hs129b2', 'taarruz', 3, 170, ['a_tub', 'm_radial1']),
    // He 112 B-1 (1938): Almanya'nın dönüş avcısı şeridinin başı (Bf 109 E enerji şeridinde); I-16 ve Ki-43 ile aynı basamak
    ac('he112b1', 'hafif', 1, 95, ['m_vp_prop']),
    // Hs 123 A-1 (1936): Almanya'nın taarruz şeridinin başı, Hs 129'un önünde; I-16 ve Blenheim ile aynı basamak
    ac('hs123a1', 'taarruz', 1, 90, ['m_vp_prop']),
    // Do 217 E-2 (1941): Almanya'nın bombardıman şeridinde Ju 88 A-4'ün ardılı (BMW 801: Fw 190 A-5 gibi 2000 bg radyal), G4M2 ile aynı basamak
    ac('do217e2', 'bombardiman', 3, 220, ['m_radial2']),
    // He 177 A-5 (1943): bombardıman şeridinde Do 217 E-2'nin ardılı (DB 610: iki DB 605'in çifti), B-17E ve Ki-67 ile aynı basamak.
    // Ülke yolunda Ar 234 B artık bunun ardından gelir
    ac('he177a5', 'bombardiman', 4, 280, ['m_v12']),
    // Fw 190 D-9 (1944): ağır avcı şeridinde Fw 190 A-5'in ardılı (Jumo 213, MW 50); P-47D, P-38J ve F6F-5 ile aynı basamak
    ac('fw190d9', 'agir', 4, 230, ['m_wep']),
    // Me 410 A-1 (1943): taarruz şeridinde Hs 129 B-2'nin ardılı (DB 603: Fw 190 D-9'un Jumo 213'ü gibi ters V12); Ki-102 ve Mosquito ile aynı basamak
    ac('me410a1', 'taarruz', 4, 230, ['m_v12']),
    // Donanmanın Tenzan'ı (1943): bombardıman şeridinde B5N2'nin ardılı, G4M2 ile aynı basamak (aynı yıl: birbirine bağlanmazlar)
    ac('b6n2', 'bombardiman', 3, 210, ['m_radial2']),
    // Ordunun Hiryū'su: bombardıman şeridinde G4M2'nin ardından (1944, B-17E ve Lancaster ile aynı basamak)
    ac('ki67', 'bombardiman', 4, 270, ['m_radial2']),
    ac('d4y3', 'pike', 4, 200, ['m_radial2']),
    // Japonya'nın ilk jet avcısı (1955'ten JASDF): F-86F ve MiG-15 ile aynı basamak, enerji şeridinde Ki-84'ün ardından
    ac('f86f40', 'enerji', 6, 320, ['j_swept']),
    // Kikka (1945): jet avcı-bombardıman, ağır şeritte Ki-45'in ardından (F-80C ile aynı basamak); Ne-20 eksenel akışlı
    ac('kikka', 'agir', 5, 240, ['j_axial']),
    // A6M5 Model 52 (1943): dönüş avcısı şeridinde Ki-43'ün ardından (Spitfire V ile aynı basamak; yol A6M2 → Ki-43 → A6M5)
    ac('a6m5', 'hafif', 3, 180, ['m_radial1']),
    // Ki-102b (1944): taarruz şeridinde Ki-51'in ardından (Mosquito ile aynı basamak)
    ac('ki102', 'taarruz', 4, 230, ['m_radial2']),
    // J2M3 Raiden (1944): Donanmanın önleme avcısı, ağır şeritte Ki-45'in ardından (F6F-5 ve P-38J ile aynı basamak; Kikka'dan önce)
    ac('j2m3', 'agir', 4, 220, ['m_radial2']),
    // F4F-4 Wildcat (1942): ABD'nin ağır avcı şeridinde P-40E ile F6F-5 arasında (Grumman'ın deniz avcıları)
    ac('f4f4', 'agir', 2, 150, ['m_radial1']),
    // A-20G Havoc (1943): ABD taarruz şeridinin başı, A-26B'nin öncülü; ülke yolunda B-25J'nin ardından (aynı R-2600 motoru)
    ac('a20g', 'taarruz', 4, 210, ['m_radial2']),
    // Sea Hurricane Mk IC (1942): İngiliz ağır avcı şeridinin başı, dört 20 mm top; Hurricane I'in ardından
    ac('seahurricane1c', 'agir', 2, 150, ['w_20mm']),
    // Hurricane Mk IV (1943): İngiliz taarruz şeridinin başı (Il-2M3 ile aynı basamak); yol Hurricane I → Sea Hurricane IC →
    // Hurricane IV → Typhoon (Hawker soyu; kural Typhoon'u Lancaster'a bağlıyordu)
    ac('hurricane4', 'taarruz', 3, 160, ['pilot_armor']),
    // Spitfire F Mk XIV (1944): hafif şeritte Spitfire IX'un ardından 5. basamak (Yak-9P ile aynı), Griffon 65 iki kademeli
    ac('spitfire14', 'hafif', 5, 230, ['m_2stage']),
    // Tempest Mk V (1944): İngiliz ağır şeridinde 5. basamak (F4U-4 ile aynı); yol Typhoon → Tempest V → Sea Fury (Hawker soyu,
    // PATH_PARENT). İnce, laminer akışlı kanat
    ac('tempest5', 'agir', 5, 240, ['a_laminar']),
    // Meteor F.8 (1950): hafif şeritte 6. basamak (F-86F ve MiG-15 ile aynı); yol Meteor F.3 → F.8 (Gloster soyu, PATH_PARENT).
    // Derwent 8, Nene'nin küçültülmüşü: yüksek itkili turbojet
    ac('meteor8', 'hafif', 6, 300, ['j_nene']),
    // Attacker FB.1 (1952; F.1 1951): İngiliz ağır şeridinde 6. basamak (F-84G ile aynı); yol Spitfire XIV → Attacker (Supermarine
    // soyu: Spiteful'un laminer kanadı, PATH_PARENT). Nene 3
    ac('attacker', 'agir', 6, 280, ['j_nene']),
    // Whirlwind Mk I (1940): İngiliz ağır şeridinin ilk çift motorlu avcısı (Bf 110 C ile aynı basamak), burnunda dört 20 mm top;
    // ülke yolunda Hurricane I'in ardından (PATH_PARENT; kural Spitfire I'i seçiyordu)
    ac('whirlwind1', 'agir', 2, 150, ['w_20mm']),
    // Beaufighter Mk VIC (1942): İngiliz ağır şeridinde 3. basamak (Do 217 E ile aynı); ülke yolunda Blenheim'ın ardından
    // (Bristol soyu: Beaufort'un kanadı ve kuyruğu, PATH_PARENT). Hercules çift sıralı yıldız motorlar
    ac('beaufighter6c', 'agir', 3, 190, ['m_radial2']),
    // Hornet F.3 (1947): İngiliz ağır şeridinde 5. basamak (Tempest V ile aynı); ülke yolunda Mosquito'nun ardından (de Havilland
    // soyu, PATH_PARENT). Merlin 130/131 iki kademeli süperşarjlı
    ac('hornet3', 'agir', 5, 250, ['m_2stage']),
    // Halifax B Mk III (1943): İngiliz bombardıman şeridinde 4. basamak (Lancaster ile aynı); ülke yolunda Blenheim'ın ardından,
    // Lancaster'ın yanında (PATH_PARENT; ikisi aynı kuşağın ağır bombardıman uçağı). Hercules çift sıralı yıldız motorlar
    ac('halifax3', 'bombardiman', 4, 280, ['m_radial2']),
  ]),
  ac('p40e', 'agir', 2, 140, ['m_v12']),
  ac('pe2', 'pike', 3, 170, ['ac_ju87b', 'a_diveflap', 'm_v12']),
  ac('yak3', 'hafif', 4, 200, ['ac_spitfire5']),
  ac('la7', 'enerji', 4, 200, ['ac_bf109g', 'm_radial2']),
  ac('p38j', 'agir', 4, 230, ['ac_bf110c', 'm_turbo']),
  ac('f6f5', 'agir', 4, 220, ['ac_fw190a5', 'm_radial2']),
  ac('lancaster', 'bombardiman', 4, 290, ['ac_b25j']),
  ac('mosquito', 'taarruz', 4, 230, ['ac_il2m3', 'm_100oct']),
  ac('he162', 'enerji', 5, 220, ['ac_me262']),
  ac('me262u4', 'enerji', 5, 230, ['ac_me262']),
  ac('f80c', 'agir', 5, 250, ['ac_p47d', 'j_centrifugal']),
  ac('vampire', 'hafif', 5, 240, ['ac_spitfire9', 'j_centrifugal']),
  ac('ar234', 'bombardiman', 5, 280, ['ac_ju88a4', 'j_axial']),
  ac('il28', 'bombardiman', 6, 320, ['ac_ar234', 'j_nene']),
  ac('ar234c3', 'bombardiman', 5, 300, ['ac_ar234']),
  ac('b57b', 'bombardiman', 6, 340, ['ac_canberra', 'j_axial']),
  // B-66B (1956): ABD'nin ok kanatlı taktik bombardıman uçağı; ülke yolunda B-57B'nin ardından (PATH_PARENT)
  ...fresh([ac('b66b', 'bombardiman', 7, 400, ['j_axial', 'j_swept'])]),
  ac('tu14', 'bombardiman', 6, 340, ['ac_il28']),
  // ABD'nin Kore'den ses üstüne giden uçakları (2026-12-25). Yol: donanma F8F → F9F-2 → F8U-2, hava kuvvetleri F-84G → F-84F ve F-86F → F-100D,
  // taarruz F9F-2 → A-4B (PATH_PARENT; pervaneli AD-4'e değil ilk nesil jete bağlı, kullanıcı 2027-01-02). Füze ve art yakıcı düğümleri nationTech.ts'te (j2_*)
  ...fresh([
    ac('f9f2', 'hafif', 5, 250, ['j_centrifugal']),
    ac('f84f', 'agir', 6, 320, ['j_axial', 'j_swept']),
    ac('f104a', 'enerji', 7, 440, ['us_j79', 'us_m61']),
    ac('f100d', 'enerji', 7, 400, ['j_swept', 'j2_ab']),
    ac('a4b', 'taarruz', 7, 360, ['j_axial', 'j_swept']),
    ac('f8u2', 'hafif', 7, 420, ['j2_ab', 'j2_arearule']),
  ]),
  // Almanya'nın 1950'ler jetleri (2026-12-27). Doğu'nun Il-28'i bombardıman şeridinde Ar 234 C-3'ün ardından; Batı'nın yolu F-84F → Sabre Mk.6
  // (PATH_PARENT), Doğu'nunki MiG-15 (kural). Sabre'ın füzesi nationTech.ts'te (de_aim9b)
  ...fresh([
    ac('il28ddr', 'bombardiman', 6, 320, ['j_nene']),
    ac('f84fde', 'agir', 6, 320, ['j_axial', 'j_swept']),
    ac('cl13', 'enerji', 7, 360, ['j_axial', 'j_swept']),
    ac('f104g', 'enerji', 7, 440, ['j_swept', 'de_j79']),
    ac('g91r3', 'taarruz', 7, 340, ['j_axial', 'j_swept']),
    // Doğu Almanya'nın MiG-19S'i (1959): MiG-15bis'in ardından
    ac('mig19ddr', 'enerji', 7, 420, ['j_swept', 'de_rd9']),
  ]),
  // Japonya'nın ses üstü jetleri (2027-01-02): Sabre'ın ardından (PATH_PARENT); motor ve füze düğümleri nationTech.ts'te (jp_*)
  ...fresh([
    ac('f104j', 'enerji', 7, 440, ['j_swept', 'jp_j79']),
    ac('t2', 'enerji', 7, 390, ['j_swept', 'jp_tf40']),
    ac('f1', 'taarruz', 7, 420, ['j_swept', 'jp_tf40']),
  ]),
  // Sovyetler Birliği'nin 1950'ler jetleri (2026-12-30): MiG-15bis → MiG-17F → MiG-19PT → MiG-21F-13, Yak-9P → Yak-23, Su-9 → Su-7B (PATH_PARENT; kullanıcı 2027-01-02, önce Il-10'dandı);
  // motor ve füze düğümleri nationTech.ts'te (su_*)
  ...fresh([
    ac('yak23', 'hafif', 5, 250, ['j_centrifugal']),
    ac('mig17', 'enerji', 7, 350, ['j_swept', 'su_vk1f']),
    ac('mig19pt', 'enerji', 7, 420, ['j_swept', 'su_rd9']),
    ac('mig21', 'enerji', 7, 460, ['j_swept', 'su_r11']),
    ac('su7b', 'taarruz', 7, 440, ['j_swept', 'su_al7']),
    // Yak-28B Il-28'in ardından; motoru MiG-21F-13'ünkünün kardeşi
    ac('yak28b', 'bombardiman', 7, 430, ['j_swept', 'su_r11']),
  ]),
  // İngiltere'nin jetleri (2027-01-01): Vampire → Venom FB.4 → Hunter F.6 → Lightning (RAF filoları da bu sırayla geçti), Meteor F.8 → Javelin,
  // Attacker → Scimitar (PATH_PARENT); motor, top ve füze düğümleri nationTech.ts'te (uk_*).
  // Kural (kullanıcı): art yakıcısı ya da havadan havaya füzesi olan jet ilk nesilde durmaz, generation 'J2' ve 7. basamak verilir
  ...fresh([
    ac('venomfb4', 'hafif', 6, 290, ['uk_ghost']),
    ac('hunterf6', 'enerji', 7, 340, ['j_swept', 'uk_avon', 'uk_aden']),
    ac('javelin9', 'agir', 7, 420, ['uk_sapphire', 'uk_aden']),
    ac('scimitar', 'agir', 7, 420, ['j_swept', 'uk_avon', 'uk_aden']),
    ac('buccaneers2', 'bombardiman', 7, 430, ['j_swept', 'uk_spey']),
    ac('lightningf6', 'enerji', 7, 460, ['j_swept', 'uk_avonrb']),
  ]),
  ac('f15a', 'hafif', 8, 0, ['future'], { future: true }),
  ac('f22a', 'hafif', 8, 0, ['future'], { future: true }),
  ac('rafale', 'enerji', 8, 0, ['future'], { future: true }),
  ac('f4e', 'agir', 8, 0, ['future'], { future: true }),

  // ================================================================ Hava savunma
  { id: 'hd_20', name: '2 cm Flak 38', kind: 'aa', era: 1, group: 'silah', tier: 1, time: 80, requires: [],
    desc: 'Alman hafif uçaksavar topu: dakikada 200 mermi, 20’lik şarjörle seri atar. İzli mermi 6 sn’de, yaklaşık 2,2 km’de kendini imha eder.', effect: 'Mevzilere 20 mm takılabilir' },
  { id: 'hd_oerlikon', name: 'Oerlikon 20 mm', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 90, requires: ['hd_20'],
    desc: 'İsviçre tasarımı hafif top: 60’lık tamburla uzun seri atar, elle çabuk döner. Menzili Flak 38’den kısa.', effect: 'Mevzilere Oerlikon takılabilir' },
  { id: 'hd_20q', name: '2 cm Flakvierling 38', kind: 'aa', era: 2, group: 'silah', tier: 2, time: 120, requires: ['hd_20', 'hd_fort1'],
    desc: 'Tek lafet üstünde dört 20 mm top: dakikada 800 mermi. Alçaktan gelen taarruz uçaklarına karşı ölümcül, ama menzili kısa.', effect: 'Mevzilere 4×20 mm takılabilir' },
  { id: 'hd_37', name: '3,7 cm Flak 36', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 120, requires: ['hd_20'],
    desc: 'Alman orta uçaksavar topu: 6’lık taraklarla atar, izli mermi 4,2 km’de kendini imha eder.', effect: 'Mevzilere 37 mm takılabilir' },
  { id: 'hd_40', name: 'Bofors 40 mm L/60', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 150, requires: ['hd_37', 'hd_rangefinder'],
    desc: 'İsveç tasarımı, savaşın en yaygın orta uçaksavarı: 3,8 km pratik tavan, 0,9 kg izli mermi, 4’lük taraklar. Namlusu hızlı döner, alçak uçağı izler. Hesaplayıcı ve yakınlık tapasıyla çok etkili.', effect: 'Mevzilere 40 mm takılabilir' },
  { id: 'hd_88', name: '8,8 cm Flak 36', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 180, requires: ['hd_37', 'hd_rangefinder'],
    desc: 'Zaman tapalı ağır flak: etkili tavan 8 km. Mermi 8 km’ye yaklaşık 20 sn’de gider; o sırada rota değiştiren uçak kurtulur.', effect: 'Mevzilere 88 mm takılabilir' },
  { id: 'hd_90', name: '90 mm M1', kind: 'aa', era: 2, group: 'silah', tier: 4, time: 190, requires: ['hd_88', 'hd_predictor'],
    desc: 'ABD ağır topu: etkili tavan ~11,5 km, dakikada 20 atış. Atış kontrol aletleriyle çok verimli.', effect: 'Mevzilere 90 mm takılabilir' },
  { id: 'hd_flak41', name: '8,8 cm Flak 41', kind: 'aa', era: 3, group: 'silah', tier: 5, time: 210, requires: ['hd_90', 'hd_fort2'],
    desc: 'Yeni nesil 8,8 cm: 1.000 m/sn namlu hızı, etkili tavan 11,3 km. Mermi aynı yüksekliğe çok daha çabuk varır; pahalıdır.', effect: 'Mevzilere Flak 41 takılabilir' },
  { id: 'hd_128', name: '12,8 cm Flak 40', kind: 'aa', era: 3, group: 'silah', tier: 5, time: 220, requires: ['hd_88', 'hd_predictor', 'hd_fort2'],
    desc: '13 km tavan, 26 kg mermi, geniş parça yarıçapı. B-29 gibi çok yüksekten gelen bombardıman uçaklarının tek ilacı; yavaş ateş eder ve pahalıdır.', effect: 'Mevzilere 128 mm takılabilir' },
  { id: 'hd_m45', name: 'M45 Quadmount', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 110, requires: ['hd_oerlikon'],
    desc: 'Dört 12,7 mm makineli tüfek elektrikli bir tarette: dakikada 2.000’den fazla mermi, çok hızlı dönüş. Mermi küçük, menzil 1,8 km.', effect: 'Mevzilere 4×12,7 mm takılabilir' },
  { id: 'hd_61k', name: '37 mm 61-K', kind: 'aa', era: 2, group: 'silah', tier: 4, time: 160, requires: ['hd_40'],
    desc: 'Bofors’tan türetilen Sovyet orta topu: 5’lik taraklar, dakikada 80 kadar nişanlı atış, 4 km etkili menzil.', effect: 'Mevzilere 61-K takılabilir' },
  { id: 'hd_52k', name: '85 mm 52-K', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 170, requires: ['hd_37', 'hd_rangefinder'],
    desc: 'Sovyet ağır topu: 9,2 kg mermi, etkili tavan ~8,7 km. 8,8 cm’den yavaş ateş eder (pratikte dakikada 10–12), daha ucuzdur.', effect: 'Mevzilere 85 mm takılabilir' },
  { id: 'hd_37in', name: 'QF 3,7 inç', kind: 'aa', era: 2, group: 'silah', tier: 4, time: 185, requires: ['hd_88', 'hd_rangefinder'],
    desc: 'Britanya ağır topu: 12,7 kg mermi, etkili tavan ~7,2 km, dakikada 15 atış. 1940’ta Londra’yı savundu.', effect: 'Mevzilere 3,7 inç takılabilir' },
  { id: 'hd_105', name: '10,5 cm Flak 38', kind: 'aa', era: 3, group: 'silah', tier: 5, time: 215, requires: ['hd_90', 'hd_fort2'],
    desc: '8,8 ile 12,8 cm arası Alman ağır topu: 15 kg mermi, etkili tavan 9,5 km, elektrikli nişan ve doldurma.', effect: 'Mevzilere 105 mm takılabilir' },
  // 2026-12-19'da eklenen on top. Hiçbir eski araştırma bunlara bağlı değil: botların sıraları (commander.ts) bunları hiç kuyruğa koymaz.
  // Sütun yıla ve başarıma göre: DŞK en başta ve ucuz, 3-K ile Type 88 8,8 cm'in yanında, S-60 ve KS-19 61-K/52-K ve hesaplayıcıdan sonra
  { id: 'hd_dshk', name: 'DŞK 12,7 mm', kind: 'aa', era: 1, group: 'silah', tier: 1, time: 60, requires: [],
    desc: 'Uçaksavar sehpasında Sovyet ağır makinelisi: ucuz ve hafif. 50’lik kayış kutusu beş saniyede biter, kutu değişirken susar.', effect: 'Mevzilere DŞK takılabilir' },
  { id: 'hd_37m', name: '37 mm M1A2', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 110, requires: ['hd_20'],
    desc: 'ABD orta topu: 10’luk taraklar ateş kesilmeden sürülür, izli mermi ~3,7 km’de kendini imha eder. Flak 36’ya yakın, biraz ucuz; namlusu daha yavaş döner.', effect: 'Mevzilere 37 mm M1A2 takılabilir' },
  { id: 'hd_20j', name: 'Type 98 20 mm', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 70, requires: ['hd_20'],
    desc: 'Japon ordusunun hafif topu: 130 g mermi 2 km’ye etkili, dakikada 120 pratik atış. Nişancı topu omzuyla çevirir, çabuk döner; 20’lik şarjörü dört saniyede biter.', effect: 'Mevzilere Type 98 takılabilir' },
  { id: 'hd_25j', name: 'Type 96 25 mm ikiz', kind: 'aa', era: 1, group: 'silah', tier: 3, time: 100, requires: ['hd_oerlikon'],
    desc: 'Japon donanmasının ikiz 25 mm topu: 250 g mermi 3 km’ye ulaşır, iki namlu dakikada 220 atış. 15’lik şarjörler sık değişir; elle çevrilir, yavaş döner.', effect: 'Mevzilere 2×25 mm takılabilir' },
  { id: 'hd_75j', name: 'Type 88 75 mm', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 150, requires: ['hd_37', 'hd_rangefinder'],
    desc: 'Japon ordusunun 1928 tarihli ağır topu: 6,5 kg mermi, etkili tavan 7 km. Ucuzdur, ama yavaş mermisi yüksekteki bombardıman uçağına güç yetişir.', effect: 'Mevzilere 75 mm takılabilir' },
  { id: 'hd_88j', name: 'Type 99 88 mm', kind: 'aa', era: 2, group: 'silah', tier: 4, time: 175, requires: ['hd_75j'],
    desc: 'Alman deniz topundan kopyalanan sabit Japon ağır topu: 9 kg mermi, etkili tavan 8 km, dakikada 15 atış. Type 88’den güçlü, Type 3’ten çok ucuz.', effect: 'Mevzilere Type 99 takılabilir' },
  { id: 'hd_76', name: '76 mm 3-K', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 160, requires: ['hd_37', 'hd_rangefinder'],
    desc: 'Rheinmetall tasarımından Sovyet ağır topu: 6,6 kg mermi, etkili tavan 8,5 km, dakikada 15 atış. 52-K’dan hafif mermi atar, daha ucuzdur.', effect: 'Mevzilere 76 mm takılabilir' },
  { id: 'hd_57', name: '57 mm S-60', kind: 'aa', era: 3, group: 'silah', tier: 5, time: 180, requires: ['hd_61k', 'hd_predictor'],
    desc: '1950’de kabul edilen Sovyet orta topu: 2,8 kg mermi, 1.000 m/sn, hesaplayıcıyla 6 km eğik menzil, elektrikli nişan. Pahalıdır.', effect: 'Mevzilere 57 mm takılabilir' },
  { id: 'hd_100', name: '100 mm KS-19', kind: 'aa', era: 3, group: 'silah', tier: 5, time: 215, requires: ['hd_52k', 'hd_predictor'],
    desc: '1948’de kabul edilen Sovyet ağır topu: 15,6 kg mermi, 900 m/sn, tapa 12,7 km’ye dek. Batarya hesaplayıcısına bağlı hidrolik nişan; mermi elle sürülür.', effect: 'Mevzilere 100 mm takılabilir' },
  { id: 'hd_113', name: 'QF 4,5 inç', kind: 'aa', era: 3, group: 'silah', tier: 5, time: 210, requires: ['hd_37in', 'hd_fort2'],
    desc: 'Betondaki sabit ayağında Britanya ağır topu: 24,7 kg mermi, etkili tavan 10,5 km, geniş parça yarıçapı. Dakikada ancak 8–10 atış yapar.', effect: 'Mevzilere 4,5 inç takılabilir' },
  { id: 'hd_120', name: '120 mm M1', kind: 'aa', era: 3, group: 'silah', tier: 5, time: 225, requires: ['hd_90', 'hd_fort2'],
    desc: 'ABD’nin en ağır uçaksavar topu: 22,7 kg mermi, 945 m/sn, eğik menzil ~14,6 km. Tokmak ve tapa makinesiyle dakikada 10 atış; pahalıdır.', effect: 'Mevzilere 120 mm takılabilir' },
  { id: 'hd_120j', name: 'Type 3 12 cm', kind: 'aa', era: 3, group: 'silah', tier: 5, time: 225, requires: ['hd_90', 'hd_fort2'],
    desc: 'Japon ordusunun 1943 tarihli sabit ağır topu: 23 kg mermi, etkili yükseklik 12 km, tokmakla dakikada 15 atış. Pahalıdır, az üretildi.', effect: 'Mevzilere Type 3 takılabilir' },
  // Araçlı uçaksavarlar (2026-12-23): sıra güce göre (yıla göre değil). Her araç şeridinde zincir: hafif araçlarda makineliler (M13 → BTR-152A
  // → M16 → BTR-152D) ve toplar (Flakpanzer I → … → ZSU-23-4), orta araçlarda Sd.Kfz. 6/2 → … → ZSU-57-2. Topu oyunda olan araç o topun
  // araştırmasını da ister. Botlar araç araştırmaz (commander.ts sıralarında yok).
  { id: 'av_m13', name: 'M13 MGMC', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 80, requires: ['hd_fort1'],
    desc: 'M3 yarı paletlisinde elektrikli taret, iki 12,7 mm makineli. En hafif uçaksavar aracı: ucuz ve çabuk döner, ama menzili kısa.', effect: 'Yuvalara M13 MGMC yerleşebilir' },
  { id: 'av_flakpz1', name: 'Flakpanzer I', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 90, requires: ['hd_20', 'hd_fort1'],
    desc: 'Panzer I gövdesinde 2 cm Flak 38. Topla aynı ateş gücü; ince zırhı mürettebatı kıymıktan korur.', effect: 'Yuvalara Flakpanzer I yerleşebilir' },
  { id: 'av_btr152a', name: 'BTR-152A', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 100, requires: ['av_m13', 'hd_dshk'],
    desc: 'Zırhlı BTR-152’de iki 14,5 mm KPV. Mermisi 12,7 mm’den ağır ve hızlı.', effect: 'Yuvalara BTR-152A yerleşebilir' },
  { id: 'av_gazmm', name: 'GAZ-MM (72-K)', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 100, requires: ['av_flakpz1'],
    desc: 'Kamyon kasasında 25 mm 72-K otomatik topu: 7’lik taraklarla atar. Zırhı yok.', effect: 'Yuvalara GAZ-MM (72-K) yerleşebilir' },
  { id: 'av_m16', name: 'M16 MGMC', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 110, requires: ['av_btr152a', 'hd_m45'],
    desc: 'M3 yarı paletlisinde M45 dörtlü taret: dört 12,7 mm makineli, dakikada 2.000’den fazla mermi.', effect: 'Yuvalara M16 MGMC yerleşebilir' },
  { id: 'av_sdkfz251', name: 'Sd.Kfz. 251/21', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 120, requires: ['av_gazmm'],
    desc: 'Zırhlı yarı paletlide kalkanlı üçlü MG 151/20 ("Drilling"). Mayın mermisi küçük ama yıkıcıdır.', effect: 'Yuvalara Sd.Kfz. 251/21 yerleşebilir' },
  { id: 'av_btr152d', name: 'BTR-152D', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 130, requires: ['av_m16'],
    desc: 'Zırhlı BTR-152’de dört 14,5 mm KPV: ağır makinelilerin en güçlüsü.', effect: 'Yuvalara BTR-152D yerleşebilir' },
  { id: 'av_wirbelwind', name: 'Flakpanzer IV Wirbelwind', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 140, requires: ['av_sdkfz251', 'hd_20q'],
    desc: 'Panzer IV gövdesinde üstü açık tarette 2 cm Flakvierling 38: dört 20 mm namlu, kalın zırhlı gövde.', effect: 'Yuvalara Flakpanzer IV Wirbelwind yerleşebilir' },
  { id: 'av_btrzd', name: 'BTR-ZD', kind: 'aa', era: 3, group: 'silah', tier: 4, time: 160, requires: ['av_wirbelwind'],
    desc: 'BTR-D’nin üstünde ZU-23-2: iki 23 mm top, 2,5 km menzil, çok yüksek seri hız.', effect: 'Yuvalara BTR-ZD yerleşebilir' },
  { id: 'av_kugelblitz', name: 'Flakpanzer IV Kugelblitz', kind: 'aa', era: 3, group: 'silah', tier: 4, time: 170, requires: ['av_btrzd'],
    desc: 'Kapalı küre tarette ikiz 3 cm MK 103: ağır mayın mermisi, mürettebat zırhın içinde.', effect: 'Yuvalara Flakpanzer IV Kugelblitz yerleşebilir' },
  { id: 'av_m163', name: 'M163 VADS', kind: 'aa', era: 3, group: 'silah', tier: 4, time: 190, requires: ['av_kugelblitz', 'hd_gunradar'],
    desc: 'Altı namlulu 20 mm Vulcan ve mesafe radarı: dakikada 3.000 mermilik kısa seriler. Radarla hedefi görüşten bağımsız bulur.', effect: 'Yuvalara M163 VADS yerleşebilir' },
  { id: 'av_zsu234', name: 'ZSU-23-4M2', kind: 'aa', era: 3, group: 'silah', tier: 4, time: 220, requires: ['av_m163'],
    desc: 'Kapalı tarette dört 23 mm top ve atış kontrol radarı. Hafif uçaksavarların en güçlüsü.', effect: 'Yuvalara ZSU-23-4M2 yerleşebilir' },
  { id: 'av_sdkfz62', name: 'Sd.Kfz. 6/2', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 120, requires: ['hd_37', 'hd_fort1'],
    desc: '5 tonluk yarı paletli çekicinin platformunda 3,7 cm Flak 36. Zırhsız; topla aynı ateş gücü.', effect: 'Yuvalara Sd.Kfz. 6/2 yerleşebilir' },
  { id: 'av_m19a1', name: 'M19A1', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 160, requires: ['av_sdkfz62', 'hd_40'],
    desc: 'M24 Chaffee gövdesinde ikiz Bofors 40 mm: tek Bofors’un iki katı ateş.', effect: 'Yuvalara M19A1 yerleşebilir' },
  { id: 'av_ostwind2', name: 'Ostwind II', kind: 'aa', era: 3, group: 'silah', tier: 4, time: 180, requires: ['av_m19a1'],
    desc: 'Panzer IV gövdesinde ikiz 3,7 cm Flak 43: dakikada 500 mermiye yakın seri hız.', effect: 'Yuvalara Ostwind II yerleşebilir' },
  { id: 'av_m42', name: 'M42A1 Duster', kind: 'aa', era: 3, group: 'silah', tier: 4, time: 200, requires: ['av_ostwind2'],
    desc: 'M41 tankının parçalarıyla kurulan ikiz Bofors 40 mm. M19A1’den hızlı ve daha iyi nişan alır.', effect: 'Yuvalara M42A1 Duster yerleşebilir' },
  { id: 'av_zsu57', name: 'ZSU-57-2', kind: 'aa', era: 3, group: 'silah', tier: 4, time: 230, requires: ['av_m42', 'hd_57'],
    desc: 'Üstü açık tarette iki 57 mm S-68: 2,8 kg mermi, 5,5 km eğik menzil. Orta uçaksavarların en güçlüsü.', effect: 'Yuvalara ZSU-57-2 yerleşebilir' },
  // İngiltere'nin ve Japonya'nın araçları (2026-12-25). Yalnız kendi ülkelerinin ağacında (`fresh`: ülkesiz eski kayıtlarda yok)
  ...fresh([
    { id: 'av_lightaa1', name: 'Light AA Mk I', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 70, requires: ['hd_fort1'],
      desc: 'Hafif tank gövdesinde üstü açık taret, dört 7,92 mm Besa makineli. Ucuz ve çok mermi atar, ama mermisi küçük ve menzili kısa.', effect: 'Yuvalara Light AA Mk I yerleşebilir' },
    { id: 'av_staghound', name: 'Staghound AA', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 90, requires: ['hd_fort1'],
      desc: 'Dört tekerlekli zırhlı araçta üstü açık, motorla dönen taret, iki 12,7 mm Browning.', effect: 'Yuvalara Staghound AA yerleşebilir' },
    { id: 'av_skink', name: 'Skink', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 130, requires: ['hd_fort1', 'hd_oerlikon'],
      desc: 'Kanada’nın Grizzly tankında kapalı döküm taret: dört 20 mm Polsten, dakikada 1.800 mermi.', effect: 'Yuvalara Skink yerleşebilir' },
    { id: 'av_crusaderaa2', name: 'Crusader AA Mk II', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 145, requires: ['hd_fort1', 'hd_oerlikon'],
      desc: 'Crusader III tankının gövdesinde kapalı taret: iki 20 mm Oerlikon, mürettebat zırhın içinde.', effect: 'Yuvalara Crusader AA Mk II yerleşebilir' },
    { id: 'av_falcon', name: 'Falcon', kind: 'aa', era: 3, group: 'silah', tier: 4, time: 220, requires: ['hd_fort1'],
      desc: 'Abbot gövdesinde kapalı taret: iki 30 mm Hispano-Suiza topu, 2,8 km menzil. İngiltere’nin en güçlü hafif uçaksavarı.', effect: 'Yuvalara Falcon yerleşebilir' },
    { id: 'av_crusaderaa1', name: 'Crusader AA Mk I', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 150, requires: ['hd_40', 'hd_fort1'],
      desc: 'Crusader III tankının gövdesinde, dört yüzlü zırh kalkanın içinde Bofors 40 mm.', effect: 'Yuvalara Crusader AA Mk I yerleşebilir' },
    { id: 'av_type94', name: 'Type 94 (Type 98 20 mm)', kind: 'aa', era: 1, group: 'silah', tier: 2, time: 90, requires: ['hd_20j', 'hd_fort1'],
      desc: 'Altı tekerlekli Type 94 kamyonunun kasasında Type 98 20 mm topu. Zırhı yok; ucuz.', effect: 'Yuvalara Type 94 kamyonu yerleşebilir' },
    { id: 'av_soki', name: 'So-Ki', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 120, requires: ['hd_fort1'],
      desc: 'Type 98 Ke-Ni hafif tankının gövdesinde kalkanlı ikiz 20 mm top. 1944’te denendi, tek örnekte kaldı.', effect: 'Yuvalara So-Ki yerleşebilir' },
    { id: 'av_m16j', name: 'M16 MGMC (JGSDF)', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 110, requires: ['hd_fort1'],
      desc: 'ABD’nin 1952’den başlayarak Japonya’ya verdiği M16: dört 12,7 mm makineli, dakikada 2.000’den fazla mermi.', effect: 'Yuvalara M16 MGMC (JGSDF) yerleşebilir' },
    { id: 'av_subi2', name: 'SUB I-2', kind: 'aa', era: 3, group: 'silah', tier: 4, time: 150, requires: ['hd_fort1'],
      desc: 'Type 73 zırhlı personel taşıyıcısının deneme aracında kayışla beslenen 20 mm Rh 202: seri hızı yüksek, namlu tek.', effect: 'Yuvalara SUB I-2 yerleşebilir' },
    { id: 'av_m19a1j', name: 'M19A1 (JGSDF)', kind: 'aa', era: 2, group: 'silah', tier: 3, time: 160, requires: ['hd_40', 'hd_fort1'],
      desc: 'Japon kara kuvvetlerinin M19A1’i: M24 Chaffee gövdesinde ikiz Bofors 40 mm.', effect: 'Yuvalara M19A1 (JGSDF) yerleşebilir' },
    { id: 'av_m42j', name: 'M42 (JGSDF)', kind: 'aa', era: 3, group: 'silah', tier: 4, time: 200, requires: ['hd_fort1'],
      desc: 'Japonya’nın 1960’tan başlayarak M19’ların yerine aldığı M42: M41 şasisinde ikiz Bofors 40 mm, daha iyi nişan.', effect: 'Yuvalara M42 (JGSDF) yerleşebilir' },
    // İkinci nesil jetlerin karşılığı (2027-01-02, kullanıcının listesi): radarlı 35 mm'likler ve ısı güdümlü füze araçları. Ağacın sonunda, o
    // jetlerle aynı dönemde; radarlılar erken ihbar ve atış kontrol radarını, füzeliler ülkenin ısı güdümlü füzesini de ister
    { id: 'av_gepard', name: 'Flakpanzer Gepard', kind: 'aa', era: 4, group: 'silah', tier: 5, time: 340, requires: ['av_ostwind2', 'hd_gunradar', 'radar_ew2', 'j_radarsight'],
      desc: 'Leopard 1 gövdesinde iki 35 mm Oerlikon topu, arama ve izleme radarı, hesaplayıcı: kısa ve çok isabetli diziler.', effect: 'Yuvalara Flakpanzer Gepard yerleşebilir' },
    { id: 'av_xm246', name: 'XM246', kind: 'aa', era: 4, group: 'silah', tier: 5, time: 360, requires: ['av_m42', 'hd_gunradar', 'radar_ew2', 'j_radarsight'],
      desc: 'M48 tankının gövdesinde iki 35 mm Oerlikon topu ve Phalanx’ın radarları: arama radarı 40 km’ye dek görür.', effect: 'Yuvalara XM246 yerleşebilir' },
    { id: 'av_chaparral', name: 'Imp. Chaparral', kind: 'aa', era: 4, group: 'silah', tier: 5, time: 340, requires: ['av_m163', 'us_aim9d'],
      desc: 'Paletli taşıyıcıda dört MIM-72C: Sidewinder’ın yerden atılan biçimi. Isı güdümlü, 6 km’ye dek.', effect: 'Yuvalara Imp. Chaparral yerleşebilir (üs başına en çok 2 füzeli araç)' },
    { id: 'av_strela10', name: 'Strela-10M', kind: 'aa', era: 4, group: 'silah', tier: 5, time: 320, requires: ['av_kugelblitz', 'de_aim9b'],
      desc: 'Doğu Alman ordusunun MT-LB gövdesindeki füze aracı: çok çabuk dönen kulede dört ısı güdümlü 9M37M, 5 km’ye dek.', effect: 'Yuvalara Strela-10M yerleşebilir (üs başına en çok 2 füzeli araç)' },
  ]),
  { id: 'hd_ammo', name: 'Gelişmiş uçaksavar mühimmatı', kind: 'aa', era: 2, group: 'silah', tier: 4, time: 140, requires: ['hd_37', 'w_hispano'],
    desc: 'Daha güçlü patlayıcı ve iyileştirilmiş tapalar. Tüm bataryalarda geçerli; ayrıca kurulum gerekmez.', effect: 'Tüm uçaksavar hasarı +%15' },
  { id: 'hd_rangefinder', name: 'Optik telemetre', kind: 'aa', era: 1, group: 'nisan', tier: 1, time: 90, requires: ['hd_20'],
    desc: 'Mesafe ölçümü: tüm silahların nişan hatası azalır, hedef daha çabuk alınır.', effect: 'Mevziye kurulur' },
  { id: 'hd_predictor', name: 'Mekanik atış hesaplayıcı', kind: 'aa', era: 2, group: 'nisan', tier: 2, time: 150, requires: ['hd_88'],
    desc: 'Hedefin rotasını hesaplayıp ön nişanı otomatik verir. Ağır ve orta toplarda büyük isabet artışı.', effect: 'Mevziye kurulur' },
  { id: 'hd_gunradar', name: 'Atış kontrol radarı', kind: 'aa', era: 2, group: 'nisan', tier: 3, time: 200, requires: ['radar_ew1', 'hd_predictor'],
    desc: 'Uçaksavar mevzisine radar: hedefi gözle görmeden izler, ağır topların hatası çok azalır.', effect: 'Mevziye kurulur' },
  { id: 'hd_vt', name: 'Yakınlık tapası', kind: 'aa', era: 2, group: 'nisan', tier: 4, time: 240, requires: ['hd_gunradar'],
    desc: 'Mermiler hedefe yaklaşınca patlar: öldürücü yarıçap büyür.', effect: 'Mevziye kurulur' },
  { id: 'hd_crew', name: 'Uçaksavar topçu okulu', kind: 'aa', era: 1, group: 'nisan', tier: 2, time: 110, requires: ['hd_rangefinder', 'observer'],
    desc: 'Eğitimli nişancılar hedefi daha çabuk alır, daha az ıskalar. Tüm bataryalarda geçerli; kurulum gerekmez.', effect: 'Mürettebat becerisi +%22' },
  { id: 'hd_fort1', name: 'Mevzi tahkimatı I', kind: 'aa', era: 1, group: 'tahkimat', tier: 1, time: 60, requires: [],
    desc: 'Kum torbası yerine beton çukurlar ve cephane sığınakları: mevziler seviye 2’ye yükseltilebilir, silah yuvası 2’den 4’e çıkar.', effect: 'Seviye 2 yükseltmesi' },
  { id: 'hd_fort2', name: 'Mevzi tahkimatı II', kind: 'aa', era: 2, group: 'tahkimat', tier: 2, time: 90, requires: ['hd_fort1', 'hd_37'],
    desc: 'Derin beton çukurlar ve komuta sığınağı: mevziler seviye 3’e yükseltilebilir, bataryaya gelen bomba ve roket hasarı %15 azalır.', effect: 'Seviye 3 yükseltmesi' },
  { id: 'hd_camo', name: 'Kamuflaj ve sahte mevziler', kind: 'aa', era: 2, group: 'tahkimat', tier: 3, time: 120, requires: ['hd_fort2'],
    desc: 'Ağlar, boyalar ve tahta sahte toplar: saldıranlar gerçek yuvaları ayırt etmekte zorlanır. Tüm bataryalarda geçerli.', effect: 'Bataryalara bomba/roket hasarı −%25' },
  { id: 'hd_fort3', name: 'Mevzi tahkimatı III (flak kalesi)', kind: 'aa', era: 3, group: 'tahkimat', tier: 4, time: 160, requires: ['hd_fort2', 'hd_88', 'hd_camo'],
    desc: 'Beton flak kalesi: mevziler seviye 4’e yükseltilebilir, bataryaya gelen bomba ve roket hasarı toplam %30 azalır.', effect: 'Seviye 4 yükseltmesi' },

  // ================================================================ Maden
  // Derin maden ocağının araştırması (2027-01-02, kullanıcı: "bir araştırma gerekli"): modeli ikinci nesil jetlerin döneminden olduğu için
  // o dönemin sayfasında, önkoşulsuz. Ocağı kurmak da (STRUCTURE_DEFS.deepmine.requires) ocağı derinleştirmek de (world.deepenBlock) bunu ister
  mod('eco_deepmine', 'Derin kuyu madenciliği', 4, 'maden', 240, [],
    'Beton kuyu kulesi, güçlü elektrikli vinç ve havalandırmayla ocak çok daha derine iner. Derin maden ocağı kurulur; çalışan bir maden ocağı da panelinden derin ocağa çevrilir.', 'Derin maden ocağı'),

  // ================================================================ Radar ve komuta
  { id: 'observer', name: 'Hava gözetleme ağı', kind: 'radar', era: 1, tier: 1, time: 60, requires: [],
    desc: 'Yer gözcüleri ve telefon hattı: yapılarınızın çevresinde görülen uçaklar daha uzaktan ve kesin bildirilir.', effect: 'Gözcü menzili +%50' },
  { id: 'radio', name: 'Telsiz ağı', kind: 'radar', era: 1, tier: 1, time: 70, requires: [],
    desc: 'Görülen düşman uçakları tüm kollarla paylaşılır.', effect: 'Temas paylaşımı' },
  { id: 'radar_ew1', name: 'Erken ihbar radarı I', kind: 'radar', era: 1, tier: 2, time: 180, requires: ['hd_rangefinder'],
    desc: 'Radar istasyonu kurulabilir: 80 km menzil. Alçak irtifada (≈350 m altı) kör, tepelerin arkasını göremez.', effect: 'Radar istasyonu' },
  { id: 'gci', name: 'Yer kontrollü önleme', kind: 'radar', era: 2, tier: 3, time: 120, requires: ['radar_ew1', 'radio'],
    desc: 'Radar temasları avcılara iletilir; önleme ve devriye kolları gözle görmeden hedefe yönlendirilir.', effect: 'GCI' },
  { id: 'radar_ew2', name: 'Erken ihbar radarı II', kind: 'radar', era: 2, tier: 3, time: 200, requires: ['radar_ew1'],
    desc: '120 km menzil, alçak irtifa kör bölgesi ≈120 m’ye iner.', effect: 'Radarlar seviye II' },
];

// Zorluk: yukarıdaki süreler taban değerdir. Gerçek süre dönemle (modifikasyon, hava savunma, radar) ya da
// rütbeyle (uçak) büyür: erken pervaneli 3-5 dk, ilk jetler 10-20 dk, F-86 / MiG-15 yarım saati bulur.
for (const t of TECH) {
  const en = EN ? TECH_EN[t.id] : undefined;
  if (en) [t.name, t.desc, t.effect] = en;
  if (t.kind === 'aircraft') t.time = Math.round(t.time * (2 + 0.6 * (t.rank ?? 1)));
  else t.time = Math.round(t.time * ([0, 3, 4, 5, 5][t.era] ?? 4));
}

/**
 * Erken erişim (2026-12-03, kullanıcı isteği): uçak yolları ülkelere göre. Ağaç ve şeritler aynı; her uçağın uçak önkoşulu kendi
 * ülkesinin uçağıdır: aynı şeritteki bir önceki (yıl, sonra sıra), yoksa aynı türün (avcı ya da saldırı uçağı), o da yoksa (yalnız saldırı uçağında)
 * ülkenin daha eski herhangi bir uçağı, o da yoksa yalnız teknoloji önkoşulu (ülkenin ilk uçağı). Avcı bombardıman uçağına bağlanmaz
 * (2026-12-07: Ki-21 Japon ağacının tek başı olup A6M2'yi de arkasına alıyordu; Il-2 ← I-16 gibi saldırı uçağının avcıya bağlanması kalır). Teknoloji önkoşulları (motor, kanat, jet) ve başlangıç uçakları aynı kalır.
 * Sıra yıla göredir, panonun sütunları gibi: önkoşul hep soldan gelir (1940'ın A6M2'si → 1941'in Ki-43-I'i). Basamağa göre
 * sıralamak denendi (2026-12-06): pano geriye bağlanıyor, Blenheim'ın önkoşulu da değişiyordu.
 */
// Ülke yolunda elle verilen öncüller (kullanıcı, 2026-12-09): kuralın seçtiğinin yerine geçer. Sovyet bombardıman yolu
// Pe-2 → Il-4 → Pe-8 (Pe-2 pike şeridinde ama Il-4'ün öncülü); Su-9 ile MiG-15 ayrı: Su-9 La-7'nin ardından, MiG-15 MiG-9'un ardından.
// LaGG-3 → La-5FN → La-7 kuralın seçtiğiyle aynı (panoda ardıl artık her zaman öncülünün sağında: research.ts layoutTimeline).
// ABD bombardıman yolu SBD-3 → B-25J → B-17 → B-29 (2026-12-21): B-17 B-17E olunca yılı 1943'ten 1941'e indi, kural onu B-25J'nin önüne
// alıyordu (ağır bombardıman orta bombardımandan önce, botların sırası da değişiyordu); yol eskisi gibi kalır.
export const PATH_PARENT: Record<string, string> = {
  ac_il4: 'ac_pe2', ac_pe8: 'ac_il4', ac_su9: 'ac_la7', ac_mig9: 'ac_la7', ac_mig15: 'ac_mig9', ac_la5fn: 'ac_lagg3', ac_la7: 'ac_la5fn', ac_tu2: 'ac_pe8', ac_tu4: 'ac_pe8', ac_il28: 'ac_tu2', ac_f6f5: 'ac_f4f4', ac_a20g: 'ac_b25j',
  ac_seahurricane1c: 'ac_hurricane1', ac_hurricane4: 'ac_seahurricane1c', ac_mosquito: 'ac_beaufighter6c', ac_tempest5: 'ac_typhoon', ac_seafury: 'ac_tempest5', ac_meteor8: 'ac_meteor3', ac_attacker: 'ac_spitfire14', ac_whirlwind1: 'ac_hurricane1',
  ac_beaufighter6c: 'ac_blenheim', ac_hornet3: 'ac_mosquito', ac_halifax3: 'ac_blenheim',
  ac_b25j: 'ac_sbd3', ac_b17g: 'ac_b25j', ac_b29: 'ac_b17g',
  ac_b66b: 'ac_b57b',
  // Panther araya girince F-86F'nin öncülü değişmesin; donanma ve hava kuvvetleri kendi soyunda ilerler (2026-12-25)
  ac_f9f2: 'ac_f8f', ac_f86f: 'ac_f84g', ac_f84f: 'ac_f84g', ac_f100d: 'ac_f86f', ac_a4b: 'ac_f9f2', ac_f8u2: 'ac_f9f2',
  ac_f104a: 'ac_f100d',
  // Batı Almanya'nın yolu Doğu'nun MiG-15'inden ayrı ilerler
  ac_cl13: 'ac_f84fde', ac_f104g: 'ac_cl13', ac_g91r3: 'ac_f84fde', ac_mig19ddr: 'ac_mig15ddr',
  ac_yak23: 'ac_yak9p', ac_mig17: 'ac_mig15', ac_mig19pt: 'ac_mig17', ac_mig21: 'ac_mig19pt', ac_su7b: 'ac_su9', ac_yak28b: 'ac_il28',
  ac_hunterf6: 'ac_venomfb4', ac_venomfb4: 'ac_vampire', ac_javelin9: 'ac_meteor8', ac_scimitar: 'ac_attacker',
  ac_buccaneers2: 'ac_canberra', ac_lightningf6: 'ac_hunterf6',
  ac_f104j: 'ac_f86f40', ac_t2: 'ac_f104j', ac_f1: 'ac_t2',
};

function nationPaths(list: TechNode[]): void {
  const acs = list.filter((t) => t.kind === 'aircraft' && !t.future && t.specId && SPECS[t.specId]);
  const when = (t: TechNode) => SPECS[t.specId!].year + (t.rank ?? 0) / 100;
  const fighter = (t: TechNode) => t.line === 'hafif' || t.line === 'enerji' || t.line === 'agir';
  const latest = (arr: TechNode[]) => arr.reduce<TechNode | undefined>((a, b) => (!a || when(b) > when(a) ? b : a), undefined);
  const jet = (t: TechNode) => SPECS[t.specId!].generation.startsWith('J');
  for (const t of acs) {
    t.shared = { requires: t.requires, stage: t.stage };
    // Ülke panosunda pervaneli pervaneliler sekmesinde (kullanıcı, 2026-12-09: F4U-4, F8F, B-29, AD-4, A-26B ve Sea Fury ilk
    // jetlerin sekmesindeydi); ortak ağaçta elle verilen 2. aşama kalır
    if (!jet(t)) t.stage = undefined;
  }
  for (const t of acs) {
    if (t.starting) continue;
    const origin = SPECS[t.specId!].origin;
    // Pervanelinin öncülü jet olmaz (Sea Fury Meteor'a bağlanıyordu)
    const older = acs.filter((o) => o !== t && SPECS[o.specId!].origin === origin && when(o) < when(t) && (jet(t) || !jet(o)));
    const fixed = acs.find((o) => o.id === PATH_PARENT[t.id]);
    const prev = fixed ?? latest(older.filter((o) => o.line === t.line)) ?? latest(older.filter((o) => fighter(o) === fighter(t))) ?? (fighter(t) ? undefined : latest(older));
    const tech = t.requires.filter((id) => !id.startsWith('ac_'));
    t.requires = prev ? [prev.id, ...tech] : tech;
  }
}
nationPaths(TECH);

export const TECH_BY_ID: Record<string, TechNode> = Object.fromEntries(TECH.map((t) => [t.id, t]));

/** Topun ya da aracın araştırma düğümü → silah. */
const AA_NODE_WEAPON = new Map<string, AAWeaponId>(
  AA_WEAPON_ORDER.filter((id) => AA_WEAPONS[id].requires).map((id) => [AA_WEAPONS[id].requires!, id]),
);
/** Ülkede gizlenen top ve araç düğümleri; ülkede önkoşulu değişen düğümlerin önkoşulları (tam liste). */
const AA_HIDE = {} as Record<NationId, Set<string>>;
const AA_REQ = {} as Record<NationId, Record<string, string[]>>;

/**
 * Hava savunmasının ülke ağaçları (2026-12-23; ülkenin topları aaWeapons.ts `AA_NATION_GUNS`). Ülkenin topları sınıf şeridinde (hafif,
 * orta, ağır), araçları kendi şeridinde güce göre dizilir; her düğüm şeridindeki bir öncekini ister. Şeridin ilki: hafif ve orta topta
 * başlangıç topu (araştırması baştan açık), ağır topta ilk orta top (yoksa ilk hafif) ve telemetre, araçta tahkimat I. Düğümün top dışı
 * önkoşulları (telemetre, nişan hesaplayıcı, tahkimat) kalır, aracın kendi ülkesinin topuna bağı da (M16 M45'i, Wirbelwind Flakvierling'i
 * ister); kendisine geri dönen önkoşul düşer (ABD'nin ilk ağır topu 90 mm, nişan hesaplayıcı ise ilk ağır topu ister). Top dışı
 * düğümlerin top önkoşulu (2 cm, 37 mm, 8,8 cm) ülkenin o sınıftaki ilk topuna döner: hafifte başlangıç topu, ortada ilk orta top (yoksa
 * ilk ağır top), ağırda ilk ağır top. Ortak ağaçta Flak 41 ile 10,5 cm ABD'nin 90 mm'sini, ABD'nin M45'i İsviçre Oerlikon'unu istiyordu.
 */
function aaNationPaths(): void {
  const isGun = (id: string) => AA_NODE_WEAPON.has(id);
  for (const n of Object.keys(AA_NATION_GUNS) as NationId[]) {
    const own = AA_NATION_GUNS[n];
    const starter = AA_STARTER[n];
    const starterNode = AA_WEAPONS[starter].requires ?? undefined;
    AA_HIDE[n] = new Set([...AA_NODE_WEAPON].filter(([, w]) => !own.includes(w)).map(([node]) => node));
    // Başlangıç topunun düğümü baştan açık, önkoşulu yok (ortak ağaçta Tip 96 Oerlikon'u istiyordu)
    const req: Record<string, string[]> = starterNode ? { [starterNode]: [] } : {};
    const lane = (cls: AAClass, vehicle: boolean) =>
      own.filter((id) => id !== starter && AA_WEAPONS[id].cls === cls && !!AA_WEAPONS[id].vehicle === vehicle)
        .sort((a, b) => AA_WEAPONS[a].rank - AA_WEAPONS[b].rank)
        .map((id) => AA_WEAPONS[id].requires!);
    const light = lane('hafif', false);
    const medium = lane('orta', false);
    const heavy = lane('agir', false);
    const first: Record<AAClass, string | undefined> = { hafif: starterNode, orta: medium[0] ?? light[0] ?? heavy[0], agir: heavy[0], fuze: undefined };
    const ownGun = (q: string) => isGun(q) && own.includes(AA_NODE_WEAPON.get(q)!) && !AA_WEAPONS[AA_NODE_WEAPON.get(q)!].vehicle;
    const chain = (nodes: string[], head: (string | undefined)[], vehicles: boolean) => nodes.forEach((id, i) => {
      const keep = TECH_BY_ID[id].requires.filter((q) => !isGun(q) || (vehicles && ownGun(q)));
      req[id] = [...new Set([...(i ? [nodes[i - 1]] : head), ...keep])].filter((q): q is string => !!q && q !== id);
    });
    chain(light, [starterNode], false);
    chain(medium, [starterNode], false);
    chain(heavy, [medium[0] ?? light[0] ?? starterNode, 'hd_rangefinder'], false);
    const lightArac = lane('hafif', true);
    chain(lightArac, ['hd_fort1'], true);
    chain(lane('orta', true), ['hd_fort1'], true);
    // Füzeli araç hafif araçların sonuncusunun ardından
    chain(lane('fuze', true), [lightArac[lightArac.length - 1] ?? 'hd_fort1'], true);
    // Top dışı düğümlerin top önkoşulları
    for (const t of TECH) {
      if (isGun(t.id) || !t.requires.some(isGun)) continue;
      req[t.id] = [...new Set(t.requires.map((q) => (isGun(q) ? first[AA_WEAPONS[AA_NODE_WEAPON.get(q)!].cls] : q)))]
        .filter((q): q is string => !!q);
    }
    // Topa geri dönen önkoşul (top dışı düğüm o topu istiyorsa) toptan düşer
    const reqOf = (id: string) => req[id] ?? TECH_BY_ID[id]?.requires ?? [];
    const reaches = (from: string, to: string, seen = new Set<string>()): boolean => {
      if (from === to) return true;
      if (seen.has(from)) return false;
      seen.add(from);
      return reqOf(from).some((q) => reaches(q, to, seen));
    };
    for (const id of Object.keys(req)) if (isGun(id)) req[id] = req[id].filter((q) => !reaches(q, id));
    AA_REQ[n] = req;
  }
}
aaNationPaths();

/** Ülkenin başlangıç topunun araştırma düğümü (M2 Browning'in düğümü yok). */
export const aaStarterNode = (nation?: NationId): string | undefined => AA_WEAPONS[aaStarter(nation)].requires ?? undefined;

/**
 * Düğümün bu ülkedeki önkoşulları (erken erişim, nationTech.ts `NATION_REQ`): ülkede bazı uçaklar kendi motorunun düğümünden
 * açılır (MiG-3 Mikulin'den). Ülkesiz (karışık) tarafta ortak ağacın önkoşulları (`shared`): ülke yollarından önceki ağaç.
 */
export function requiresOf(t: TechNode, nation?: NationId): string[] {
  if (!nation) return t.shared?.requires ?? t.requires;
  const aa = AA_REQ[nation]?.[t.id];
  if (aa) return aa;
  const sw = NATION_REQ[nation]?.[t.id];
  return sw ? t.requires.map((id) => sw[id] ?? id) : t.requires;
}

/** Düğümün araştırma panosundaki aşaması bu ülkede (ülkesiz tarafta ortak ağacınki). */
export function stageIn(t: TechNode, nation?: NationId): number | undefined {
  return !nation && t.shared ? t.shared.stage : t.stage;
}

/**
 * Düğüm bu ülkede görünür ve araştırılabilir mi: ülkeye özel düğüm yalnız kendi ülkesinde, gizlenen ortak düğüm o ülkede yok.
 * Ülkesiz (karışık) tarafta ülke ağaçlarının yeni uçakları (`fresh`) yok: ağaç ayrımından önceki ortak ağaç.
 */
export function techVisible(t: TechNode, nation?: NationId): boolean {
  if (t.nation) return t.nation === nation;
  if (!nation) return !t.fresh;
  if (AA_HIDE[nation]?.has(t.id)) return false;
  return !NATION_HIDE[nation]?.includes(t.id);
}

let textNation: NationId | undefined;
const GENERIC_TEXT = new Map<string, [string, string, string | undefined]>();

/**
 * Mühendislik düğümlerinin görünen metni oyuncunun ülkesine göre (nationTech.ts `NATION_TEXT`: İngiliz "Merlin XX", Alman
 * "DB 601 ve 605"…). Ekranda tek oyuncu var: dünya bağlanınca (game.ts attachWorld) ve araştırma penceresi çizilirken çağrılır;
 * ülkesiz oyunda ortak metin geri gelir. Botların araştırması metni kullanmaz.
 */
export function setTechNation(n: NationId | undefined): void {
  if (n === textNation) return;
  textNation = n;
  for (const t of TECH) {
    const v = n ? NATION_TEXT[n]?.[t.id] : undefined;
    if (!v && !GENERIC_TEXT.has(t.id)) continue;
    if (!GENERIC_TEXT.has(t.id)) GENERIC_TEXT.set(t.id, [t.name, t.desc, t.effect]);
    const g = GENERIC_TEXT.get(t.id)!;
    t.name = v?.[0] ?? g[0];
    t.desc = v?.[1] ?? g[1];
    t.effect = v?.[2] ?? g[2];
  }
}

export function aircraftNode(specId: string): TechNode | undefined {
  return TECH_BY_ID[`ac_${specId}`];
}

interface SlotState {
  current: { id: string; progress: number; paid: number } | null;
  queue: string[];
}

/** Savaş puanı havuzu araştırmayı en fazla bu kadar hızlandırır (1 + BOOST). */
export const BOOST = 1;

export class Research {
  readonly done = new Set<string>();
  readonly slots: Record<Slot, SlotState> = {
    tech: { current: null, queue: [] },
    vehicle: { current: null, queue: [] },
    defense: { current: null, queue: [] },
  };
  /** Savaş puanı havuzu (araştırma saniyesi cinsinden). */
  points = 0;
  totalPoints = 0;
  /** Her tamamlanan araştırmada artar (etki önbelleği için). */
  version = 0;
  /** Tarafın ülkesi (erken erişim): mühendislik düğümlerinin etkisi, önkoşulları ve görünürlüğü ona göre (nationTech.ts). */
  nation?: NationId;
  /** Araştırma başlarken ödeme: ödenen tutar ya da (para yetmezse) null. Yoksa ücretsiz. */
  payer: ((t: TechNode) => number | null) | null = null;
  refunder: ((amount: number) => void) | null = null;
  /** Parası beklenen düğüm (hat başına). */
  readonly waiting: Record<Slot, string | null> = { tech: null, vehicle: null, defense: null };
  private modsCache: { version: number; mods: ModEffects } | null = null;
  private specMods = new Map<string, { version: number; mods: ModEffects }>();

  constructor(initial: string[] = []) {
    for (const t of TECH) if (t.starting) this.done.add(t.id);
    for (const id of initial) this.done.add(id);
  }

  has(id: string | undefined): boolean {
    return !id || this.done.has(id);
  }

  hasAircraft(specId: string): boolean {
    return this.done.has(`ac_${specId}`);
  }

  slotOf(t: TechNode): Slot {
    return t.kind === 'aircraft' ? 'vehicle' : t.kind === 'mod' ? 'tech' : 'defense';
  }

  available(t: TechNode): boolean {
    return !t.future && techVisible(t, this.nation) && !this.done.has(t.id) && requiresOf(t, this.nation).every((r) => this.done.has(r));
  }

  /**
   * Tarafın ülkesini ver (yeni harekât ve kayıt yükleme). Sırada ülkede görünmeyen düğüm kalmaz; ülkede önkoşulu değişen sıradaki
   * işin eksik önkoşulları sıraya girer (ülke mühendisliğinden önceki kayıtlar).
   */
  setNation(n: NationId | undefined): void {
    this.nation = n;
    this.version++;
    // Ülkenin başlangıç topu baştan açık (hava savunmasının ülke ağaçlarından önceki kayıtlarda da)
    const starter = n ? aaStarterNode(n) : undefined;
    if (starter) this.done.add(starter);
    for (const k of SLOT_ORDER) {
      const sl = this.slots[k];
      const keep = sl.queue.filter((id) => TECH_BY_ID[id] && techVisible(TECH_BY_ID[id], n));
      sl.queue.splice(0, sl.queue.length, ...keep);
      if (this.waiting[k] && !keep.includes(this.waiting[k]!)) this.waiting[k] = null;
    }
    for (const k of SLOT_ORDER) {
      for (const id of [...this.slots[k].queue]) for (const r of requiresOf(TECH_BY_ID[id], n)) this.enqueue(r);
    }
  }

  isActive(id: string): boolean {
    return SLOT_ORDER.some((k) => this.slots[k].current?.id === id);
  }

  isQueued(id: string): boolean {
    return SLOT_ORDER.some((k) => this.slots[k].queue.includes(id));
  }

  /** Araştırmayı başlat ya da kuyruğa ekle. Önkoşulları eksikse onları da kendi hatlarına koyar. */
  enqueue(id: string): void {
    const t = TECH_BY_ID[id];
    if (!t || t.future || !techVisible(t, this.nation) || this.done.has(id) || this.isActive(id) || this.isQueued(id)) return;
    for (const r of requiresOf(t, this.nation)) this.enqueue(r);
    this.slots[this.slotOf(t)].queue.push(id);
    this.startNext(this.slotOf(t));
  }

  cancel(id: string): void {
    for (const k of SLOT_ORDER) {
      const sl = this.slots[k];
      const i = sl.queue.indexOf(id);
      if (i >= 0) sl.queue.splice(i, 1);
      if (sl.current?.id === id) {
        // İptalde harcanmamış kısmın %80'i geri döner
        if (sl.current.paid > 0) this.refunder?.(Math.round(sl.current.paid * (1 - sl.current.progress) * 0.8));
        sl.current = null;
        this.startNext(k);
      }
      if (this.waiting[k] === id) this.waiting[k] = null;
    }
  }

  /** Savaş puanı kazan (düşürme, isabet, görev). */
  award(points: number): void {
    if (points <= 0) return;
    this.points += points;
    this.totalPoints += points;
  }

  /** Şu an puan havuzu araştırmayı hızlandırıyor mu. */
  get boosting(): boolean {
    return this.points > 0 && SLOT_ORDER.some((k) => !!this.slots[k].current);
  }

  get mods(): ModEffects {
    if (!this.modsCache || this.modsCache.version !== this.version) {
      this.modsCache = { version: this.version, mods: computeMods(this.done, undefined, this.nation) };
    }
    return this.modsCache.mods;
  }

  /** Bu uçağa uygulanan etkiler (yalnız ona uygun araştırmalar). */
  modsFor(spec: AircraftSpec): ModEffects {
    const c = this.specMods.get(spec.id);
    if (c && c.version === this.version) return c.mods;
    const mods = computeMods(this.done, spec, this.nation);
    this.specMods.set(spec.id, { version: this.version, mods });
    return mods;
  }

  private startNext(slot: Slot): void {
    const sl = this.slots[slot];
    if (sl.current) return;
    const i = sl.queue.findIndex((id) => this.available(TECH_BY_ID[id]));
    if (i < 0) {
      this.waiting[slot] = null;
      return;
    }
    const id = sl.queue[i];
    const paid = this.payer ? this.payer(TECH_BY_ID[id]) : 0;
    if (paid === null) {
      // Para yetmiyor: sırada bekler, her adımda yeniden denenir
      this.waiting[slot] = id;
      return;
    }
    this.waiting[slot] = null;
    sl.queue.splice(i, 1);
    sl.current = { id, progress: 0, paid };
  }

  /**
   * Eski kayıt: hava savunma ve radar işleri mühendislik hattındaydı. Sürmekte olan iş ilerlemesi ve ödenen parasıyla, sıradakiler
   * sırasıyla yeni hatta geçer.
   */
  moveOldDefenseJobs(): void {
    const old = this.slots.tech;
    const def = this.slots.defense;
    const isDef = (id: string) => TECH_BY_ID[id] && this.slotOf(TECH_BY_ID[id]) === 'defense';
    if (old.current && isDef(old.current.id) && !def.current) {
      def.current = old.current;
      old.current = null;
    }
    const moved = old.queue.filter(isDef);
    if (moved.length) {
      def.queue.push(...moved);
      old.queue.splice(0, old.queue.length, ...old.queue.filter((id) => !isDef(id)));
    }
  }

  /** Tamamlanan araştırmaların kimlikleri. */
  /** instant: basic sandbox mode, sıradaki araştırma anında biter. */
  update(dt: number, instant = false): string[] {
    const out: string[] = [];
    for (const k of SLOT_ORDER) {
      const sl = this.slots[k];
      if (!sl.current) {
        this.startNext(k);
        continue;
      }
      const t = TECH_BY_ID[sl.current.id];
      const drain = Math.min(this.points, BOOST * dt);
      this.points -= drain;
      sl.current.progress += instant ? 1 : (dt + drain) / Math.max(t.time, 1);
      if (sl.current.progress >= 1) {
        this.done.add(t.id);
        this.version++;
        sl.current = null;
        out.push(t.id);
        for (const n of SLOT_ORDER) this.startNext(n);
      }
    }
    return out;
  }

  /** Kalan süre tahmini (puan havuzu dahil). */
  remaining(id: string): number {
    const t = TECH_BY_ID[id];
    const cur = this.slots[this.slotOf(t)].current;
    const left = t.time * (1 - (cur?.id === id ? cur.progress : 0));
    const boosted = Math.min(this.points, left * BOOST / (1 + BOOST));
    return left - boosted;
  }
}
