/* The touch screen stands in a public place, so it has its own week, name and highscores,
   and the highscore list only ever stores initials. Loaded before the game. */
(() => {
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
