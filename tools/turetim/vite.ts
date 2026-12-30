// Vite eklentisi: uçakların türetilen başarımı (src/sim/aircraft/derived.ts) derlemede hesaplanır ve pakete tablo olarak konur.
// Her açılışta yeniden hesaplamak zayıf telefonda saniyeyi aşıyordu (2026-12-31). Hesap aynı işlevle yapılır (specs.ts derive,
// belirlenimci matematik), sayılar bit bit aynıdır. Geliştirme sunucusunda tablo boş kalır: veri değişince anında görünür.

import type { Plugin } from 'vite';

const FILE = '/src/sim/aircraft/derived.ts';
const EMPTY = 'export const DERIVED: Record<string, readonly number[]> = {};';

export function derivedSpecs(): Plugin {
  return {
    name: 'warsim-turetim',
    apply: 'build',
    enforce: 'pre',
    async transform(code, id) {
      if (!id.replace(/\\/g, '/').split('?')[0].endsWith(FILE)) return null;
      if (!code.includes(EMPTY)) this.error(`${FILE}: boş tablo satırı bulunamadı`);
      const [{ SPEC_LIST }, { packDerived }] = await Promise.all([import('../../src/sim/aircraft/specs'), import('../../src/sim/aircraft/derived')]);
      const rows = Object.fromEntries(SPEC_LIST.map((s) => [s.id, packDerived(s)]));
      return { code: code.replace(EMPTY, `export const DERIVED: Record<string, readonly number[]> = ${JSON.stringify(rows)};`), map: null };
    },
  };
}
