// Ansiklopedi makaleleri: uçaksavar araçları (kendinden yürüyen uçaksavarlar). Biçim topların makaleleriyle aynı (GunArticle);
// sayfa, taşıyıcının verilerini (yürüyen takım, zırh, ağırlık, hız, üretim) silah tablosundan (aaWeapons.ts `vehicle`) kendisi ekler.
// Tarih ve sayılar yaygın kaynaklarla uyuşmalı; emin olunmayan bilgi yazılmaz, aralıkla ya da "yaklaşık" ile verilir.
// Adresler liste.ts AA_ENCYCLOPEDIA'da: makalesi yazılmayan aracın adresi de olmaz (hangardaki bağlantı 404'e gitmesin).

import { t } from '../tur';
import type { GunArticle } from './hava-savunmasi';

export const KV = {
  country: t('Ülke', 'Country'),
  maker: t('Tasarım ve üretim', 'Design and manufacture'),
  service: t('Hizmete giriş', 'Entered service'),
  chassis: t('Şasi', 'Chassis'),
  gun: t('Silah', 'Armament'),
  round: t('Fişek', 'Cartridge'),
  rate: t('Atış hızı', 'Rate of fire'),
  ammo: t('Cephane', 'Ammunition carried'),
  engine: t('Motor', 'Engine'),
  crew: t('Mürettebat', 'Crew'),
  built: t('Üretim', 'Number built'),
  sight: t('Nişan', 'Fire control'),
};

export const VEHICLE_ARTICLES: GunArticle[] = [];
