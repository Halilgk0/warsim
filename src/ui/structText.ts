// Yapı açıklamaları maçın kurallarına göre. Olağan harekâtta katalogdaki metin (structure.ts) aynen. "Her şey bedava" ya da
// personel kuralı kapalı maçta (basic sandbox mode) kira, fiyat ve personel cümleleri çıkar: olmayan kuralı anlatmasın.

import type { World } from '../sim/world';
import { STRUCTURE_DEFS, type StructureKind } from '../sim/structures/structure';
import { L } from '../i18n';

export function structDesc(w: World, team: number, kind: StructureKind): string {
  const econ = w.economyEnabled;
  const crew = w.personnelOn(team);
  if (econ && crew) return STRUCTURE_DEFS[kind].desc;
  const rent = econ ? L(', kira getirir', ', brings in rent') : '';
  const people = crew ? L(' Her kişi bir pilot, mürettebat ya da bakımcı demek.', ' Each person is a pilot, crew member or mechanic.') : '';
  switch (kind) {
    case 'mine':
      return econ ? STRUCTURE_DEFS.mine.desc : L('Ocak ve tesisleri. Bu maçta her şey bedava: gelir getirmez.', 'A mine and its works. Everything is free in this match: it brings in no income.');
    case 'deepmine':
      return econ ? STRUCTURE_DEFS.deepmine.desc : L('Beton kuleli, modern ve derin ocak. Bu maçta her şey bedava: gelir getirmez.', 'A modern, deep mine with concrete towers. Everything is free in this match: it brings in no income.');
    case 'townhall':
      return econ ? STRUCTURE_DEFS.townhall.desc : L(
        'Saat kuleli belediye binası ve meydanı. Önünden ana cadde çıkar; evler ancak yolların yanına kurulur. Ekranında süren araştırma ve üretim görünür.',
        'A town hall with a clock tower and a square. The main street starts at its door; houses can only be built beside roads. Its screen shows research and production under way.',
      );
    case 'firestation':
      return L(
        `Garajlı itfaiye binası ve hortum kulesi. Kapsama alanındaki hasarlı ev, apartman ve belediye binasına araçla ekip gönderir${econ ? ', elle onarımın yarı fiyatına onarır' : ' ve onarır'}. ${crew ? '4 boşta personel ister; iki' : 'İki'} kez seviye atlar (${crew ? '+2 personel, ' : ''}daha geniş alan).`,
        `A fire station with engine bays and a hose tower. It sends crews by vehicle to damaged houses, apartment blocks and the town hall in its area and repairs them${econ ? ' for half the price of a manual repair' : ''}. ${crew ? 'Needs 4 free personnel; it' : 'It'} can be upgraded twice (${crew ? '+2 staff, ' : ''}wider area).`,
      );
    case 'smallhouse':
      return L(`Tek katlı küçük kır evi ve bahçesi: 2 kişi barınır${rent}. ${econ ? 'Ucuz ve çabuk' : 'Çabuk'} biter.`, `A small one-storey cottage with a garden: home to 2 people${rent}. ${econ ? 'Cheap and quick' : 'Quick'} to build.`) + people;
    case 'midhouse':
      return L(`Çatı katlı bahçeli ev: 3 kişi barınır${rent}.`, `A house with an attic floor and a garden: home to 3 people${rent}.`) + people;
    case 'house':
      return L(`İki katlı bahçeli müstakil ev: 4 kişi barınır${rent}.`, `A two-storey detached house with a garden: home to 4 people${rent}.`) + people;
    case 'apartment':
      return L(`Dört katlı apartman: 16 kişi barınır${econ ? ', en çok kirayı getirir' : ''}.`, `A four-storey block: home to 16 people${econ ? ' and the most rent' : ''}.`)
        + (crew ? L(' Az yerde çok personel; inşaatı daha uzun.', ' Lots of personnel in little space; takes longer to build.') : '');
    case 'cornershop':
      return econ ? STRUCTURE_DEFS.cornershop.desc : L('Tenteli küçük dükkân; önünde meyve sebze kasaları.', 'A small shop with a striped awning, crates of fruit and vegetables outside.');
    case 'store':
      return econ ? STRUCTURE_DEFS.store.desc : L('Geniş vitrinli, üç katlı büyük mağaza.', 'A large three-storey shop with wide display windows.');
    case 'park':
      return econ ? STRUCTURE_DEFS.park.desc : L('Ağaçlı mahalle parkı, banklar ve çakıl yollar.', 'A small neighbourhood park with trees, benches and gravel paths.');
    default:
      return STRUCTURE_DEFS[kind].desc;
  }
}
