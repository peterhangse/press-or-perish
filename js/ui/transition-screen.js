/**
 * TRANSITION SCREEN — Day header with fade-in animations
 */

import { finger } from './touch.js';
import * as SFX from '../engine/sfx-engine.js';
import * as Rum from '../rum.js';
import { getDeficitColor } from './components.js';
import { keyClickable } from './a11y.js';

const DAY_NAMES = ['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY'];
const DAY_DATES = [
  'November 11, 1974',
  'November 12, 1974',
  'November 13, 1974',
  'November 14, 1974',
  'November 15, 1974',
];

/**
 * Show day transition
 * @param {number} day - Day number (0 for tutorial, 1-5 for game)
 * @param {number} deficit - Current deficit
 * @param {Function} onDone - Called after transition completes
 * @param {Object} [extraOpts] - Extra options like customTitle, customSubtitle, dates, bossName, townConfig
 */
export function show(day, deficit, onDone, extraOpts = {}) {
  Rum.stad(extraOpts.townConfig?.id);
  const container = document.getElementById('screen-transition');
  container.innerHTML = '';

  // Apply town-specific CSS class
  container.classList.remove('town-smastad', 'town-industristad', 'town-kuststad');
  if (extraOpts.townConfig?.cssClass) {
    container.classList.add(extraOpts.townConfig.cssClass);
  }

  // Custom title/subtitle for town transitions
  if (extraOpts.customTitle) {
    const customTitleEl = document.createElement('div');
    customTitleEl.className = 'transition-day';
    customTitleEl.textContent = extraOpts.customTitle;
    container.appendChild(customTitleEl);

    if (extraOpts.customSubtitle) {
      const customSubEl = document.createElement('div');
      customSubEl.className = 'transition-mood';
      customSubEl.style.marginTop = '12px';
      customSubEl.textContent = extraOpts.customSubtitle;
      container.appendChild(customSubEl);
    }

    const hint = document.createElement('div');
    hint.className = 'transition-hint';
    hint.textContent = finger() ? 'Tap anywhere to continue' : 'Click or press Enter to continue';
    container.appendChild(hint);

    SFX.play('ambientTick');
    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      container.removeEventListener('click', finish);
      if (onDone) onDone();
    };
    container.addEventListener('click', finish);
    keyClickable(container, 'Continue');
    container.focus({ preventScroll: true });
    setTimeout(finish, 5000);
    return;
  }

  // Day number
  const dayNum = document.createElement('div');
  dayNum.className = 'transition-day';
  dayNum.textContent = day === 0 ? 'YOUR FIRST DAY' : `DAY ${day}`;
  container.appendChild(dayNum);

  // Day name
  const dayName = document.createElement('div');
  dayName.className = 'transition-day-name';
  dayName.textContent = day === 0 ? 'MONDAY' : (DAY_NAMES[day - 1] || '');
  container.appendChild(dayName);

  // Date — use town dates if available
  const tc = extraOpts.townConfig;
  const townDates = tc?.dates || DAY_DATES;
  const dayZeroDate = tc?.dayZeroDate || 'November 10, 1974';

  const date = document.createElement('div');
  date.className = 'transition-date';
  date.textContent = day === 0 ? dayZeroDate : (townDates[day - 1] || '');
  container.appendChild(date);

  // Deficit display (hidden on day 1)
  if (day > 1) {
    const deficitEl = document.createElement('div');
    deficitEl.className = 'transition-deficit';

    const defLabel = document.createElement('span');
    defLabel.className = 'transition-deficit-label';
    defLabel.textContent = 'Deficit: ';

    const defValue = document.createElement('span');
    defValue.className = 'transition-deficit-value';
    defValue.textContent = deficit;
    defValue.style.color = getDeficitColor(deficit);

    deficitEl.appendChild(defLabel);
    deficitEl.appendChild(defValue);
    container.appendChild(deficitEl);
  }

  // Mood text
  const mood = document.createElement('div');
  mood.className = 'transition-mood';
  mood.textContent = getMoodText(day, deficit);
  container.appendChild(mood);

  // What today takes. The competitor is never a surprise, so a lost week is lost on the choices.
  const stake = day > 0 && extraOpts.stake;
  const danger = stake && deficit <= -7;
  if (stake) {
    const el = document.createElement('div');
    el.className = `transition-stake${danger ? ' danger' : ''}`;
    el.textContent = getStakeText(stake);
    container.appendChild(el);
  }

  // Click to skip hint
  const hint = document.createElement('div');
  hint.className = 'transition-hint';
  hint.textContent = finger() ? 'Tap anywhere to continue' : 'Click or press Enter to continue';
  container.appendChild(hint);

  // Auto-advance, or click to skip
  SFX.play(danger ? 'tension' : 'ambientTick');
  let done = false;
  const finish = () => {
    if (done) return;
    done = true;
    container.removeEventListener('click', finish);
    if (onDone) onDone();
  };
  container.addEventListener('click', finish);
  keyClickable(container, 'Continue');
  container.focus({ preventScroll: true });
  setTimeout(finish, stake ? 6500 : 3000);
}

/** One or two short sentences: what the rival will print, and what that takes */
function getStakeText({ safe, chance, range, max, rival }) {
  const them = `${rival} will score ${range.min}–${range.max} today.`;
  if (safe < 2) return them;
  if (safe <= max) return `${them} You need ${safe} to be sure you keep your job.`;
  return `${them} Nothing is safe today. Below ${chance} and you are out.`;
}

/**
 * Get mood text based on day and deficit
 */
function getMoodText(day, deficit) {
  if (day === 0) return 'Time to show them what you\'ve got.';
  if (day === 1) return 'A fresh start.';
  if (deficit <= -7) return day === 5 ? 'One last front page.' : 'This could be your last day.';
  if (deficit <= -4) return 'The pressure builds. The competition leads.';
  if (deficit > 0) return 'You\'re ahead. Keep it up.';
  return 'Another day. Another chance.';
}
