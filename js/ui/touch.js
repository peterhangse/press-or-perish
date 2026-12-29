/**
 * TOUCH — What a touch screen needs, in 2D and 3D: keys on the screen for the name, one tap for everything,
 * no browser gestures. In kiosk mode (see js/kiosk.js) also a reset when the visitor has left.
 */
import * as SFX from '../engine/sfx-engine.js';

const $ = (q, r = document) => r.querySelector(q);
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
const wrapper = $('#game-wrapper');

const root = document.documentElement, start = $('#screen-start');

/** The player uses a finger. Known from the start on a touch screen, otherwise from the first touch. */
export const finger = () => root.classList.contains('finger');
const useFinger = (on) => root.classList.toggle('finger', on);
useFinger(matchMedia('(pointer: coarse)').matches);
document.addEventListener('pointerdown', (e) => { if (e.pointerType === 'touch') useFinger(true); else if (e.pointerType === 'mouse') useFinger(false); }, true);
/** Phones have good keys of their own. A large touch screen may have none. */
const ownKeys = () => finger() && Math.min(innerWidth, innerHeight) >= 560;

// ---------- No browser gestures ----------
for (const t of ['contextmenu', 'dragstart', 'selectstart', 'gesturestart']) document.addEventListener(t, (e) => { if (finger() && !e.target.closest?.('input')) e.preventDefault(); });
document.addEventListener('touchmove', (e) => { if (e.touches.length > 1) e.preventDefault(); }, { passive: false });
if (window.kioskRest) document.addEventListener('pointerup', () => { root.requestFullscreen?.({ navigationUI: 'hide' }).catch(() => {}); }, { once: true });

// ---------- A tap anywhere shows the whole line while it is being typed ----------
$('#screen-interview').addEventListener('click', (e) => {
  const d = $('.interview-dialogue.typing');
  if (d && !d.contains(e.target) && !e.target.closest('button, .interview-notesheet, .interview-story-header')) d.click();
});

