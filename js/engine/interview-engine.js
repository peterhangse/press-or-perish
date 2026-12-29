/**
 * INTERVIEW ENGINE — Lookup table reader
 * ~30 lines of pure logic. No DOM. Portable to Godot.
 *
 * Every Q1→Q2 combination maps to a hardcoded result:
 *   { tier, response, expression }
 *
 * Total points = half the news value + 3 for the right approach + 2 per tier of the follow-up (see balance.js)
 */

import { rules, approach, followUps } from './balance.js';

/**
 * Get Q1 options for a story
 * @param {Object} story - Story data from stories.json
 * @returns {Array} Q1 archetype choices
 */
export function getQ1Options(story) {
  return story.interview.q1_options;
}

/**
 * Get Q2 options based on Q1 choice
 * @param {Object} story - Story data
 * @param {string} q1Archetype - The Q1 archetype chosen ('friendly'|'direct'|'pressure'|'silence')
 * @returns {Array} Q2 follow-up choices
 */
export function getQ2Options(story, q1Archetype) {
  return followUps(story, q1Archetype);
}

/**
 * Points for the opening question: only the approach that suits the person gives any.
 */
export function computeQ1Bonus(story, q1Archetype) {
  return approach(story, q1Archetype) === 'right' ? rules.rightApproach : 0;
}

/**
 * How well the opening question suited the person: 'right' | 'neutral' | 'wrong'
 */
export function getApproach(story, q1Archetype) {
  return approach(story, q1Archetype);
}

/**
 * Resolve the full interview outcome
 * @param {Object} story - Story data
 * @param {string} q1Archetype - The Q1 archetype chosen
 * @param {number} q2Index - Index of Q2 option chosen (0-2)
 * @returns {Object} { tier, points, q1Bonus, q2Bonus, response, expression, feedback }
 */
export function resolveInterview(story, q1Archetype, q2Index) {
  const branch = story.interview.branches[q1Archetype];
  const outcome = branch.outcomes[q2Index];

  const tier = outcome.tier;
  const q1Bonus = computeQ1Bonus(story, q1Archetype);
  const q2Bonus = tier * rules.step;
  const baseValue = rules.base(story);
  const points = baseValue + q1Bonus + q2Bonus;

  return {
    tier,
    points,
    baseValue,
    q1Bonus,
    q2Bonus,
    response: outcome.response,
    expression: outcome.expression,
    feedback: outcome.feedback || '',
    note: outcome.note || '',
    q1Response: branch.q1_response,
    perish: outcome.perish || false,
  };
}

/**
 * Get headline options for publishing
 * @param {Object} story - Story data
 * @param {number} tier - Tier reached (0-3)
 * @returns {Array} Headline choices [{text, tone}]
 */
export function getHeadlines(story, tier) {
  // Support both formats:
  // - Tiered object: { tier_0: [...], tier_1: [...], tier_2: [...], tier_3: [...] }
  // - Flat array: [{text, tone}, {text, tone}, {text, tone}]
  if (Array.isArray(story.headlines)) {
    return story.headlines;
  }
  return story.headlines[`tier_${tier}`] || story.headlines.tier_0;
}
