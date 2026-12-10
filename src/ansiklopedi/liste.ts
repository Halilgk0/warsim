// Ansiklopedide sayfası olan uçaklar ve hava savunma silahları (kimlik → adres parçası) ve adresler. Oyun da bunu okur (ana menü ve
// hangardan bağlantı); makalelerin metni makaleler.ts ve makale/hava-savunmasi.ts'te, oyun paketine girmez. Yeni makale yazılınca buraya da ekle.

export const ENCYCLOPEDIA: Record<string, string> = {
  hurricane1: 'hawker-hurricane-mk-i',
  spitfire1: 'supermarine-spitfire-mk-i',
  ju87b: 'junkers-ju-87-b-2-stuka',
  bf109e: 'messerschmitt-bf-109-e-4',
  bf110c: 'messerschmitt-bf-110-c-4',
  he111: 'heinkel-he-111-h-3',
  i16: 'polikarpov-i-16-tip-24',
  blenheim: 'bristol-blenheim-mk-iv',
  ju88a4: 'junkers-ju-88-a-4',
  do217e2: 'dornier-do-217-e-2',
  he177a5: 'heinkel-he-177-a-5',
  a6m2: 'mitsubishi-a6m2-zero',
  d3a1: 'aichi-d3a1-val',
  b5n2: 'nakajima-b5n2-kate',
  b6n2: 'nakajima-b6n2-tenzan',
  hs123a1: 'henschel-hs-123',
  he112b1: 'heinkel-he-112-b',
  hs129b2: 'henschel-hs-129',
  me410a1: 'messerschmitt-me-410-a-1',
  ki51: 'mitsubishi-ki-51-sonia',
  ki21: 'mitsubishi-ki-21-sally',
  ki43: 'nakajima-ki-43-i-hayabusa',
  yak1: 'yakovlev-yak-1',
  mig3: 'mikoyan-gurevich-mig-3',
  lagg3: 'lavochkin-gorbunov-gudkov-lagg-3',
  la5fn: 'lavochkin-la-5fn',
  f4f4: 'grumman-f4f-4-wildcat',
  il4: 'ilyushin-il-4',
  pe8: 'petlyakov-pe-8',
  tu2: 'tupolev-tu-2',
  spitfire5: 'supermarine-spitfire-mk-vb',
  bf109f: 'messerschmitt-bf-109-f-4',
  il2: 'ilyushin-il-2',
  sbd3: 'douglas-sbd-3-dauntless',
  p40e: 'curtiss-p-40e-warhawk',
  pe2: 'petlyakov-pe-2',
  spitfire9: 'supermarine-spitfire-mk-ix',
  spitfire14: 'supermarine-spitfire-f-mk-xiv',
  lancaster: 'avro-lancaster',
  bf109g: 'messerschmitt-bf-109-g-6',
  g4m2: 'mitsubishi-g4m2-betty',
  ki67: 'mitsubishi-ki-67-hiryu',
  ki44: 'nakajima-ki-44-ii-shoki',
  ki45: 'kawasaki-ki-45-kai-toryu',
  ki102: 'kawasaki-ki-102-randy',
  ki61: 'kawasaki-ki-61-i-hien',
  a6m5: 'mitsubishi-a6m5-zero',
  fw190a5: 'focke-wulf-fw-190-a-5',
  fw190d9: 'focke-wulf-fw-190-d-9',
  il2m3: 'ilyushin-il-2m3',
  typhoon: 'hawker-typhoon',
  tempest5: 'hawker-tempest-mk-v',
  ju87d: 'junkers-ju-87-d-5-stuka',
  b25j: 'north-american-b-25j-mitchell',
  b17g: 'boeing-b-17g-flying-fortress',
  p38j: 'lockheed-p-38j-lightning',
  mosquito: 'de-havilland-mosquito-fb-vi',
  p51d: 'north-american-p-51d-mustang',
  me262: 'messerschmitt-me-262',
  p47d: 'republic-p-47d-thunderbolt',
  il10: 'ilyushin-il-10',
  sb2c: 'curtiss-sb2c-4-helldiver',
  yak3: 'yakovlev-yak-3',
  la7: 'lavochkin-la-7',
  d4y3: 'yokosuka-d4y3-suisei',
  ki84: 'nakajima-ki-84-hayate',
  n1k2: 'kawanishi-n1k2-j-shiden-kai',
  j2m3: 'mitsubishi-j2m3-raiden',
  f6f5: 'grumman-f6f-5-hellcat',
  a26b: 'douglas-a-26b-invader',
  a20g: 'douglas-a-20g-havoc',
  seahurricane1c: 'hawker-sea-hurricane-mk-ic',
  whirlwind1: 'westland-whirlwind-mk1',
  beaufighter6c: 'bristol-beaufighter-mk-vic',
  hurricane4: 'hawker-hurricane-mk-iv',
  ar234: 'arado-ar-234-blitz',
  meteor3: 'gloster-meteor-f3',
  meteor8: 'gloster-meteor-f8',
  attacker: 'supermarine-attacker-fb1',
  hornet3: 'de-havilland-hornet-f3',
  halifax3: 'handley-page-halifax-b-mk-iii',
  f8f: 'grumman-f8f-1-bearcat',
  f4u4: 'vought-f4u-4-corsair',
  b29: 'boeing-b-29-superfortress',
  me262u4: 'messerschmitt-me-262-a-1a-u4',
  he162: 'heinkel-he-162-salamander',
  seafury: 'hawker-sea-fury',
  f80c: 'lockheed-f-80c-shooting-star',
  ad4: 'douglas-ad-4-skyraider',
  vampire: 'de-havilland-vampire',
  mig15: 'mikoyan-gurevich-mig-15',
  mig15ddr: 'mikoyan-gurevich-mig-15bis-dogu-almanya',
  il28: 'ilyushin-il-28',
  f84g: 'republic-f-84g-thunderjet',
  canberra: 'english-electric-canberra',
  f86f: 'north-american-f-86f-sabre',
  f86f40: 'north-american-f-86f-40-sabre-kyokko',
  kikka: 'nakajima-kikka',
  yak9p: 'yakovlev-yak-9p',
  su9: 'sukhoi-su-9-1946',
  mig9: 'mikoyan-gurevich-mig-9',
  ar234c3: 'arado-ar-234-c-3',
  tu14: 'tupolev-tu-14',
  b57b: 'martin-b-57b-canberra',
};

