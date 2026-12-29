/**
 * VERSION CHOOSER — New Game asks which look to play in.
 * Both pages share this menu: index.html (2D) and 3d/.
 */
import * as Rum from '../rum.js';
import * as SFX from '../engine/sfx-engine.js';

const VERSIONS = [
  { id: '2d', page: './', name: '2D', text: 'The original', upright: 'The original. Turn your phone.' },
  { id: '3d', page: '3d/', name: '3D', text: 'Inside the newsroom' },
];

/** The version this page shows */
export const current = Rum.aktiv ? '3d' : '2d';

/** Start here, or go to the page of the version. The page reads the action from the address, see boot() in main.js. */
export function open(id, action, here) {
  localStorage.setItem('pop_version', id);
  if (id === current) here();
  else location.href = VERSIONS.find((v) => v.id === id).page + '#' + action;
}

/** Where Continue goes: the front page remembers whether the week was played in 2D or 3D */
export const last = () => (current === '2d' && localStorage.getItem('pop_version')) || current;

/**
 * @param {string} action - 'new', what the other page should do when it opens
 * @param {Function} here - starts the game on this page
 */
export function choose(action, here) {
  const screen = document.getElementById('screen-start');
  if (screen.querySelector('.version-overlay')) return;
  const phone = Math.min(screen.ownerDocument.defaultView.innerWidth, innerHeight) < 560;
  const upright = phone && innerHeight > innerWidth;
  const from = document.activeElement;

  const overlay = document.createElement('div');
  overlay.className = 'version-overlay';
  overlay.setAttribute('role', 'dialog');
  overlay.setAttribute('aria-label', 'Choose how to play');

  const title = document.createElement('div');
  title.className = 'version-title';
  title.textContent = 'HOW DO YOU WANT TO PLAY?';

  const row = document.createElement('div');
  row.className = 'version-row';
  for (const v of VERSIONS) {
    const card = document.createElement('button');
    card.type = 'button';
    card.className = 'version-card';
    card.dataset.version = v.id;
    card.innerHTML = `<img src="img/${v.id}.jpg" alt="" width="320" height="180"><span class="version-name">${v.name}</span><span class="version-text">${upright && v.upright || v.text}</span>`;
    card.addEventListener('click', () => { SFX.play('stamp'); leave(); open(v.id, action, here); });
    row.appendChild(card);
  }

  const close = document.createElement('button');
  close.type = 'button';
  close.className = 'version-back';
  close.textContent = '← Back';
  close.addEventListener('click', () => { SFX.play('click'); leave(); from?.focus?.({ preventScroll: true }); });

  const onKey = (e) => {
    if (e.key === 'Escape') { close.click(); return; }
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key], cards = [...row.children];
    if (step) cards[(cards.indexOf(document.activeElement) + step + cards.length) % cards.length].focus();
  };
  function leave() { overlay.remove(); document.removeEventListener('keydown', onKey); }
  document.addEventListener('keydown', onKey);

  overlay.append(title, row, close);
  screen.appendChild(overlay);
  (row.querySelector(`[data-version="${localStorage.getItem('pop_version') || current}"]`) || row.firstChild).focus({ preventScroll: true });
}
