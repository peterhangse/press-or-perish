/**
 * RESULTS SCREEN — End-of-day comparison: Your paper vs. Regionbladet
 */

import * as CompetitorAI from '../engine/competitor-ai.js';
import * as SFX from '../engine/sfx-engine.js';
import * as Rum from '../rum.js';

/**
 * Show end-of-day results
 * @param {Object} opts
 * @param {string} opts.playerHeadline - Player's chosen headline
 * @param {number} opts.playerScore - Player's total points today
 * @param {number} opts.competitorScore - Competitor's score today
 * @param {string} opts.competitorHeadline - Competitor's headline
 * @param {number} opts.deficitBefore - Deficit before today
 * @param {number} opts.deficitAfter - Deficit after today
 * @param {number} opts.baseValue - Story base value
 * @param {number} opts.day - Current day
 * @param {string} opts.bossQuote - Boss reaction quote
 * @param {Function} opts.onContinue - Callback when player continues
 */
export function render(opts) {
  Rum.kvall(opts);
  const container = document.getElementById('screen-results');
  container.innerHTML = '';

  const wrapper = document.createElement('div');
  wrapper.className = 'results-container';

  // ═══ PHASE 1: Your story scoring + "Go to sleep" ═══
  const phase1 = document.createElement('div');
  phase1.className = 'results-phase results-phase-1';

  const title1 = document.createElement('div');
  title1.className = 'results-title';
  title1.textContent = opts.isDayZero ? 'STORY FILED' : `DAY ${opts.day} — STORY FILED`;
  phase1.appendChild(title1);

  // Scoring breakdown with dot meters
  const breakdown = document.createElement('div');
  breakdown.className = 'results-breakdown';
  addNewsValueDotRow(breakdown, opts.baseValue);
  addBonusDotRow(breakdown, 'Approach', opts.q1Bonus || 0, 1, opts.approach === 'neutral');
  addBonusDotRow(breakdown, 'Follow-up', opts.q2Bonus || 0, 2);
  if (opts.playerScore >= (opts.maxScore || 14)) {
    addBreakdownRow(breakdown, 'Your total', '★ STORY MAXED', 'story-maxed', true);
  } else {
    addBreakdownRow(breakdown, 'Your total', `${opts.playerScore}`, 'positive', true);
  }
  phase1.appendChild(breakdown);

  // Day Zero note (tutorial)
  if (opts.dayZeroNote1) {
    const note = document.createElement('div');
    note.className = 'results-day-zero-note';
    note.textContent = opts.dayZeroNote1;
    phase1.appendChild(note);
  }

  // "Go to sleep" button — transitions to Phase 2
  const sleepBtn = document.createElement('button');
  sleepBtn.className = 'btn-paper results-sleep-btn';
  sleepBtn.textContent = 'Go to sleep';
  sleepBtn.addEventListener('click', () => {
    SFX.play('click');
    sleepBtn.remove();
    showPhase2(wrapper, opts);
  });
  phase1.appendChild(sleepBtn);

  wrapper.appendChild(phase1);
  container.appendChild(wrapper);
}

/**
 * Phase 2: Headlines slide in, then comparison, deficit, boss quote
 */
