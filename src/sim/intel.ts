// Takım istihbaratı: radar ve gözcülerden gelen düşman temasları.
//
// Gözcü (ve kolun kendi gözü) konumu doğru bildirir. Radar konumu sisteminin isabetiyle saptırır (radar.ts `measure`); yükseklik
// ölçemeyen radarın teması son bilinen yüksekliği taşır, hiç bilinmiyorsa varsayılanı (`ASSUMED_HEIGHT`). Temasın radar izi sistemin
// tarama süresine göre taze sayılır (`radarTtl`): dakikada bir dönen SCR-270'in teması da taramalar arasında düşmez.

import { Vector3 } from 'three';
import type { Aircraft } from './aircraft/aircraft';
import type { RadarFix } from './structures/radar';

export type ContactSource = 'radar' | 'visual';

export interface Contact {
  id: number;
  pos: Vector3;
  vel: Vector3;
  firstSeen: number;
  lastSeen: number;
  lastRadar: number;
  lastVisual: number;
  specId: string;
  /** Konumun yatay hatası (1σ, m): gözcüde 0. */
  err: number;
  /** Yükseklik ölçülmüş mü (gözcü ya da yükseklik ölçen radar). */
  hKnown: boolean;
  /** Yüksekliğin son ölçüldüğü an. */
  hTime: number;
  /** Radar izinin tazelik süresi (sn). */
  radarTtl: number;
}

/** Bu süreden eski temas düşer (s); radar izi daha uzun sürebilir (`radarTtl`). */
export const CONTACT_TTL = 14;
/** Yükseklik ölçülemeyen ve hiç bilinmeyen temasın varsayılan yüksekliği (m): tipik bombardıman irtifası. */
export const ASSUMED_HEIGHT = 4500;
/** Ölçülen yükseklik bu kadar süre geçerli sayılır (sn). */
const HEIGHT_MEMORY = 120;

export class TeamIntel {
  readonly contacts = new Map<number, Contact>();

  report(ac: Aircraft, source: ContactSource, time: number, fix?: RadarFix): void {
    let c = this.contacts.get(ac.id);
    if (!c) {
      c = {
        id: ac.id, pos: new Vector3(), vel: new Vector3(), firstSeen: time, lastSeen: time,
        lastRadar: -1e9, lastVisual: -1e9, specId: ac.spec.id, err: Infinity, hKnown: false, hTime: -1e9, radarTtl: 0,
      };
      this.contacts.set(ac.id, c);
    }
    if (source === 'radar' && fix) {
      c.lastRadar = time;
      c.radarTtl = Math.max(fix.ttl, time - c.lastSeen < c.radarTtl ? c.radarTtl : 0);
      // Daha isabetli taze bir konum varsa (gözcü ya da daha iyi radar) onu bozmaz
      if (time - c.lastSeen < 4 && c.err < fix.err * 0.7) return;
      const prevY = c.pos.y + c.vel.y * Math.min(time - c.lastSeen, 60);
      c.pos.copy(fix.pos);
      if (fix.hKnown) c.hTime = time;
      else c.pos.y = time - c.hTime < HEIGHT_MEMORY ? prevY : ASSUMED_HEIGHT;
      c.hKnown = time - c.hTime < HEIGHT_MEMORY;
      c.err = fix.err;
    } else {
      c.pos.copy(ac.pos);
      c.err = 0;
      c.hKnown = true;
      c.hTime = time;
      if (source === 'radar') c.lastRadar = time;
      else c.lastVisual = time;
    }
    // Hız izden kestirilir (plot masası): gerçek hız
    ac.velocity(c.vel);
    if (!c.hKnown) c.vel.y = 0;
    c.lastSeen = time;
  }

  /** Radar izi taze mi. */
  radarFresh(c: Contact, time: number): boolean {
    return time - c.lastRadar <= Math.max(c.radarTtl, 8);
  }

  /** Son bilinen konumdan tahmini şimdiki konum. */
  estimate(c: Contact, time: number, out: Vector3): Vector3 {
    return out.copy(c.pos).addScaledVector(c.vel, Math.min(time - c.lastSeen, Math.max(30, c.radarTtl)));
  }

  prune(time: number, alive: (id: number) => boolean): void {
    for (const [id, c] of this.contacts) {
      if (time - c.lastSeen > Math.max(CONTACT_TTL, c.radarTtl) || !alive(id)) this.contacts.delete(id);
    }
  }
}
