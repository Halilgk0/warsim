// Ansiklopedi makaleleri: her uçağın tarihçesi ve gerçek verileri, Türkçe ve İngilizce, döneme göre makale/*.ts
// dosyalarında (biçim tur.ts). Yalnız sayfa üretiminde kullanılır (sayfalar.ts, derlemede); oyun paketine girmez.
// Sıra ve ad, yıl, ülke uçak katalogundan (specs.ts) gelir; "Oyunda" bölümünün sayıları ve araştırma yolu da oradan
// türetilir. Burada yalnız elle yazılan metin durur. Yeni makalenin adresi liste.ts'e de yazılır.

import type { Article } from './tur';
import { A1937_1939 } from './makale/1937-1939';
import { A1940_1941 } from './makale/1940-1941';
import { A1942_1943 } from './makale/1942-1943';
import { A1944 } from './makale/1944';
import { A1945_1952 } from './makale/1945-1952';
import { F9F2 } from './makale/abd-f9f2';
import { F84F } from './makale/abd-f84f';
import { A4B } from './makale/abd-a4b';
import { F104A } from './makale/abd-f104a';
import { F100D } from './makale/abd-f100d';
import { F8U2 } from './makale/abd-f8u2';
import { B66B } from './makale/abd-b66b';
import { IL28_DDR } from './makale/almanya-il28';
import { F84F_DE } from './makale/almanya-f84f';
import { CL13 } from './makale/almanya-cl13';
import { F104G } from './makale/almanya-f104g';
import { G91R3 } from './makale/almanya-g91';
import { MIG19_DDR } from './makale/almanya-mig19';
import { MIG17F, MIG19PT, MIG21F13, SU7B, TU4, YAK23, YAK28B } from './makale/sovyet-jet';
import { BUCCANEER, HUNTER, JAVELIN, LIGHTNING, SCIMITAR, VENOM } from './makale/ingiliz-jet';
import { F104J, F1, T2 } from './makale/japon-jet';

export type { Article, Tx } from './tur';

// Dizideki yer önemsizdir: sıra uçak katalogundan gelir
A1945_1952.push(F104A);

export const ARTICLES: Article[] = [...A1937_1939, ...A1940_1941, ...A1942_1943, ...A1944, ...A1945_1952, F9F2, F84F, A4B, F100D, F8U2];
ARTICLES.push(B66B);
ARTICLES.push(IL28_DDR, F84F_DE, CL13, F104G, G91R3, MIG19_DDR, YAK23, MIG17F, MIG19PT, MIG21F13, SU7B, YAK28B, TU4);
ARTICLES.push(VENOM, HUNTER, JAVELIN, SCIMITAR, BUCCANEER, LIGHTNING);
ARTICLES.push(F104J, T2, F1);