function showPhase2(wrapper, opts) {
  // Update title
  const title = wrapper.querySelector('.results-title');
  if (title) title.textContent = opts.isDayZero ? 'TRIAL DAY — RESULTS' : `DAY ${opts.day} — RESULTS`;

  // Side-by-side comparison
  const comparison = document.createElement('div');
  comparison.className = 'results-comparison';

  // Player's paper
  const yours = buildPaperCard(
    'YOUR PAPER',
    opts.paperName || 'Småstad Paper',
    opts.playerHeadline,
    opts.playerScore,
    true
  );
  yours.classList.add('results-slide-in-left');
  comparison.appendChild(yours);
  SFX.play('reveal');

  // Competitor's paper
  const theirs = buildPaperCard(
    'THE COMPETITION',
    opts.competitorName || CompetitorAI.getCompetitorName(),
    opts.competitorHeadline,
    opts.competitorScore,
    false
  );
  theirs.classList.add('results-slide-in-right');
  comparison.appendChild(theirs);
  const settled = rollScore(theirs.querySelector('.results-paper-score'), opts.competitorScore);

  // Insert comparison after the breakdown
  const breakdownEl = wrapper.querySelector('.results-breakdown');
  breakdownEl.parentNode.insertBefore(comparison, breakdownEl);

  // Phase 2 bottom section
  const phase2Bottom = document.createElement('div');
  phase2Bottom.className = 'results-phase results-phase-2';
  phase2Bottom.style.opacity = '0';

  // Competitor row in breakdown
  const compBreakdown = document.createElement('div');
  compBreakdown.className = 'results-breakdown';
  addBreakdownRow(compBreakdown, opts.competitorName || CompetitorAI.getCompetitorName(), `${opts.competitorScore}`, '');
  const delta = opts.playerScore - opts.competitorScore;
  addBreakdownRow(compBreakdown, 'Today\'s change', `${delta > 0 ? '+' : ''}${delta}`, delta > 0 ? 'positive' : delta < 0 ? 'negative' : '', true);
  phase2Bottom.appendChild(compBreakdown);
  const lost = !opts.isDayZero && opts.deficitAfter <= -10;
  setTimeout(() => SFX.play(lost ? 'slam' : delta >= 0 ? 'relief' : 'tension'), settled + 300);

  // Deficit update
  const deficitRow = document.createElement('div');
  deficitRow.className = 'results-deficit';

  const defLabel = document.createElement('span');
  defLabel.className = 'results-deficit-label';
  defLabel.textContent = 'Deficit: ';

  const defBefore = document.createElement('span');
  defBefore.className = 'results-deficit-value';
  defBefore.textContent = opts.deficitBefore;
  defBefore.style.color = opts.deficitBefore < 0 ? 'var(--deficit-red)' : opts.deficitBefore > 0 ? 'var(--deficit-safe)' : '';

  const arrow = document.createElement('span');
  arrow.className = 'results-deficit-arrow';
  arrow.textContent = ' → ';

  const defAfter = document.createElement('span');
  defAfter.className = 'results-deficit-value';
  defAfter.textContent = opts.deficitAfter;
  defAfter.style.color = opts.deficitAfter < 0 ? 'var(--deficit-red)' : opts.deficitAfter > 0 ? 'var(--deficit-safe)' : '';

  deficitRow.appendChild(defLabel);
  deficitRow.appendChild(defBefore);
  deficitRow.appendChild(arrow);
  deficitRow.appendChild(defAfter);
  phase2Bottom.appendChild(deficitRow);

  // Boss quote — yellow sticky note that flies in from the right
  if (opts.bossQuote) {
    const sticky = document.createElement('div');
    sticky.className = 'results-boss-sticky';

    const stickyName = document.createElement('div');
    stickyName.className = 'results-boss-sticky-name';
    stickyName.textContent = `— ${opts.bossName || 'Gunnar'}`;

    const stickyText = document.createElement('div');
    stickyText.className = 'results-boss-sticky-text';
    stickyText.textContent = opts.bossQuote;

    sticky.appendChild(stickyText);
    sticky.appendChild(stickyName);
    wrapper.appendChild(sticky);

    // Fly in after phase 2 settles
    setTimeout(() => {
      sticky.classList.add('visible');
      SFX.play('note');
      Rum.chef(opts.bossQuote);
    }, settled + 900);
  }

  // Competitor shock message (Day Zero only)
  if (opts.competitorShock) {
    const shock = document.createElement('div');
    shock.className = 'results-shock';
    shock.textContent = opts.competitorShock;
    phase2Bottom.appendChild(shock);
  }

  // Continue button
  const btn = document.createElement('button');
  btn.className = 'btn-paper results-continue';
  if (opts.isDayZero) {
    btn.textContent = 'Begin for real →';
  } else {
    btn.textContent = lost ? `${opts.bossName || 'Gunnar'} wants a word →` : opts.day < 5 ? 'Next day →' : 'Final results';
  }
  btn.addEventListener('click', () => {
    SFX.play('click');
    if (opts.onContinue) opts.onContinue();
  }, { once: true });
  phase2Bottom.appendChild(btn);

  wrapper.appendChild(phase2Bottom);

  // Scroll to top so nothing is clipped
  const container = document.getElementById('screen-results');
  container.scrollTop = 0;

  // Staggered reveal: your paper → the competitor's points roll up → what it means
  setTimeout(() => {
    phase2Bottom.style.transition = 'opacity 0.5s ease';
    phase2Bottom.style.opacity = '1';
    // Update HUD deficit meter now that results are visible
    if (opts.onPhase2) opts.onPhase2();
  }, settled + 300);
}

