/** What a large touch screen needs on top of the 3D game: keys on the screen, a reset when the visitor has left,
    one tap for everything, and no browser gestures. */
import * as SFX from '../js/engine/sfx-engine.js';

const $ = (q, r = document) => r.querySelector(q);
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
const wrapper = $('#game-wrapper');

// ---------- No browser gestures ----------
for (const t of ['contextmenu', 'dragstart', 'selectstart', 'gesturestart']) document.addEventListener(t, (e) => e.preventDefault());
document.addEventListener('touchmove', (e) => { if (e.touches.length > 1) e.preventDefault(); }, { passive: false });

// ---------- Start: the whole screen is the button ----------
const start = $('#screen-start');
start.addEventListener('click', (e) => {
  const title = $('#start-title');
  if (title.classList.contains('settled') || e.target === title) return;
  title.click();
});
document.addEventListener('pointerup', () => { document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }).catch(() => {}); }, { once: true });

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
  sheet.append(line);
  ROWS.forEach((r, i) => { const row = el('div', 'tangentrad'); for (const c of r) row.append(key(c, '', () => type(c))); if (i === 2) row.append(key('⌫', 'bred', () => { input.value = input.value.slice(0, -1); change(); }, 'Delete')); sheet.append(row); });
  const last = el('div', 'tangentrad'); last.append(key('Space', 'mellanslag', () => { if (input.value && !input.value.endsWith(' ')) type(' '); }), ok); sheet.append(last);
  wrapper.append(sheet);
  show();
}
new MutationObserver(() => {
  const name = $('.name-prompt-input:not([data-pek])');
  if (name) { name.dataset.pek = 1; name.maxLength = 14; keyboard(name, () => $('.name-prompt-btn')?.click()); }
  const diploma = $('.diploma-name-input:not([data-pek])');
  if (diploma) { diploma.dataset.pek = 1; diploma.maxLength = 14; diploma.addEventListener('click', () => keyboard(diploma, () => {})); setTimeout(() => { if (diploma.isConnected) keyboard(diploma, () => {}); }, 1400); }
  if (sheet && !$('.name-prompt-input, .diploma-name-input')) { sheet.remove(); sheet = null; }
}).observe(wrapper, { childList: true, subtree: true });

// ---------- Nobody there any more ----------
const REST = (+new URLSearchParams(location.search).get('vila') || 120) * 1000, WARN = 30;
let last = performance.now(), warning = null, left = 0;
const awake = () => { last = performance.now(); if (warning) { warning.remove(); warning = null; } };
for (const t of ['pointerdown', 'keydown']) document.addEventListener(t, awake, true);
function clear() { window.glomBesokaren(); location.reload(); }
setInterval(() => {
  const home = start.classList.contains('active') && !$('#start-title').classList.contains('settled');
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
const hand = el('button', 'lamna', 'Start over');
hand.type = 'button';
hand.addEventListener('click', () => { last = performance.now() - REST; });
wrapper.append(hand);