export const ENC_TR = '/ansiklopedi/';
export const ENC_EN = '/en/encyclopedia/';

/** Hava savunması bölümü: silah kimliği (airDefense) → adres parçası. Makaleler makale/hava-savunmasi.ts'te. */
export const AA_ENCYCLOPEDIA: Record<string, string> = {
  mg: 'm2-browning-12-7-mm',
  aa20: '2-cm-flak-38',
  oerlikon: 'oerlikon-20-mm',
  aa20q: '2-cm-flakvierling-38',
  aa37: '3-7-cm-flak-36',
  aa40: 'bofors-40-mm-l60',
  aa88: '8-8-cm-flak-36',
  aa90: '90-mm-m1',
  aa41: '8-8-cm-flak-41',
  aa128: '12-8-cm-flak-40',
  mg4: 'm45-quadmount',
  aa61k: '37-mm-61-k',
  aa85: '85-mm-52-k',
  aa94: 'qf-3-7-inc',
  aa105: '10-5-cm-flak-38',
};

/** Radarlar (hava savunması bölümünde): sistem kimliği (radarSets) → adres parçası. Makaleler makale/radarlar.ts'te. */
export const RADAR_ENCYCLOPEDIA: Record<string, string> = {
  freya: 'fumg-80-freya',
  chainhome: 'chain-home',
  scr270: 'scr-270',
  type7: 'ames-type-7',
  wassermann: 'fumg-402-wassermann',
  mew: 'an-cps-1-mew',
};

export const ENC_AA_TR = '/ansiklopedi/hava-savunmasi/';
export const ENC_AA_EN = '/en/encyclopedia/air-defence/';

/** Oyun warsimbox.com dışında (eski adres, itch.io) açıldıysa sayfalar ana adreste. */
const ORIGIN = typeof location !== 'undefined' && !/(^|\.)warsimbox\.com$|^localhost$|^127\./.test(location.hostname)
  ? 'https://warsimbox.com' : '';

/** Ansiklopedi ana sayfası ya da bir uçağın sayfası. */
export function encUrl(en: boolean, id?: string): string {
  const slug = id ? ENCYCLOPEDIA[id] : undefined;
  return `${ORIGIN}${en ? ENC_EN : ENC_TR}${slug ? `${slug}/` : ''}`;
}

/** Hava savunması bölümü ya da bir silahın sayfası. */
export function encAAUrl(en: boolean, id?: string): string {
  const slug = id ? AA_ENCYCLOPEDIA[id] : undefined;
  return `${ORIGIN}${en ? ENC_AA_EN : ENC_AA_TR}${slug ? `${slug}/` : ''}`;
}

/** Bir radarın sayfası (hava savunması bölümünde). */
export function encRadarUrl(en: boolean, id: string): string {
  const slug = RADAR_ENCYCLOPEDIA[id];
  return `${ORIGIN}${en ? ENC_AA_EN : ENC_AA_TR}${slug ? `${slug}/` : ''}`;
}
