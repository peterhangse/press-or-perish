/**
 * RUMMET — the 3D world behind the web game.
 * The web game's own modules in /js run the whole flow and call the exported functions here.
 * In 2D they get js/rum.js instead, where the same functions do nothing. The import map in 3d/index.html makes the swap.
 * If WebGL is missing or a file fails, everything here does nothing and the game looks as it does on the web.
 */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { Figur } from './figur.js';
import * as Ljud from '../../js/engine/audio-manager.js';
import * as SFX from '../../js/engine/sfx-engine.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export const aktiv = true;

const V = a => new THREE.Vector3(a[0], a[2], -a[1]);               // layout.json has z up, three.js has y up
const lugn = matchMedia('(prefers-reduced-motion:reduce)').matches, liten = Math.min(innerWidth, innerHeight) < 560, vanta = s => new Promise(r => setTimeout(r, s * 1000));
const staende = () => innerHeight > innerWidth, rot = document.documentElement, pek = rot.classList.contains('pek'); // pek = a large screen, see large.css
let pa = false, r, scen, kam, komp, bloom, ton, L, F, BOSS, INFO, stadId = 'smastad', chefer;
const tex = {}, mats = {}, modell = {}, rum = {}, figurer = {}; let PLATS = {}, nu = null, tid = 'morgon', person = null, damm, regn, bas = {}, hog = [];

/** Fills the whole window on top of the 3D picture. Upright phones get a layout of their own (class "staende"). */
export function skala() {
  const w = innerWidth, h = innerHeight, upp = h > w, s = upp && pek ? Math.min(w / 420, h / 746) : upp ? Math.min(w / 250, h / 440) : h < 560 ? h / 330 : Math.min(h / 420, w / 640);
  rot.classList.toggle('lag', !upp && h < 560); rot.classList.toggle('staende', upp); rot.style.setProperty('--canvas-w', w / s + 'px'); rot.style.setProperty('--canvas-h', h / s - 34 + 'px');
  document.getElementById('game-wrapper').style.transform = `translate(-50%, -50%) scale(${s})`;
}

// ---------- Loading ----------
const J = f => fetch('3d/data/' + f).then(x => { if (!x.ok) throw new Error(f); return x.json(); });
export const klar = (async () => {
  const roster = await J('roster.json').catch(() => ({})); Ljud.satRoster(roster); INFO = await J('3d.json'); BOSS = await fetch('data/boss-dialogue.json').then(x => x.json());
  try { await bygg(); pa = true; rot.classList.add('i3d'); } catch (e) { console.warn('3D is off:', e); rot.classList.add('utan3d'); }
})().catch(e => { console.warn(e); rot.classList.add('utan3d'); });

async function bygg() {
  const duk = document.getElementById('bild'); r = new THREE.WebGLRenderer({ canvas: duk, antialias: !liten, powerPreference: 'high-performance' });
  r.shadowMap.enabled = true; r.shadowMap.autoUpdate = false; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.12;
  scen = new THREE.Scene(); kam = new THREE.PerspectiveCamera(50, 1, .03, 60); scen.add(kam);
  ton = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: { value: 0 }, m: { value: 1 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'uniform sampler2D tDiffuse;uniform float t,m;varying vec2 v;float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}void main(){vec3 c=texture2D(tDiffuse,v).rgb;float g=dot(c,vec3(.3,.59,.11));c=mix(vec3(g),c,.88);c*=mix(vec3(.93,.98,1.06),vec3(1.05,1.,.93),smoothstep(0.,.6,g));vec2 d=v-.5;c*=1.-dot(d,d)*.85;c+=(h(v*917.+t)-.5)*.028;gl_FragColor=vec4(c*m,1.);}' });
  komp = new EffectComposer(r); komp.addPass(new RenderPass(scen, kam)); bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .16, .5, 1.6); komp.addPass(bloom); komp.addPass(new OutputPass()); komp.addPass(ton);
  const TL = new THREE.TextureLoader(), stapel = document.getElementById('start-laddar'); let k = 0, tot = 1; const steg = () => { if (stapel) stapel.style.setProperty('--k', ++k / tot); };
  const bild = (f, srgb) => TL.loadAsync(f).then(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; steg(); return t; });
  let M, pl; [L, F, M, pl] = await Promise.all([J('layout.json'), J('figures.json'), J('materials.json'), J('platser.json')]); chefer = L.chefer; PLATS = pl.story;
  for (const [n, p] of Object.entries(pl.platser)) { L.rum[n] = { ...p, delar: null }; L.ljus[n] = p.ljus; L.omgivning[n] = { morgon: p.omgivning }; }
  const ytor = [...new Set(Object.values(M).map(m => m.tex).filter(Boolean))]; tot = ytor.length * 2 + 5;
  const allt = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('3d/allt2.glb').then(g => { for (let i = 0; i < 5; i++) steg(); return g.scene; });
  await Promise.all(ytor.flatMap(n => [bild(`3d/texturer/${n}_farg.jpg`, true).then(t => { tex[n] = t; }), bild(`3d/texturer/${n}_normal.jpg`).then(t => { tex[n + '_n'] = t; })]));
  for (const [n, m] of Object.entries(M)) {
    const o = { color: m.farg, roughness: m.rough, metalness: m.metal * .75, map: m.tex && tex[m.tex], normalMap: m.tex && tex[m.tex + '_n'], normalScale: new THREE.Vector2(.7, .7) };
    mats[n] = m.glod ? new THREE.MeshBasicMaterial({ color: new THREE.Color(m.farg).multiplyScalar(m.glod * .32), fog: false }) : new THREE.MeshStandardMaterial(m.genomskin ? { ...o, transparent: true, opacity: m.genomskin, depthWrite: false } : o); mats[n].name = n;
  }
  mats.siluett = new THREE.MeshBasicMaterial({ color: '#1a202b' }); for (const n of ['tapet', 'tra_morkt', 'golv', 'linoleum']) bas[n] = { c: mats[n].color.clone(), map: mats[n].map, nm: mats[n].normalMap };
  const g = await allt; for (const n of [...new Set(Object.values(L.rum).flatMap(x => (x.delar || []).map(d => d.modell)))]) { const q = modell[n] = new THREE.Group(), o = g.getObjectByName(n); q.add(o); kla(o, !/^(rum_|stad)/.test(n)); }
  utanVisare(modell.vaggklocka); new MutationObserver(stallKlockan).observe(document.getElementById('clock-time'), { childList: true, characterData: true, subtree: true });
  vader(); addEventListener('resize', storlek); storlek(); addEventListener('pointermove', e => { mus.x = e.clientX / innerWidth * 2 - 1; mus.y = e.clientY / innerHeight * 2 - 1; });
  await Promise.all(['26px "Special Elite"', '26px "Courier Prime"', '26px "Bebas Neue"', '26px "Reenie Beanie"'].map(f => document.fonts.load(f).catch(() => 0)));
  gaTill('redaktion'); satt(chefer.smastad); person.uttryck('guarded'); kamera(L.rum.redaktion.kamera.titel, 0); skift(staende() ? 0 : -.2, 0, true); requestAnimationFrame(ruta);
}
function storlek() { const w = innerWidth, h = innerHeight; r.setPixelRatio(Math.min(devicePixelRatio, liten ? 1.6 : 1.5)); r.setSize(w, h, false); komp.setPixelRatio(r.getPixelRatio()); komp.setSize(w, h); kam.aspect = w / h; const b = 46; kam.fov = w >= h ? b : Math.min(84, 2 * Math.atan(Math.tan(b * Math.PI / 360) * Math.max(1, 1.12 / kam.aspect)) * 180 / Math.PI); if (blad.length) { placera(); if (vidBordet) kamera(bordsvy(), 0); } }