// ---------- Keys on the screen ----------
const ROWS = ['QWERTYUIOPÅ', 'ASDFGHJKLÖÄ', 'ZXCVBNM-'];
let sheet = null;
function keyboard(input, done) {
  sheet?.remove();
  input.inputMode = 'none';
  sheet = el('div', 'tangenter');
  sheet.setAttribute('role', 'dialog');
  sheet.setAttribute('aria-label', 'Type your name');
  const line = el('div', 'tangenter-namn');
  const label = el('span', 'tangenter-etikett', 'Your name, reporter');
  const value = el('span', 'tangenter-text');
  line.append(label, value);
  const show = () => { value.textContent = input.value; value.classList.toggle('tom', !input.value); ok.disabled = !input.value.trim(); };
  const type = (c) => { if (input.value.length >= 14) return; const first = !input.value || /[ -]$/.test(input.value); input.value += first ? c.toUpperCase() : c.toLowerCase(); change(); };
  const change = () => { SFX.play('tick'); input.dispatchEvent(new Event('input', { bubbles: true })); show(); };
  const key = (text, cls, f, name) => { const b = el('button', 'tangent ' + (cls || ''), text); b.type = 'button'; if (name) b.setAttribute('aria-label', name); b.addEventListener('pointerdown', (e) => { e.preventDefault(); b.classList.add('nere'); }); for (const t of ['pointerup', 'pointerleave', 'pointercancel']) b.addEventListener(t, () => b.classList.remove('nere')); b.addEventListener('click', f); return b; };
  const ok = key('Done', 'klar', () => { if (!input.value.trim()) return; const s = sheet; sheet = null; s.remove(); done(); });
  sheet.input = input;
  // Way back. On the diploma it only puts the keys away, in the name prompt it leaves the prompt.
  const cross = key('✕', 'tangent-kryss', () => { const s = sheet; sheet = null; s.remove(); input.closest('.name-prompt-card')?.querySelector('.name-prompt-close').click(); }, 'Back');
  sheet.append(line, cross);
  // A real keyboard works too
  sheet.skriv = (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (/^[\p{L}' -]$/u.test(e.key)) { if (e.key !== ' ') type(e.key); else if (input.value && !input.value.endsWith(' ')) type(' '); }
    else if (e.key === 'Backspace') { input.value = input.value.slice(0, -1); change(); }
    else if (e.key === 'Enter') { if (e.repeat || !input.value.trim()) return; const s = sheet; sheet = null; s.remove(); done(); }
    else if (e.key === 'Escape') { const s = sheet; sheet = null; s.remove(); input.closest('.name-prompt-card')?.querySelector('.name-prompt-close').click(); }
    else return;
    e.preventDefault(); e.stopImmediatePropagation();
  };
  ROWS.forEach((r, i) => { const row = el('div', 'tangentrad'); for (const c of r) row.append(key(c, '', () => type(c))); if (i === 2) row.append(key('⌫', 'bred', () => { input.value = input.value.slice(0, -1); change(); }, 'Delete')); sheet.append(row); });
  const last = el('div', 'tangentrad'); last.append(key('Space', 'mellanslag', () => { if (input.value && !input.value.endsWith(' ')) type(' '); }), ok); sheet.append(last);
  wrapper.append(sheet);
  show();
}
document.addEventListener('keydown', (e) => { if (sheet && !warning) sheet.skriv(e); }, true);
new MutationObserver(() => {
  const name = $('.name-prompt-input:not([data-pek])');
  if (name && ownKeys()) { name.dataset.pek = 1; name.maxLength = 14; keyboard(name, () => $('.name-prompt-btn')?.click()); }
  const diploma = $('.diploma-name-input:not([data-pek])');
  if (diploma && ownKeys()) { diploma.dataset.pek = 1; diploma.maxLength = 14; diploma.addEventListener('click', () => keyboard(diploma, () => {})); setTimeout(() => { if (diploma.isConnected && !diploma.value) keyboard(diploma, () => {}); }, 1400); }
  if (sheet && !sheet.input.isConnected) { sheet.remove(); sheet = null; }
}).observe(wrapper, { childList: true, subtree: true });

// ---------- Nobody there any more ----------
const REST = window.kioskRest * 1000, WARN = 30;
let last = performance.now(), warning = null, left = 0;
const awake = () => { last = performance.now(); if (warning) { warning.remove(); warning = null; } };
for (const t of ['pointerdown', 'keydown']) document.addEventListener(t, awake, true);
function clear() { window.glomBesokaren(); location.href = './'; }
if (REST) setInterval(() => {
  // The menu with nothing open and nobody's week or name left: this is where the reset ends up
  const home = start.classList.contains('active') && !sheet && !$('.name-prompt-overlay, .version-overlay, .highscore-overlay, .achievements-panel.open') && !localStorage.getItem('pop_save') && !localStorage.getItem('pop_player_name');
  if (home) { last = performance.now(); return; }
  if (!warning && performance.now() - last > REST) {
    left = WARN;
    warning = el('div', 'vila');
    warning.setAttribute('role', 'alertdialog');
    const card = el('div', 'vila-kort');
    card.append(el('div', 'vila-rubrik', 'Still on the story?'), el('div', 'vila-text'), el('button', 'btn-paper vila-knapp', "I'm still here"), el('button', 'vila-sluta', 'Clear the desk'));
    card.children[3].addEventListener('click', clear);
    warning.append(card);
    wrapper.append(warning);
  }
  if (warning) { $('.vila-text', warning).textContent = `The desk is cleared for the next reporter in ${left} seconds.`; if (left-- <= 0) clear(); }
}, 1000);
// A visitor can also hand over the screen without waiting
if (REST) {
  const hand = el('button', 'lamna', 'Start over');
  hand.type = 'button';
  hand.addEventListener('click', () => { last = performance.now() - REST; });
  wrapper.append(hand);
}
