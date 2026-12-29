/* Kiosk mode, for a screen in a public place: open the game once with ?kiosk (or ?kiosk=300 for a reset after 300 seconds).
   It stays on in that tab, in 2D and 3D. ?kiosk=0 turns it off.
   Kiosk mode has its own week, name and highscores, the highscore list stores initials only,
   and js/ui/touch.js clears the visitor's traces when nobody has touched the screen for a while. Loaded before the game. */
(() => {
  try {
    const asked = new URLSearchParams(location.search).get('kiosk');
    if (asked === '0') sessionStorage.removeItem('kiosk');
    else if (asked !== null) sessionStorage.setItem('kiosk', Math.max(5, parseInt(asked) || 120));
    window.kioskRest = +sessionStorage.getItem('kiosk') || 0;
  } catch (e) { window.kioskRest = 0; }
  if (!window.kioskRest) return;
  document.documentElement.classList.add('kiosk');
  const key = (k) => (/^pop_(?!muted)/.test(k) ? 'pek_' + k : k);
  for (const f of ['getItem', 'setItem', 'removeItem']) {
    const original = Storage.prototype[f];
    Storage.prototype[f] = function (k, ...rest) {
      if (this !== localStorage) return original.call(this, k, ...rest);
      if (f === 'setItem' && k === 'pop_highscores') {
        try { rest[0] = JSON.stringify(JSON.parse(rest[0]).map((e) => ({ ...e, name: window.initialer(e.name) }))); } catch (e) { /* stored as it is */ }
      }
      return original.call(this, key(String(k)), ...rest);
    };
  }
  window.initialer = (n) => (String(n).trim().split(/[\s-]+/).map((d) => [...d][0] || '').join('').slice(0, 3) || '?').toUpperCase();
  /** The next visitor must never meet the previous one's week or name */
  window.glomBesokaren = () => { for (const k of ['pop_save', 'pop_player_name', 'pop_achievements', 'pop_run_count']) localStorage.removeItem(k); };
})();