// ---------- Rooms ----------
/** Our materials and shadow settings on a loaded model */
function kla(o, skugga) { o.traverse(d => { if (!d.isMesh) return; d.material = mats[d.material.name] || d.material; const n = d.material.name, gl = /^glas/.test(n), lj = /^ljus/.test(n); d.castShadow = skugga && !gl && !lj; d.receiveShadow = !lj; }); }
/** Everything that stands still becomes one mesh per material: far fewer draw calls on a phone */
function slaIhop(delar) {
  const hopar = new Map(), ut = new THREE.Group(); delar.updateMatrixWorld(true);
  delar.traverse(d => {
    if (!d.isMesh) return; const g0 = d.geometry, g = new THREE.BufferGeometry(); for (const [n, k] of [['position', 3], ['normal', 3], ['uv', 2]]) { const a = g0.attributes[n], b = new Float32Array(g0.attributes.position.count * k); if (a) for (let i = 0; i < a.count; i++) { b[i * k] = a.getX(i); b[i * k + 1] = a.getY(i); if (k === 3) b[i * k + 2] = a.getZ(i); } g.setAttribute(n, new THREE.BufferAttribute(b, k)); }
    const N = g0.attributes.position.count; g.setIndex(g0.index ? [...g0.index.array] : [...Array(N).keys()]); g.applyMatrix4(d.matrixWorld); const nyckel = d.material.name + (d.castShadow ? '1' : '0') + (d.receiveShadow ? '1' : '0'); if (!hopar.has(nyckel)) hopar.set(nyckel, { m: d.material, c: d.castShadow, r: d.receiveShadow, g: [] }); hopar.get(nyckel).g.push(g);
  });
  for (const h of hopar.values()) { const m = new THREE.Mesh(h.g.length > 1 ? mergeGeometries(h.g) : h.g[0], h.m); m.castShadow = h.c; m.receiveShadow = h.r; m.matrixAutoUpdate = false; ut.add(m); } return ut;
}
/** The interview places are fetched one at a time, when a paper that leads there is opened */
const hamtning = {}; let laddare;
function hamtaPlats(n) { if (!L.rum[n] || L.rum[n].delar) return Promise.resolve(); return hamtning[n] ||= (laddare ||= new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)).loadAsync(`3d/platser/${n}.glb`).then(g => { kla(g.scene, true); modell['plats_' + n] = g.scene; L.rum[n].delar = [{ modell: 'plats_' + n, x: 0, y: 0, z: 0, rot: 0, skala: 1 }]; }).catch(e => { console.warn('Place missing:', n, e); delete hamtning[n]; }); }
const platsFor = s => PLATS[stadId]?.[s.id] || 'kafe';
const himlar = {}; function himmel([a, b]) { return himlar[a + b] ||= (() => { const c = document.createElement('canvas'); c.width = 4; c.height = 256; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, a); g.addColorStop(.55, b); g.addColorStop(1, b); x.fillStyle = g; x.fillRect(0, 0, 4, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })(); }
function byggRum(n) {
  const d = L.rum[n], g = new THREE.Group(), still = new THREE.Group(); g.visible = false; let ut = d.utsikt;
  for (const p of d.delar) { const o = modell[p.modell].clone(); o.position.copy(V([p.x, p.y, p.z])); o.rotation.y = p.rot * Math.PI / 180; o.scale.setScalar(p.skala); still.add(o); if (p.modell === 'vaggklocka') g.add(visare(o)); if (p.modell === 'stad') ut = [p.x, p.y, p.z]; }
  g.add(slaIhop(still)); if (ut) { g.userData.stad = utsikt(V(ut)); g.add(g.userData.stad); }
  g.userData.ljus = L.ljus[n].map(l => { let a; const c = new THREE.Color(l.farg);
    if (l.typ === 'punkt') a = new THREE.PointLight(c, l.lumen / 95, l.radie * 1.6, 1.7);
    else if (l.typ === 'sol') { a = new THREE.DirectionalLight(c, l.lumen); a.target.position.copy(V(l.mot)); g.add(a.target); Object.assign(a.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, far: 18 }); }
    else { a = new THREE.SpotLight(c, l.typ === 'spot' ? l.lumen / 95 : l.lumen / 62, l.typ === 'spot' ? 4 : 12, (l.vinkel || 56) * Math.PI / 180, .9, 1.55); a.target.position.copy(V(l.mot)); g.add(a.target); }
    a.position.copy(V([l.x, l.y, l.z])); if (l.skugga || (l.typ === 'yta' && !liten)) { a.castShadow = true; a.shadow.mapSize.setScalar(l.typ === 'punkt' ? 512 : 1024); a.shadow.bias = -.0012; a.shadow.normalBias = .018; a.shadow.radius = 5; a.shadow.camera.near = .06; } g.add(a); return { a, tid: l.tid }; });
  g.userData.hemi = new THREE.HemisphereLight('#fff', '#fff', 1); g.add(g.userData.hemi); scen.add(g); rum[n] = g;
}
/** Hands for the wall clock. They sit on the axle and show the same time as the bar on top. */
const urverk = [];
function visare(klocka) {
  const g = new THREE.Group(); g.position.copy(klocka.position); g.rotation.copy(klocka.rotation);
  const hand = (l, b, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(b, l, .003).translate(0, l * .5 - .018, 0), mats.svart); m.position.z = z; g.add(m); return m; };
  urverk.push({ tim: hand(.09, .012, .032), min: hand(.13, .008, .036) }); stallKlockan(); return g;
}
function stallKlockan() {
  const [t, m] = (document.getElementById('clock-time')?.textContent || '08:00').split(':').map(Number);
  for (const u of urverk) { u.min.rotation.z = -m / 60 * Math.PI * 2; u.tim.rotation.z = -(t % 12 + m / 60) / 12 * Math.PI * 2; }
}
/** The clock model came with two loose hands beside the axle. Only the twelve marks are kept. */
function utanVisare(o) {
  o.updateMatrixWorld(true); const p = new THREE.Vector3(), c = new THREE.Vector3();
  o.traverse(d => { if (!d.isMesh || d.material.name !== 'svart') return; const a = d.geometry.attributes.position, i = d.geometry.index, kvar = [];
    for (let k = 0; k < i.count; k += 3) { c.set(0, 0, 0); for (let n = 0; n < 3; n++) c.add(p.fromBufferAttribute(a, i.getX(k + n)).applyMatrix4(d.matrixWorld)); c.divideScalar(3); const v = Math.round(Math.atan2(c.x, c.y) / (Math.PI / 6)) * Math.PI / 6; if (Math.hypot(c.x - .125 * Math.sin(v), c.y - .125 * Math.cos(v)) < .016) kvar.push(i.getX(k), i.getX(k + 1), i.getX(k + 2)); }
    d.geometry = d.geometry.clone(); d.geometry.setIndex(kvar); });
}
/** What each town puts outside the window: chimneys in Industristad, cranes and masts in Kuststad */
function utsikt(p) {
  const g = new THREE.Group(); g.position.copy(p); const lada = (st, w, h, d, x, y, z, rz = 0) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mats.siluett); m.position.set(x, y, z); m.rotation.z = rz; m.userData.stad = st; g.add(m); return m; };
  for (const [x, h] of [[-3.4, 9.5], [-1.6, 8.2], [1.4, 10], [3.6, 7.6]]) { lada('industristad', .75, h, .6, x, h / 2, 1.5); lada('industristad', .95, .3, .8, x, h - .5, 1.5); } lada('industristad', 7.5, 3.6, 1, 0, 1.8, 1.2);
  for (const x of [-3.2, 1.8]) { lada('kuststad', .35, 9, .3, x, 4.5, 1.5); lada('kuststad', 5.4, .3, .3, x + 1, 8.4, 1.5); lada('kuststad', .06, 2.6, .06, x + 3.1, 7.1, 1.5); lada('kuststad', 3, .1, .1, x + .3, 9, 1.5, -.28); } for (const x of [-5.4, -.6, 4.6]) { lada('kuststad', .1, 5.6, .1, x, 2.8, 1.8); lada('kuststad', 1.4, .08, .08, x, 4.1, 1.8); }
  return g;
}
export function stad(id) {
  if (!id || !L) { if (id) stadId = id; return; } stadId = id; const f = { industristad: { tapet: ['#8c9290', 'puts'], tra_morkt: ['#9a9a9c'], golv: ['#8c8a88'], linoleum: ['#a8acb0'] }, kuststad: { tapet: ['#8fa6a4', 'plank'], tra_morkt: ['#c6b49a'], golv: ['#b4b8b4'], linoleum: ['#a4b8b8'] } }[id] || {};
  for (const [n, b] of Object.entries(bas)) { const m = mats[n], [c, y] = f[n] || []; m.color.copy(c ? new THREE.Color(c) : b.c); m.map = y ? tex[y] : b.map; m.normalMap = y ? tex[y + '_n'] : b.nm; }
  for (const g of Object.values(rum)) utsiktFor(g);
}
const utsiktFor = g => g.userData.stad?.children.forEach(m => { m.visible = m.userData.stad === stadId; });
/** Midday weather outdoors, so that two stories at the same place do not look the same. The story's id decides which. */
const DAG = {
  sol: { himmel: ['#8ea3b8', '#d9cdb4'], omgivning: ['#b8c4d0', '#7a6a40', 1.05], dimma: ['#c4c6be', 12, 60], sol: ['#ffdcaa', 2.5], lampa: .35, regn: false, ljud: 'vind' },
  gratt: { himmel: ['#7c8996', '#b9c0c2'], omgivning: ['#aebccb', '#66645e', 1.15], dimma: ['#a9b2b8', 9, 50], sol: ['#dfe6ee', 1.3], lampa: .4, regn: false, ljud: 'vind' },
  regn: { himmel: ['#566372', '#8d99a2'], omgivning: ['#a2b0c0', '#66646a', 1.45], dimma: ['#85929e', 7, 40], sol: ['#d0dcea', .9], lampa: .6, regn: -.4, ljud: 'regn' },
  dimma: { himmel: ['#a4adb0', '#c0c4c0'], omgivning: ['#c0c8cc', '#706e68', 1.1], dimma: ['#b4bab8', 3.5, 19], sol: ['#fff0d8', .8], lampa: .7, regn: false, ljud: 'vind' },
};
const UTE = { gard: ['sol', 'gratt', 'regn', 'dimma'], hamn: ['gratt', 'dimma', 'regn', 'sol'], gata: ['regn', 'gratt', 'dimma'] };
const dagsvader = (n, id) => UTE[n] && DAG[UTE[n][[...id].reduce((a, c) => a + c.charCodeAt(0), 0) % UTE[n].length]];
function gaTill(n, t = 'morgon', v = null) {
  if (nu) rum[nu].visible = false; nu = n; tid = t; if (!rum[n]) byggRum(n); const g = rum[n]; g.visible = true; utsiktFor(g); for (const l of g.userData.ljus) { l.a.visible = !l.tid || l.tid === t; l.styrka ??= l.a.intensity; l.a.intensity = l.styrka * (v && !l.a.isDirectionalLight ? v.lampa : 1); if (v && l.a.isDirectionalLight) { l.a.color.set(v.sol[0]); l.a.intensity = v.sol[1]; } }
  const o = v?.omgivning || L.omgivning[n][t] || L.omgivning[n].morgon, kall = { industristad: '#8e98a8', kuststad: '#8cb0b4' }[stadId], c = new THREE.Color(o[0]); if (kall) c.lerp(new THREE.Color(kall), t === 'kvall' ? .15 : .6);
  g.userData.hemi.color.copy(c); g.userData.hemi.groundColor.set(o[1]); g.userData.hemi.intensity = o[2] * 2.1; const R = v ? { ...v, ljud: n === 'hamn' && v.ljud === 'vind' ? 'hav' : v.ljud } : L.rum[n], dis = R.dimma; scen.background = R.himmel ? himmel(R.himmel) : c.clone().multiplyScalar(t === 'kvall' ? .16 : .75); scen.fog = dis ? new THREE.Fog(new THREE.Color(dis[0]).lerp(new THREE.Color(kall || dis[0]), .25), dis[1], dis[2]) : null; regn.visible = R.regn !== false; regn.position.z = typeof R.regn === 'number' ? R.regn : n === 'kafe' ? -4 : -5; Ljud.rumsljud(R.ljud); hog.forEach(m => m.removeFromParent()); hog = []; r.shadowMap.needsUpdate = true;
}
function satt(id, n = nu) { if (person) person.removeFromParent(); person = null; if (!id || !F.figures[id]) return null; person = figurer[id] ||= new Figur(F, id); person.visible = true; const p = L.rum[n].person; person.position.copy(V([p.x, p.y, p.z])); rum[n].add(person); person.uttryck('neutral'); r.shadowMap.needsUpdate = true; return person; }
function vader() {
  const N = 900, a = new Float32Array(N * 6), f = new Float32Array(N * 2); for (let i = 0; i < N; i++) { const x = Math.random() * 9 - 5.5, y = Math.random() * 5, z = -Math.random() * 5, h = .1 + Math.random() * .16; a.set([x, y, z, x + .012, y + h, z], i * 6); f[i * 2] = f[i * 2 + 1] = Math.random() * 5; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); g.setAttribute('f', new THREE.BufferAttribute(f, 1));
  regn = new THREE.LineSegments(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 } }, vertexShader: 'attribute float f;uniform float t;void main(){vec3 p=position;p.y=mod(p.y-t*6.5-f,5.);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}', fragmentShader: 'void main(){gl_FragColor=vec4(.75,.82,.95,.3);}' })); regn.frustumCulled = false; scen.add(regn);
  const n = 160, q = new Float32Array(n * 3); for (let i = 0; i < n; i++) q.set([Math.random() * 3 - 1.5, .7 + Math.random() * 1.6, -Math.random() * 2.6], i * 3); const h = new THREE.BufferGeometry(); h.setAttribute('position', new THREE.BufferAttribute(q, 3)); damm = new THREE.Points(h, new THREE.PointsMaterial({ color: '#ffdca8', size: .0065, transparent: true, opacity: .42, depthWrite: false })); scen.add(damm);
}

