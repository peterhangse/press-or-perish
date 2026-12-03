/**
 * a11y.js — small helpers so elements that are clicked with the mouse can also be
 * used from the keyboard (Tab to focus, Enter or Space to activate).
 */
export function keyClickable(el, label) {
  if (!el) return el;
  el.tabIndex = 0;
  el.setAttribute('role', 'button');
  if (label) el.setAttribute('aria-label', label);
  el.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      el.click();
    }
  });
  return el;
}
