/**
 * BALANCE — The numbers behind an interview, in one place.
 *
 * The game runs on `standard`. Two proposals can be tried without touching the real game:
 *   ?balans=a   the interview pays more than the tip
 *   ?balans=b   every person has one approach that opens them and one that shuts them up
 *   ?balans=0   back to the real game
 * A trial keeps its own save, highscores and achievements (see `prefix` below).
 */

const standard = {
  id: '',
  base: (story) => story.base_value,
  step: 2,                                   // points per tier
  approach: (branch) => (best(branch) >= 2 ? 'right' : 'wrong'),
  approachBonus: (step, quality) => (quality === 'right' ? step : 0),
  approachOnTop: false,                      // the approach bonus is part of the tier points
  hidesBest: false,
  shuffle: false,
  rival: () => 0,
  max: 14,
};

const A = {
  ...standard,
  id: 'a',
  name: 'A · Answers pay',
  base: (story) => Math.ceil(story.base_value / 3),
  step: 3,
  shuffle: true,
  rival: (town, day) => ({ smastad: [0, 0, 0, 1, 1], industristad: [0, 0, 1, 1, 1], kuststad: [0, 0, 0, 0, 1] }[town]?.[day - 1] || 0),
  max: 12,
};

const B = {
  ...standard,
  id: 'b',
  name: 'B · Read the person',
  base: (story) => Math.ceil(story.base_value / 2),
  approach: (branch, story, archetype) => {
    const a = approaches?.[story.town]?.[story.id];
    return !a ? standard.approach(branch) : a.right === archetype ? 'right' : a.wrong === archetype ? 'wrong' : 'neutral';
  },
  approachBonus: (step, quality) => (quality === 'right' ? 3 : 0),
  approachOnTop: true,
  hidesBest: true,                           // the wrong approach costs you the best follow-up
  shuffle: true,
  rival: (town, day) => (town === 'kuststad' && day === 1 ? -1 : 0),
  max: 13,
};

const best = (branch) => Math.max(...(branch?.outcomes || [{ tier: 0 }]).map((o) => o.tier));
let approaches = null;
export let rules = standard;

/** Choose the rules. `data` is the content of data/approaches.json, needed for B. */
export function use(id, data = null) {
  approaches = data;
  rules = { a: A, b: B }[id] || standard;
  return rules;
}

/** Changes the clue shown before the first question, if the trial has its own */
export const clue = (story) => (rules.hidesBest && approaches?.[story.town]?.[story.id]?.clue) || '';

/** Follow-up questions in the order they are shown. `index` is the place in the story data. */
export function followUps(story, archetype) {
  const branch = story.interview.branches[archetype];
  if (!branch) return [];
  let list = branch.q2_options.map((o, index) => ({ ...o, index }));
  if (rules.hidesBest && rules.approach(branch, story, archetype) === 'wrong') {
    const top = branch.outcomes.findIndex((o) => o.tier === best(branch));
    list = list.filter((o) => o.index !== top);
  }
  if (rules.shuffle) {
    for (let i = list.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [list[i], list[j]] = [list[j], list[i]];
    }
  }
  return list;
}

// — In the browser: read the choice from the address, keep it for this tab —
if (typeof location !== 'undefined' && typeof sessionStorage !== 'undefined') {
  try {
    const asked = new URLSearchParams(location.search).get('balans');
    if (asked !== null) sessionStorage.setItem('balans', asked.toLowerCase());
    const id = sessionStorage.getItem('balans');
    if (id === 'a' || id === 'b') {
      use(id, id === 'b' ? await fetch('data/approaches.json').then((r) => r.json()) : null);
      // A trial must never touch the player's real week, highscores or achievements
      const prefix = (k) => (/^pop_(?!muted)/.test(k) ? `prov_${id}_${k}` : k);
      for (const f of ['getItem', 'setItem', 'removeItem']) {
        const original = Storage.prototype[f];
        Storage.prototype[f] = function (k, ...rest) {
          return original.call(this, this === localStorage ? prefix(String(k)) : k, ...rest);
        };
      }
    }
  } catch (e) {
    console.warn('Balance trial could not start:', e);
    use('');
  }
}
