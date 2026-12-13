// Bitki gölgesi (2026-12-02, kullanıcı: "gölgeler yok"): çöl bitkileri ve yapraklı ağaçlar güneş gölgesi düşürür (yalnız Yüksek
// kalitede ve Ayarlar → Güneş gölgesi açıkken; shadows.ts). Tam modeller gölge geçişinde de çizilse milyonlarca üçgen ederdi:
// gölgeyi her bitkinin sade kopyası (vekil) düşürür. Vekil ana görüntüde renk ve derinlik yazmaz ve yalnız gölge haritasının yeniden
// çizildiği karelerde görünür (en çok saniyede bir; gameRenderer.ts setShadowDraw). Kaç metreye kadar gölge düşeceği kamera
// uzaklığıyla ve Ayarlar → Bitki uzaklığı ile büyür (plantShadow.radius).
import * as THREE from 'three';

/** Gölge düşüren bitkilerin kameraya en çok uzaklığı (m; 0: kapalı). gameRenderer.ts her kare yazar. */
export const plantShadow = { radius: 0 };

/** Vekillerin malzemesi (yükleme ekranında önceden derlenir). */
export const plantShadowMaterial = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });
const MAT = plantShadowMaterial;
const CAP = 4096;

export class ShadowProxies {
  readonly group = new THREE.Group();
  private readonly meshes = new Map<string, THREE.InstancedMesh>();
  private readonly counts = new Map<string, number>();

  constructor() {
    this.group.name = 'bitkiGolge';
    this.group.visible = false;
  }

  add(kind: string, geo: THREE.BufferGeometry): void {
    const m = new THREE.InstancedMesh(geo, MAT, CAP);
    m.count = 0;
    m.frustumCulled = false;
    m.castShadow = true;
    m.receiveShadow = false;
    this.meshes.set(kind, m);
    this.group.add(m);
  }

  begin(): void {
    this.counts.clear();
  }

  put(kind: string, matrix: THREE.Matrix4): void {
    const m = this.meshes.get(kind);
    if (!m) return;
    const c = this.counts.get(kind) ?? 0;
    if (c >= CAP) return;
    m.setMatrixAt(c, matrix);
    this.counts.set(kind, c + 1);
  }

  end(): void {
    for (const [k, m] of this.meshes) {
      m.count = this.counts.get(k) ?? 0;
      m.instanceMatrix.needsUpdate = true;
    }
  }

  dispose(): void {
    for (const m of this.meshes.values()) m.dispose();
  }
}
