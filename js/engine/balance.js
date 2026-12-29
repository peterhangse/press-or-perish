/**
 * BALANCE — The numbers behind an interview, in one place.
 *
 * Every person has one opening that gets them talking and one that shuts them up (data/approaches.json).
 * The right one gives 3 points. The wrong one gives nothing and costs you the best follow-up question.
 * How hard the rival paper presses is set per town in data/towns.json (competitorScoreRanges).
 * Measure with `node tools/bugtest/balans.mjs` before changing anything here.
 */

export const rules = {
  base: (story) => Math.ceil(story.base_value / 2),   // what the tip itself is worth, 1–4
  step: 2,                                            // points per tier of the follow-up
  rightApproach: 3,
  max: 13,
};

const best = (branch) => Math.max(...(branch?.outcomes || [{ tier: 0 }]).map((o) => o.tier));
let approaches = {};

/** The content of data/approaches.json. Called once, when the game has loaded its data. */
export function setApproaches(data) {
  approaches = data;
}

/** How well an opening suits the person: 'right' | 'neutral' | 'wrong' */
export function approach(story, archetype) {
  const a = approaches[story.town]?.[story.id];
  return a?.right === archetype ? 'right' : a?.wrong === archetype ? 'wrong' : 'neutral';
}

/** A clue of its own for this story, shown before the first question, or '' */
export const clue = (story) => approaches[story.town]?.[story.id]?.clue || '';

/** Follow-up questions in the order they are shown. `index` is the place in the story data. */
export function followUps(story, archetype) {
  const branch = story.interview.branches[archetype];
  if (!branch) return [];
  let list = branch.q2_options.map((o, index) => ({ ...o, index }));
  if (approach(story, archetype) === 'wrong') {
    const top = branch.outcomes.findIndex((o) => o.tier === best(branch));
    list = list.filter((o) => o.index !== top);
  }
  for (let i = list.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [list[i], list[j]] = [list[j], list[i]];
  }
  return list;
}