// ---------- Camera ----------
const K = { p: new THREE.Vector3(), m: new THREE.Vector3(), a: null, s: [0, 0], S: [0, 0], ljus: 1, LJUS: 1 }, mus = { x: 0, y: 0, sx: 0, sy: 0 };
function kamera([p, m], s = 1.4) { const P = V(p), M = V(m); if (!s || lugn) { K.p.copy(P); K.m.copy(M); K.a = null; return; } K.a = { p0: K.p.clone(), m0: K.m.clone(), P, M, t: 0, s }; }
/** Moves the picture sideways and up so that the person is not behind the text */
function skift(x, y, direkt) { K.S = [x, y]; if (direkt) K.s = [x, y]; }
const dampa = v => { K.LJUS = v; };

// ---------- The desk ----------
let blad = [], over = null, vidBordet = false, bordsduk = null; const stral = new THREE.Raycaster(), pp = new THREE.Vector2(), B0 = .23, H0 = .2;
function radbryt(c, t, w) { const u = []; let rad = ''; for (const o of t.split(' ')) { if (c.measureText(rad + ' ' + o).width > w && rad) { u.push(rad); rad = o; } else rad = rad ? rad + ' ' + o : o; } if (rad) u.push(rad); return u; }
function ritaLapp(s, i) {
  const c = document.createElement('canvas'), W = c.width = 736, H = c.height = 640, x = c.getContext('2d'), typ = s.source_type, fro = [...s.id].reduce((a, b) => a + b.charCodeAt(0), i * 31), grund = { smastad: ['#e6dcc0', '#d9d0b4', '#ebe5c8'], industristad: ['#d6d3cc', '#cbcac8', '#dddccf'], kuststad: ['#dedbd0', '#d0d2ca', '#e2e2d2'] }[stadId][{ letter: 0, document: 1, street: 2 }[typ] ?? 0];
  x.fillStyle = grund; x.fillRect(0, 0, W, H); x.globalAlpha = .35; x.globalCompositeOperation = 'multiply'; x.drawImage(tex.papper.image, (fro * 37) % 200, (fro * 53) % 200, 512, 445, 0, 0, W, H); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over';
  let v = 46, y = 0;
  if (typ === 'street') { x.strokeStyle = '#8fa6b8aa'; x.lineWidth = 2; for (let q = 108; q < H; q += 58) { x.beginPath(); x.moveTo(0, q); x.lineTo(W, q); x.stroke(); } x.strokeStyle = '#b8585888'; x.beginPath(); x.moveTo(72, 0); x.lineTo(72, H); x.stroke(); x.fillStyle = '#1a1208'; for (let q = 28; q < W; q += 52) { x.beginPath(); x.arc(q, 22, 10, 0, 7); x.fill(); } v = 90; }
  if (typ === 'document') { x.strokeStyle = '#3a3020'; x.lineWidth = 4; x.strokeRect(24, 24, W - 48, H - 48); }
  const m = { letter: ['LETTER', '#8a6a2a'], document: ['DOCUMENT', '#4a6a3a'], street: ['STREET TIP', '#5a3a6a'] }[typ] || ['TIP', '#5a4a2a']; x.font = '40px "Bebas Neue"'; x.letterSpacing = '3px'; const mw = x.measureText(m[0]).width + 30; x.fillStyle = m[1]; x.fillRect(v, 50, mw, 48); x.fillStyle = '#efe6d0'; x.textBaseline = 'middle'; x.fillText(m[0], v + 16, 76); x.letterSpacing = '0px'; x.textBaseline = 'alphabetic'; y = 112;
  let px = 84, rader; x.fillStyle = '#1a1208'; do { px -= 4; x.font = `${px}px "Special Elite"`; rader = radbryt(x, s.title, W - v - 40); } while ((rader.length > 3 || rader.some(q => x.measureText(q).width > W - v - 30)) && px > 48); for (const q of rader) { y += px * 1.04; x.fillText(q, v, y); }
  x.font = 'bold 33px "Courier Prime"'; const vem = radbryt(x, `${s.npc_name || ''}, ${s.npc_title || ''}`, W - v - 44), kall = vem.slice(0, 2); if (vem.length > 2) kall[1] = kall[1].replace(/[,.]?$/, '…'); let ky = H - 36 - (kall.length - 1) * 36; const kant = ky - 44; x.fillStyle = '#4a3f2866'; x.fillRect(v, kant, W - v - 46, 3); x.fillStyle = '#2a2012'; for (const q of kall) { x.fillText(q, v, ky); ky += 36; }
  y += 26; x.fillStyle = '#4a3f28'; const lp = 38; x.font = `${lp}px "Courier Prime"`; const plats = Math.max(0, Math.floor((kant - 8 - y) / (lp * 1.16))), alla = radbryt(x, s.lead_text || '', W - v - 44), del = alla.slice(0, plats); if (del.length < alla.length && del.length) del[del.length - 1] = del.at(-1).replace(/[.,]?$/, '…'); for (const q of del) { y += lp * 1.16; x.fillText(q, v, y); }
  if (fro * 7 % 100 < 28) { x.strokeStyle = stadId === 'kuststad' ? '#6a8a9a44' : stadId === 'industristad' ? '#2a2a3044' : '#7a4a1a55'; x.lineWidth = 12; x.beginPath(); x.arc(W * (fro % 2 ? .92 : .1), H * .84, 92, 0, 7); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;
}
/** A pencil tick on a paper that has been read, so you remember which ones you have seen */
function bocka(b) { const t = b.material.map, c = t.image, x = c.getContext('2d'); x.strokeStyle = '#2244aacc'; x.lineWidth = 13; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.moveTo(622, 78); x.lineTo(646, 106); x.lineTo(694, 40); x.stroke(); t.needsUpdate = true; return true; }
function lappgeo() { const g = new THREE.PlaneGeometry(1, 1, 10, 8); g.rotateX(-Math.PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), h = Math.max(0, Math.abs(x) + Math.abs(z) - .72); p.setY(i, h * h * .09); } g.computeVertexNormals(); return g; }
let geo;
function placera() {
  const n = blad.length, st = staende(), kol = st ? (n <= 3 ? 1 : 2) : n <= 3 ? n : 4, rader = Math.ceil(n / kol), sk = st ? (n <= 3 ? .92 : .78) : 1, b = B0 * sk, h = H0 * sk, dx = b + .013, dy = h + .012, cy = st ? .66 : .6;
  blad.forEach((m, i) => { const rad = Math.floor(i / kol), k = i % kol - (Math.min(kol, n - rad * kol) - 1) / 2, d = m.userData; d.p = V([k * dx + (st ? 0 : -.02), cy + ((rader - 1) / 2 - rad) * dy, .7665 + i * .0007]); d.r = (((i * 37) % 11) / 10 - .5) * (st ? .05 : .09); m.scale.set(b, 1, h); if (!d.ut) m.position.copy(d.p); });
  blad.matt = { b: kol * dx, h: rader * dy, cy };
}
function bordsvy() { // the camera height that lets every note fill the free part of the screen
  const { b, h, cy } = blad.matt, w = innerWidth, H = innerHeight, topp = matt.hud, bott = matt.rad, fri = H - topp - bott - 12, hf = Math.tan(kam.fov * Math.PI / 360) * 2, D = Math.max(h * 1.1 / (hf * fri / H), b * 1.17 / (hf * kam.aspect)); const mitt = ((topp + fri / 2) / H - .5) * hf * D; return [[0, cy - D * .13 + mitt, .766 + D * .985], [0, cy + mitt, .766]];
}
const matt = { hud: 60, rad: 90 };
/** Lays the leads on the desk. The web game's cards stay in the page and become the sheets you read. */
export function bord(leads, day, bossNote, box) {
  if (!pa) return; stad(stadId); const g = box.querySelector('.desk-leads'), kort = [...g.children]; vidBordet = false; gaTill('redaktion'); if (pek) { pekbord(leads, day, bossNote, box, kort); return; } satt(chefer[stadId]); person.uttryck(box.dataset.und <= -5 ? 'hostile' : day === 0 ? 'open' : 'guarded'); kamera(uppvy(), 0); skift(0, 0, true); dampa(1);
  rensaBord(); geo ||= lappgeo(); leads.forEach((s, i) => { const t = ritaLapp(s, i), m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: t, color: '#c2baaa', roughness: .95, side: THREE.DoubleSide, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: .05 })); m.castShadow = m.receiveShadow = true; m.userData = { i, lyft: 0, ut: 0 }; rum.redaktion.add(m); blad.push(m); }); placera();
  // A bar for the reading view
  const rad = document.createElement('div'); rad.className = 'las-rad'; const kn = (t, l, f) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'btn-paper'; b.textContent = t; b.setAttribute('aria-label', l); b.onclick = f; rad.append(b); return b; }; const fore = kn('‹', 'Previous paper', () => till(vald() - 1)); kn('Back to the desk', 'Back to the desk', () => stang()); const efter = kn('›', 'Next paper', () => till(vald() + 1)); g.after(rad);
  const hint = document.createElement('div'); hint.className = 'bord-hint'; hint.textContent = liten ? 'Tap a paper to read it' : 'Click a paper to read it'; box.append(hint);
  let oppen = false, tst = 0; const vald = () => kort.findIndex(k => k.classList.contains('selected')), mitten = () => { const b = g.getBoundingClientRect(), c = b.left + b.width / 2; return kort.map((k, i) => [Math.abs(k.getBoundingClientRect().left + k.getBoundingClientRect().width / 2 - c), i]).sort((a, b) => a[0] - b[0])[0][1]; };
  const markera = i => { if (vald() !== i) kort[i].click(); if (blad[i]) blad[i].userData.last ||= !!bocka(blad[i]); if (leads[i]) hamtaPlats(platsFor(leads[i])); fore.disabled = i <= 0; efter.disabled = i >= kort.length - 1; };
  const till = (i, mjuk = true) => { i = Math.max(0, Math.min(kort.length - 1, i)); const k = kort[i]; g.scrollTo({ left: k.offsetLeft - (g.clientWidth - k.offsetWidth) / 2, behavior: mjuk && !lugn ? 'smooth' : 'auto' }); };
  const oppna = i => { if (oppen) return; oppen = true; box.classList.add('laser'); dampa(.42); till(i, false); markera(i); box.querySelector('.desk-investigate-btn').focus({ preventScroll: true }); };
  const stang = () => { oppen = false; const i = vald(); if (i >= 0) kort[i].click(); box.classList.remove('laser'); dampa(1); };
  g.addEventListener('scroll', () => { if (!oppen) return; clearTimeout(tst); tst = setTimeout(() => { if (oppen) markera(mitten()); }, 90); }, { passive: true });
  g.addEventListener('click', e => { if (!e.isTrusted) return; const i = kort.indexOf(e.target.closest('.lead-card')); if (!oppen && !vidBordet) { e.stopPropagation(); return; } if (oppen) { e.stopPropagation(); if (i >= 0 && i !== vald()) till(i); } }, true);
  kort.forEach((k, i) => { k.addEventListener('focus', () => { if (!oppen) over = blad[i]; }); k.addEventListener('click', e => { if (!oppen && !e.isTrusted && vald() === i) oppna(i); }); });
  const traff = e => { pp.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); stral.setFromCamera(pp, kam); return stral.intersectObjects(blad)[0]?.object || null; };
  box.onpointermove = e => { if (!vidBordet || oppen || e.pointerType === 'touch') return; const o = traff(e); if (o !== over) { over = o; box.style.cursor = o ? 'pointer' : ''; if (o) SFX.play('deselect'); } };
  box.onclick = e => { if (!box.isConnected || e.target.closest('button,.boss-note,.flyin-backdrop')) return; if (!vidBordet) { ner(); return; } if (oppen) { if (!e.target.closest('.lead-card,.desk-action-bar,.las-rad')) stang(); return; } const o = traff(e); if (o) oppna(o.userData.i); };
  box.onkeydown = e => { if (e.key === 'Escape' && oppen) stang(); if (oppen && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) { e.preventDefault(); till(vald() + (e.key === 'ArrowRight' ? 1 : -1)); } };
  const lapp = box.querySelector('.boss-note'); lapp?.addEventListener('click', () => { if (box.classList.contains('vid-bordet')) lapp.classList.toggle('oppen'); });
  // The editor speaks first, then you look down at the desk
  let klart = false; const ner = () => { if (klart) return; klart = true; const h = document.getElementById('hud-bar').getBoundingClientRect(), a = box.querySelector('.desk-action-bar').getBoundingClientRect(); matt.hud = h.bottom; matt.rad = innerHeight - a.top; kamera(bordsvy(), 1.3); box.classList.add('vid-bordet'); setTimeout(() => { vidBordet = true; }, lugn ? 0 : 900); };
  box.classList.remove('laser', 'vid-bordet'); bordsduk = box;
  if (day === 0) { chef(bossNote.text); box.querySelector('.flyin-backdrop')?.addEventListener('click', () => { Ljud.avbryt(); setTimeout(ner, 350); }, { once: true }); }
  else { const t = bossNote ? chef(bossNote.text) : Promise.resolve(); setTimeout(ner, 7000); t.then(async x => { await vanta(x ? .15 : 2.6); if (x) await x.slut; ner(); }); }
}
/** Shrinks the text of a paper just enough for the tip and its source to be read in full */
export function passaPapper(k) { const t = k.querySelector('.lead-text'), n = k.querySelector('.lead-npc'); for (const f of [1, .94, .88, .82, .76]) { k.style.setProperty('--f', f); if (t.offsetTop + t.offsetHeight <= n.offsetTop - 1) break; } }
/** Large touch screen: all the papers lie readable on the desk at once, and one tap picks a paper */
function pekbord(leads, day, bossNote, box, kort) {
  rensaBord(); satt(chefer[stadId]); person.uttryck(day === 0 ? 'open' : 'guarded'); kamera(uppvy(), 0); staende() ? skift(0, .2, true) : skift(0, 0, true); dampa(1); box.classList.remove('vid-bordet'); bordsduk = box; let klart = false;
  kort.forEach(passaPapper); document.fonts?.ready.then(() => kort.forEach(passaPapper));
  kort.forEach((k, i) => { k.style.setProperty('--i', i); k.addEventListener('click', () => hamtaPlats(platsFor(leads[i]))); });
  const ner = () => { if (klart || !box.isConnected) return; klart = true; kamera(staende() ? [[0, .1, 2.2], [0, .62, .766]] : [[0, .16, 1.75], [0, .64, .766]], 1.1); skift(0, 0); dampa(.62); box.classList.add('vid-bordet'); };
  box.onclick = e => { if (!klart && !e.target.closest('.flyin-backdrop')) { Ljud.avbryt(); ner(); } };
  if (day === 0) { chef(bossNote.text); box.querySelector('.flyin-backdrop')?.addEventListener('click', () => { Ljud.avbryt(); setTimeout(ner, 250); }, { once: true }); return; }
  const t = bossNote ? chef(bossNote.text) : Promise.resolve(); setTimeout(ner, 6000); t.then(async x => { await vanta(x ? .15 : 2.4); if (x) await x.slut; ner(); });
}
function rensaBord() { blad.forEach(b => { b.removeFromParent(); b.material.map.dispose(); b.material.dispose(); }); blad = []; over = null; vidBordet = false; }
const uppvy = () => { const k = L.rum.redaktion.kamera.upp; return staende() ? [[0, .35, 1.36], [.35, 3.2, 1.2]] : k; };

