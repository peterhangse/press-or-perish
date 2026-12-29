// Klossfigurerna. Samma data som Unreal läser (data/figures.json).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const NACKE = 8.6;
export class Figur extends THREE.Group {
  constructor(data, id) {
    super(); const u = data.unit, D = data.figures[id]; this.moods = data.moods; this.m = { ...data.moods.neutral }; this.mal = data.moods.neutral; this.t = Math.random() * 9; this.blink = 2; this.prat = 0;
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .78 });
    const geo = (b, ox, oy, oz) => { const g = new RoundedBoxGeometry(b.w * u, b.h * u, b.d * u, 2, Math.min(b.w, b.h, b.d) * u * .16); const c = new THREE.Color(b.c), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.deleteAttribute('uv'); if (b.rot) g.rotateZ(-b.rot * Math.PI / 180); g.translate((b.x - ox) * u, (oy - b.y) * u, (b.z - oz) * u); return g; };
    const mesh = (bs, ox, oy, oz, parent) => { const m = new THREE.Mesh(mergeGeometries(bs.map(b => geo(b, ox, oy, oz))), mat); m.castShadow = m.receiveShadow = true; m.position.set((ox - 7.5) * u, 0, oz * u); parent.add(m); return m; };
    const part = (...p) => D.filter(b => p.includes(b.part));
    this.bal = new THREE.Group(); this.add(this.bal);                                   // lutar från höften
    mesh(part('body', 'armL', 'armR', 'neck'), 7.5, 18, 0, this.bal);
    this.huvud = new THREE.Group(); this.huvud.position.y = (18 - NACKE) * u; this.bal.add(this.huvud); mesh(part('head'), 7.5, NACKE, 0, this.huvud);
    const sep = (b, dz = 0) => { const m = mesh([{ ...b, rot: 0 }], b.x, b.y, b.z + dz, this.huvud); m.position.y = (NACKE - b.y) * u; m.userData = { x: m.position.x, y: m.position.y, rot: -b.rot * Math.PI / 180 }; m.castShadow = false; return m; };
    this.bryn = [part('browL')[0], part('browR')[0]].map(b => b && sep(b)); this.mun = sep(part('mouth')[0]); part('eye').forEach(b => sep(b)); this.pup = part('pupil').map(b => sep(b));
    const hud = part('head').slice().sort((a, b) => b.w * b.h - a.w * a.h)[0].c; this.lock = part('eye').map(e => { const m = sep({ ...e, w: e.w + .1, h: e.h * 1.1, z: e.z + .3, d: .2, c: hud, rot: 0 }); m.userData.h = e.h * u * 1.1; return m; });
    // Trousers down to the floor, for those who stand outdoors. Behind a table they are never seen.
    const kropp = part('body').slice().sort((a, b) => b.w * b.h - a.w * a.h)[0], ben = new THREE.Mesh(new RoundedBoxGeometry(kropp.w * u * .86, .78, kropp.d * u * .8, 2, .02), new THREE.MeshStandardMaterial({ color: new THREE.Color(kropp.c).multiplyScalar(.32), roughness: .9 })); ben.position.set((kropp.x - 7.5) * u, -.37, kropp.z * u - .01); ben.castShadow = ben.receiveShadow = true; this.add(ben);
    this.arm = new THREE.Group(); this.add(this.arm); this.hand = ['L', 'R'].map((s, i) => { const g = new THREE.Group(), bs = D.filter(b => (b.part === 'fore' || b.part === 'hand') && (i ? b.x > 7.5 : b.x < 7.5)); mesh(bs, 7.5, 18, 0, g); this.arm.add(g); return g; });
  }
  uttryck(n) { this.mal = this.moods[n] || this.moods.neutral; }
  uppdatera(dt, kam) {
    const k = 1 - Math.exp(-dt * 4.5), m = this.m, r = Math.PI / 180, u = .05; for (const n in m) m[n] += (this.mal[n] - m[n]) * k; this.t += dt * m.speed; const t = this.t;
    this.bal.rotation.set((m.lean + Math.sin(t * 1.1) * .7) * r, 0, Math.sin(t * .7) * .5 * m.sway * r); this.bal.scale.y = 1 + Math.sin(t * 1.6) * .004;
    this.huvud.rotation.set((m.pitch + Math.sin(t * 1.3) * m.sway + this.prat * 3 * Math.sin(t * 7)) * r - this.bal.rotation.x * .8, (m.yaw + Math.sin(t * .53) * 2 * m.sway) * r, Math.sin(t * .8) * 1.1 * m.sway * r);
    this.bryn.forEach((b, i) => { if (!b) return; b.rotation.z = b.userData.rot + (i ? 1 : -1) * m.brow * r; b.position.y = b.userData.y + (m.lift + this.prat * .25) * u; });
    if ((this.blink -= dt) < -.13) this.blink = 1.4 + Math.random() * 3.6 / Math.max(.7, m.speed); const l = this.blink < 0 ? 1 : m.lid; this.lock.forEach(e => { e.scale.y = Math.max(.02, l); e.position.y = e.userData.y + e.userData.h * (1 - l) / 2; e.visible = l > .03; });
    const gz = m.gaze * (Math.sin(t * .6) > -.2 ? 1 : 0) + Math.sin(t * .37) * .08; this.pup.forEach(p => p.position.x = p.userData.x + gz * u * .9);
    this.mun.scale.set(m.mouthW * (1 - this.prat * .18), m.mouthH * (1 + this.prat * 3.4), 1); this.mun.position.y = this.mun.userData.y - this.prat * .35 * u;
    this.hand.forEach((h, i) => { h.position.y = Math.max(0, Math.sin(t * 1.9 + i * 2.4)) * this.prat * .02; h.rotation.y = Math.sin(t * 1.2 + i * 3) * .02 * m.sway; h.position.x = m.speed > 2 ? Math.sin(t * 5 + i) * .0025 : 0; });
  }
}