/** The competitor's points roll up one by one. Returns after how many ms they stand still. */
function rollScore(el, score) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return 600;
  const start = 700, step = 110;
  el.classList.add('rullar');
  el.textContent = '0';
  for (let i = 1; i <= score; i++) {
    setTimeout(() => {
      el.textContent = i;
      SFX.play(i === score ? 'reveal' : 'tick');
      if (i === score) el.classList.remove('rullar');
    }, start + i * step);
  }
  return start + score * step;
}

/**
 * Build a newspaper card for comparison
 */
function buildPaperCard(label, paperName, headline, score, isYours) {
  const card = document.createElement('div');
  card.className = `results-paper ${isYours ? 'yours' : ''}`;

  const nameEl = document.createElement('div');
  nameEl.className = 'results-paper-name';
  nameEl.textContent = label;

  const paperEl = document.createElement('div');
  paperEl.className = isYours ? 'results-masthead-yours' : 'results-masthead-theirs';
  paperEl.textContent = paperName;

  const headlineEl = document.createElement('div');
  headlineEl.className = 'results-paper-headline';
  headlineEl.textContent = headline;

  const scoreEl = document.createElement('div');
  scoreEl.className = 'results-paper-score';
  scoreEl.textContent = score;

  const scoreLabel = document.createElement('div');
  scoreLabel.className = 'results-paper-label';
  scoreLabel.textContent = 'POINTS';

  card.appendChild(nameEl);
  card.appendChild(paperEl);
  card.appendChild(headlineEl);
  card.appendChild(scoreEl);
  card.appendChild(scoreLabel);
  return card;
}

/**
 * Add a row to the scoring breakdown
 */
function addBreakdownRow(container, label, value, colorClass, isTotal = false) {
  const row = document.createElement('div');
  row.className = `breakdown-row ${isTotal ? 'total' : ''}`;

  const labelEl = document.createElement('span');
  labelEl.textContent = label;

  const valEl = document.createElement('span');
  valEl.className = `breakdown-value ${colorClass}`;
  valEl.textContent = value;

  row.appendChild(labelEl);
  row.appendChild(valEl);
  container.appendChild(row);
}

/**
 * Add the news value row with dots — 4 slots, one point each
 */
function addNewsValueDotRow(container, baseValue) {
  const MAX_DOTS = 4;

  const row = document.createElement('div');
  row.className = 'breakdown-row';

  const labelEl = document.createElement('span');
  labelEl.textContent = 'News value';

  const rightSide = document.createElement('span');
  rightSide.style.cssText = 'display:flex; align-items:center; gap:6px;';

  const dots = document.createElement('span');
  dots.className = 'dot-meter';
  for (let i = 0; i < MAX_DOTS; i++) {
    const dot = document.createElement('span');
    dot.className = 'dot-meter-dot';
    if (i < baseValue) dot.classList.add('filled');
    dots.appendChild(dot);
  }

  const valEl = document.createElement('span');
  valEl.className = 'breakdown-value positive';
  valEl.textContent = `+${baseValue}`;

  rightSide.appendChild(dots);
  rightSide.appendChild(valEl);

  row.appendChild(labelEl);
  row.appendChild(rightSide);
  container.appendChild(row);
}

/**
 * Add a bonus row with dot meter
 * @param {string} label - Row label
 * @param {number} bonus - Actual bonus points
 * @param {number} maxDots - Max number of dots (each = 2 pts)
 */
function addBonusDotRow(container, label, bonus, maxDots, neutral = false) {
  const filledDots = Math.floor(bonus / 2);
  const row = document.createElement('div');
  row.className = 'breakdown-row';

  const labelEl = document.createElement('span');
  labelEl.textContent = label;

  const rightSide = document.createElement('span');
  rightSide.style.cssText = 'display:flex; align-items:center; gap:6px;';

  const dots = document.createElement('span');
  dots.className = 'dot-meter';
  for (let i = 0; i < maxDots; i++) {
    const dot = document.createElement('span');
    dot.className = 'dot-meter-dot';
    if (i < filledDots) {
      dot.classList.add('filled');
    }
    dots.appendChild(dot);
  }

  const valEl = document.createElement('span');
  if (bonus > 0) {
    valEl.className = 'breakdown-value positive';
    valEl.textContent = `+${bonus}`;
  } else {
    valEl.className = neutral ? 'breakdown-value' : 'breakdown-value fail';
    valEl.textContent = neutral ? '0' : '✗';
  }

  rightSide.appendChild(dots);
  rightSide.appendChild(valEl);

  row.appendChild(labelEl);
  row.appendChild(rightSide);
  container.appendChild(row);
}
