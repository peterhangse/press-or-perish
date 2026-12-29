/**
 * AUDIO MANAGER for the 3D version — same API and volumes as the web game's module,
 * played through Web Audio so that music, room sound and voices share one mix.
 */
const FADE = 3, SRC = { title: ['audio/soundtrack.mp3', .3], game: ['audio/Soundtrack_Ingame.mp3', .25], perish: ['3d/ljud/musik_slut.mp3', .35] };
let A, huvud, musikbuss, muted = localStorage.getItem('pop_muted') === 'true', activeTrack = null, spelar = {}, rum = null, onskat = null, tal = null, ROSTER = {};
const filer = {}, buf = {};
const hamta = f => filer[f] ||= fetch(f).then(r => { if (!r.ok) throw new Error(f); return r.arrayBuffer(); }).catch(() => { delete filer[f]; return null; });
hamta(SRC.title[0]);
function ctx() {
  if (!A) {
    try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch { /* older browsers */ }
    A = new (window.AudioContext || window.webkitAudioContext)(); huvud = A.createGain(); huvud.gain.value = muted ? 0 : 1; huvud.connect(A.destination); musikbuss = A.createGain(); musikbuss.connect(huvud);
  }
  if (A.state !== 'running') A.resume().catch(() => {}); return A;
}
for (const h of ['pointerdown', 'keydown', 'touchend']) addEventListener(h, () => { if (A) ctx(); }, true);
const avkoda = f => buf[f] ||= hamta(f).then(b => b && ctx().decodeAudioData(b.slice(0))).catch(() => { delete buf[f]; return null; });
async function starta(f, vol, ut, fade, loopEnd) {
  const n = { stopp: false }; const b = await avkoda(f); if (!b || n.stopp) return n;
  n.g = A.createGain(); n.g.gain.value = 0; n.g.gain.linearRampToValueAtTime(vol, A.currentTime + fade); n.s = A.createBufferSource(); n.s.buffer = b; n.s.loop = true; if (loopEnd) { n.s.loopStart = 0; n.s.loopEnd = Math.min(loopEnd, b.duration); } n.s.connect(n.g).connect(ut); n.s.start(); return n;
}
function sluta(p, fade) { p?.then(n => { n.stopp = true; if (!n.s) return; const t = A.currentTime; n.g.gain.cancelScheduledValues(t); n.g.gain.setValueAtTime(n.g.gain.value, t); n.g.gain.linearRampToValueAtTime(0, t + fade); n.s.stop(t + fade + .05); }); }
export function play(name = 'title') { if (activeTrack === name) return; ctx(); if (onskat && !rum) rumsljud(onskat); if (activeTrack) sluta(spelar[activeTrack], FADE); activeTrack = name; spelar[name] = starta(SRC[name][0], SRC[name][1], musikbuss, FADE); }
export function stop() { if (activeTrack) sluta(spelar[activeTrack], FADE); activeTrack = null; }
export function retryPlay() { if (A) ctx(); }
export function toggleMute() { muted = !muted; localStorage.setItem('pop_muted', muted); if (A) huvud.gain.setTargetAtTime(muted ? 0 : 1, A.currentTime, .04); return muted; }
export function isMuted() { return muted; }
export function getActiveTrack() { return activeTrack; }

/** Room sound: rain, sawmill hum, newsroom */
export function rumsljud(n) { onskat = n; if (rum?.n === n || !A) return; if (rum) sluta(rum.p, 1); rum = { n, p: starta(`3d/ljud/rum_${{ redaktion: 'redaktion2', tyst: 'tyst2' }[n] || n}.mp3`, n === 'sagverk' ? .28 : .2, huvud, 1) }; }

/** Voices. The roster holds [start, length, mouth movement] for every line. */
export function satRoster(r) { ROSTER = r; }
export function forbered(fil) { if (A && ROSTER[fil]) avkoda(`3d/ljud/rost_${fil}.mp3`); }
export function tyst() { if (!tal) return; const t = tal; tal = null; try { t.s.stop(); } catch { /* already done */ } musikbuss.gain.setTargetAtTime(1, A.currentTime, .4); }
export async function saga(fil, nyckel) {
  tyst(); const i = ROSTER[fil]?.[nyckel]; if (!A || !i || muted) return null;
  const min = saga.nr = (saga.nr || 0) + 1, b = await Promise.race([avkoda(`3d/ljud/rost_${fil}.mp3`), new Promise(k => setTimeout(k, 4000))]); if (!b || saga.nr !== min) return null;
  const s = A.createBufferSource(); s.buffer = b; s.connect(huvud); s.start(0, i[0], i[1]); const t = tal = { s, t0: A.currentTime, d: i[1], env: i[2] }; musikbuss.gain.setTargetAtTime(.4, A.currentTime, .15);
  t.slut = new Promise(k => { s.onended = () => { if (tal === t) { tal = null; musikbuss.gain.setTargetAtTime(1, A.currentTime, .4); } k(); }; }); return t;
}
export function avbryt() { saga.nr = (saga.nr || 0) + 1; tyst(); }
/** How open the mouth is right now, 0–1, or null when nobody speaks */
export function mun() { if (!tal) return null; return parseInt(tal.env[Math.floor((A.currentTime - tal.t0) * 20)] || '0', 36) / 35; }
export function status() { return { igang: A?.state, spar: activeTrack, rum: rum?.n, rost: !!tal, tyst: muted }; }
