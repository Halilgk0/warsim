// Noel Baba'nın kızağının sesi (2026-12-19, yalnız noel-ucak dalı): geyiklerin toynakları, koşum çıngırakları, ho ho ho.
// Kullanıcıya dinletmek için üç bakış; kurgu yok.

import type { World } from '../sim/world';
import { theater } from '../sim/scenarios';
import type { Subject, Take } from './takes';

const sleigh = (w: World): Subject | null => {
  const a = w.aircraft.find((x) => x.santa && x.status === 'flying');
  return a ? { ids: [a.id] } : null;
};
const setup = (w: World): void => {
  theater(w);
  w.santa.forceNight = true;
  w.santa.summon(w);
};

export const NOEL_TAKES: Take[] = [
  // Yanından, biraz arkasından: sekiz geyiğin dörtnalı, çıngıraklar, arada Noel Baba
  {
    id: 'noel_ses_yan', map: 'anakara', seed: 5, clock: 22, clouds: 0.3,
    setup, trigger: sleigh, offset: 1, maxWait: 30, duration: 16,
    shot: (c) => c.d.wing(c.ac(c.s.ids[0])!, { offset: [-14, 4, -10], look: [0, 0, 3], fov: 42 }),
  },
  // Önünden: geyikler kameraya doğru
  {
    id: 'noel_ses_on', map: 'anakara', seed: 5, clock: 22, clouds: 0.3,
    setup, trigger: sleigh, offset: 1, maxWait: 30, duration: 12,
    shot: (c) => c.d.wing(c.ac(c.s.ids[0])!, { offset: [9, 2, 24], look: [0, 0, 0], fov: 46 }),
  },
  // Uzaktan: ses kısılır ve boğuklaşır
  {
    id: 'noel_ses_uzak', map: 'anakara', seed: 5, clock: 22, clouds: 0.3,
    setup, trigger: sleigh, offset: 1, maxWait: 30, duration: 12,
    shot: (c) => c.d.wing(c.ac(c.s.ids[0])!, { offset: [-60, 18, -45], look: [0, 0, 0], fov: 30 }),
  },
];