// ---------- The rest of the flow ----------
/** Screen changes that need another room */
export function skarm(id) {
  document.body.dataset.skarm = id; if (id !== 'desk' && bordsduk) { bordsduk.onclick = bordsduk.onpointermove = bordsduk.onkeydown = null; bordsduk.style.cursor = ''; bordsduk = null; } if (id !== 'desk') vidBordet = false; if (id === 'transition' || id === 'start') Ljud.avbryt(); if (!pa) return;
  if (id === 'start') { stad('smastad'); gaTill('redaktion'); rensaBord(); satt(chefer.smastad).uttryck('guarded'); kamera(L.rum.redaktion.kamera.titel, 0); skift(staende() ? 0 : -.2, 0, true); dampa(1); }
  if (id === 'transition') { rensaBord(); gaTill('redaktion'); satt(null); kamera([[-.5, .4, 1.55], [-1.5, 4.1, 1.7]], 0); kamera([[-.7, 1.1, 1.55], [-1.5, 4.1, 1.7]], 5); skift(0, 0, true); dampa(.5); }
}
/** One step of the opening, a farewell or an arrival */
let forra = null;
export function steg(s, alla) {
  Ljud.avbryt(); const avsked = alla.some(q => q.type === 'town-unlock'), boss = s.type === 'boss';
  if (s.again) setTimeout(() => Ljud.saga('gunnar_igen', s.again), 260);
  else if (boss) { const i = alla.filter(q => q.type === 'boss').indexOf(s), f = chefFil(); setTimeout(() => Ljud.saga(f, (avsked ? 'farval_' : 'intro_') + i), 260); }
  document.getElementById('screen-onboarding').dataset.steg = s.type; if (!pa) return; const forst = s === alla[0]; if (forst) { rensaBord(); forra = null; }
  if (boss) { if (forra !== 'boss') { gaTill('redaktion', avsked ? 'kvall' : 'morgon'); satt(chefer[stadId]); const u = uppvy(); kamera([[u[0][0] - .5, u[0][1] - .5, u[0][2] + .18], u[1]], 0); kamera(u, 2.4); staende() ? skift(0, .06, true) : skift(.17, 0, true); } person.uttryck({ warm: 'open', serious: 'guarded', intense: 'hostile' }[s.mood] || s.mood); dampa(1); }
  else if (s.type === 'title-card') { dampa(.12); }
  else if (s.type === 'town-intro' || s.type === 'town-unlock') { gaTill('kafe', 'morgon'); satt(null); kamera([[0, 1.2, 1.5], [0, 6, 1.75]], 0); kamera([[0, 2, 1.5], [0, 6, 1.75]], 9); skift(0, 0, true); dampa(.6); }
  else { // letters and advertisements pile up on a café table in the rain
    if (nu !== 'kafe' || forst) { gaTill('kafe'); satt(null); kamera(staende() ? [[0, .42, 1.86], [0, .6, .745]] : [[0, .2, 1.62], [0, .62, .745]], 0); skift(0, 0, true); }
    dampa(.8); if (forra && forra !== 'title-card') { const m = new THREE.Mesh(geo ||= lappgeo(), new THREE.MeshStandardMaterial({ map: tex.papper, color: s.type === 'rejection' ? '#c8bea2' : '#d8cfb6', roughness: .95, side: THREE.DoubleSide })), n = hog.length; m.scale.set(.21, 1, .28); m.position.copy(V([Math.sin(n * 2.4) * .2, .56 + Math.cos(n * 1.7) * .1, .7475 + n * .0012])); m.rotation.y = Math.sin(n * 5.1) * .6; m.castShadow = m.receiveShadow = true; rum.kafe.add(m); hog.push(m); } }
  forra = s.type;
}
/** An interview. Karl's sawmill has its own room, the others meet at the café. */
let story = null;
const filFor = s => INFO[stadId]?.[s.id];
export async function intervju(s, npc) {
  passa.disconnect(); requestAnimationFrame(() => document.querySelectorAll('.interview-dialogue,.interview-questions,.interview-story-header').forEach(e => passa.observe(e)));
  story = s; const i = filFor(s); if (i) Ljud.forbered(i.fil); if (!pa) return; rensaBord(); let p = platsFor(s);
  if (!L.rum[p].delar) { K.ljus = 0; dampa(0); if (person) person.visible = false; await Promise.race([hamtaPlats(p), vanta(5)]); if (story !== s || document.body.dataset.skarm !== 'interview') return; if (!L.rum[p].delar) p = 'kafe'; K.ljus = 0; }
  const k = p === 'redaktion' ? { intervju: [[.05, .62, 1.42], [.35, 3.2, 1.14]], in_: [[-.6, -.2, 1.6], [.3, 3.2, 1.2]] } : L.rum[p].kamera; gaTill(p, 'morgon', dagsvader(p, s.id)); if (!satt(s.npc_id)) satt(npc?.id); person?.uttryck(i?.hum || 'guarded'); const [q, m] = k.intervju; kamera(k.in_, 0); kamera(staende() ? [[q[0], q[1] - .32, q[2] + .06], [m[0], m[1], m[2] + .02]] : [[q[0], q[1] - .16, q[2] + .02], [m[0], m[1], m[2] + .05]], 2.4); staende() ? skift(.15, .185, true) : skift(.14, 0, true); dampa(1);
}
/** The person's name and clue end where the conversation starts, however tall the questions are. If the answer still does not fit above the questions, a tap shows all of it. */
const matta = () => { const d = document.getElementById('interview-dialogue'), l = d?.closest('.interview-layout'); if (!l) return; l.style.setProperty('--tal', d.offsetTop + 'px'); const q = document.getElementById('interview-questions'); if (!q.children.length) l.classList.remove('trang'); else if (q.scrollHeight > q.clientHeight + 3) l.classList.add('trang'); d.scrollTop = d.scrollHeight; const svar = [...d.querySelectorAll('.dialogue-line.npc')].pop(); if (!l.classList.contains('las-allt')) l.classList.toggle('mer', !!svar && !!l.querySelector('.question-btn') && svar.offsetTop - d.offsetTop < d.scrollTop - 8); };
const passa = new ResizeObserver(() => requestAnimationFrame(matta));
document.addEventListener('click', e => { const l = e.target.closest?.('.interview-layout'); if (!l) return; if (e.target.closest('.interview-notesheet')) e.target.closest('.interview-notesheet').classList.toggle('oppen'); else if (e.target.closest('.question-btn')) l.classList.remove('las-allt', 'mer'); else if (e.target.closest('.interview-story-header')) e.target.closest('.interview-story-header').classList.toggle('oppen'); else if (l.matches('.mer') && e.target.closest('.interview-dialogue,.interview-phase-label')) { l.classList.toggle('las-allt'); matta(); } });
export function uttryck(n) { person?.uttryck(n); }
/** The player has asked: the person reacts before answering */
export function fragad(a) { Ljud.avbryt(); person?.uttryck({ friendly: 'open', direct: 'guarded', pressure: 'defiant', silence: 'nervous' }[a] || 'neutral'); }
/** Voice for a line in the interview, or null */
export function replik(text) {
  const i = story && filFor(story); if (!i) return Promise.resolve(null); const v = story.interview; let k = text === v.opening_line ? 'open' : null; for (const [a, b] of Object.entries(v.branches)) { if (k) break; if (b.q1_response === text) k = a; else { const j = b.outcomes.findIndex(o => o.response === text); if (j >= 0) k = `${a}_${j}`; } } return k ? Ljud.saga(i.fil, k) : Promise.resolve(null);
}
let pratar = 0; export function prat(v) { pratar = v; }
/** Voice for something the editor says, found by its text */
const chefFil = () => ({ smastad: 'gunnar', industristad: 'birgit', kuststad: 'ragnar' })[stadId];
export function chef(text) {
  const b = BOSS?.[stadId]; if (!b || !text) return Promise.resolve(null); const namn = localStorage.getItem('pop_player_name') || 'kid', lika = t => t === text || t.replace(/\{name\}/g, namn) === text;
  for (const [pre, del] of [['', b.desk_notes], ['r_', b.result_quotes]]) for (const [k, l] of Object.entries(del)) { const j = (Array.isArray(l) ? l : [l]).findIndex(lika); if (j >= 0) return Ljud.saga(chefFil(), `${pre}${k}_${j}`); }
  if (/^(It's your first|First) day at /.test(text)) return Ljud.saga(chefFil(), 'noll_0'); if (/^(See that number|The deficit works the same)/.test(text)) return Ljud.saga(chefFil(), 'noll_1'); return Promise.resolve(null);
}
export function kvall(opts) { Ljud.avbryt(); if (!pa) return; gaTill('redaktion', 'kvall'); satt(chefer[stadId]); const d = opts.deficitAfter; person.uttryck(d <= -5 ? 'hostile' : d >= 2 ? 'open' : 'guarded'); const u = uppvy(); kamera([[-.6, -.3, 1.5], u[1]], 0); kamera(u, 3); staende() ? skift(.22, .27, true) : skift(.2, 0, true); dampa(1); }
/** The last evening. Returns what the editor says. */
export function slut(klarade, d, namn) {
  const b = BOSS?.[stadId], k = d > 0 ? 'dominant' : d >= -5 ? 'decent' : 'barely', t = b ? (klarade ? b.gameover_survived[k] : b.gameover_fired.text).replace(/\{name\}/g, namn) : ''; Ljud.avbryt(); setTimeout(() => Ljud.saga(chefFil(), klarade ? k : 'fired'), 1500);
  if (pa) { rensaBord(); gaTill('redaktion', 'kvall'); satt(chefer[stadId]).uttryck(klarade ? 'neutral' : 'hostile'); const u = uppvy(); kamera(u, 0); kamera([[-.9, -.55, 1.7], u[1]], 14); staende() ? skift(0, .26, true) : skift(.22, 0, true); dampa(.8); } return t;
}

// ---------- Frames ----------
const klocka = new THREE.Timer(); let langsam = 0, bildnr = 0; const q0 = new THREE.Euler();
function ruta(ms) {
  requestAnimationFrame(ruta); if (document.hidden) return; klocka.update(ms); const da = Math.min(.25, klocka.getDelta()), dt = Math.min(.05, da), t = klocka.getElapsed(), w = innerWidth, h = innerHeight;
  if (K.a) { const a = K.a; a.t += da / a.s; const e = a.t >= 1 ? 1 : a.t < .5 ? 4 * a.t ** 3 : 1 - (-2 * a.t + 2) ** 3 / 2; K.p.lerpVectors(a.p0, a.P, e); K.m.lerpVectors(a.m0, a.M, e); if (a.t >= 1) K.a = null; }
  mus.sx += (mus.x - mus.sx) * dt * 3; mus.sy += (mus.y - mus.sy) * dt * 3; const v = lugn ? 0 : vidBordet ? .25 : 1; kam.position.copy(K.p); kam.position.x += (mus.sx * .035 + Math.sin(t * .5) * .004) * v; kam.position.y += (-mus.sy * .02 + Math.sin(t * .83) * .004) * v; kam.lookAt(K.m.x + mus.sx * .07 * v, K.m.y - mus.sy * .04 * v, K.m.z);
  for (const i of [0, 1]) K.s[i] += (K.S[i] - K.s[i]) * Math.min(1, dt * 4); kam.setViewOffset(w, h, K.s[0] * w, K.s[1] * h, w, h); K.ljus += (K.LJUS - K.ljus) * Math.min(1, dt * 5); ton.uniforms.m.value = K.ljus;
  if (person) { const m = Ljud.mun(); person.prat += ((m ?? pratar) - person.prat) * Math.min(1, dt * 22); person.uppdatera(dt); }
  regn.material.uniforms.t.value = t; damm.rotation.y = Math.sin(t * .05) * .12; damm.position.y = Math.sin(t * .13) * .05;
  for (const b of blad) { const d = b.userData; d.lyft += ((b === over && vidBordet ? 1 : 0) - d.lyft) * Math.min(1, dt * 12); b.position.copy(d.p); b.position.y += d.lyft * .03; q0.set(d.lyft * .1, d.r * (1 - d.lyft), 0); b.quaternion.setFromEuler(q0); }
  if (++bildnr % (liten ? 20 : 2) === 0) r.shadowMap.needsUpdate = true; // people move slowly, so the shadows need not follow every frame
  ton.uniforms.t.value = t % 10; if (dt > .042) { if (++langsam === 50) { bloom.enabled = false; r.setPixelRatio(1); komp.setPixelRatio(1); } else if (pek && langsam === 110) { r.setPixelRatio(.7); komp.setPixelRatio(.7); r.shadowMap.enabled = false; scen.traverse(o => { if (o.material) o.material.needsUpdate = true; }); } else if (pek && langsam === 170) { r.setPixelRatio(.5); komp.setPixelRatio(.5); } } else langsam = Math.max(0, langsam - 1);
  komp.render(); // after a change of quality, which empties the picture
}
window.__rum = { get nu() { return nu; }, get pa() { return pa; }, blad: () => blad, K, kam: () => kam, figur: () => person, get vidBordet() { return vidBordet; }, ljud: () => Ljud.status(), stat: () => { r.info.autoReset = false; r.info.reset(); komp.render(); const i = { ritanrop: r.info.render.calls, trianglar: r.info.render.triangles }; r.info.autoReset = true; return i; }, minne: () => ({ ...r.info.memory, program: r.info.programs?.length }) };
