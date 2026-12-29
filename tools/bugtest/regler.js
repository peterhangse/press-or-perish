/* Reglerna som alltid ska gälla. Körs i sidan efter varje steg och svarar med en lista av brott. */
window.__regler = (() => {
  const syns = (e) => { if (!e || !e.isConnected) return false; const r = e.getBoundingClientRect(), s = getComputedStyle(e); if (r.width < 2 || r.height < 2 || s.visibility === 'hidden' || s.display === 'none') return false; for (let n = e; n && n !== document; n = n.parentElement) if (+getComputedStyle(n).opacity < .15) return false; return true; };
  const namn = (e) => (e.id ? '#' + e.id : e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/)[0] : e.tagName.toLowerCase());
  const KNAPP = 'button,a[href],[role=button],.lead-card,.question-btn,input';
  const knappar = () => [...document.querySelectorAll(KNAPP)].filter((e) => syns(e) && !e.disabled && !e.closest('[aria-hidden=true],[inert]') && getComputedStyle(e).pointerEvents !== 'none');
  let forra = null; // minne mellan stegen
  function kolla() {
    const fel = [], F = (regel, t) => fel.push(regel + ': ' + t); const skarm = [...document.querySelectorAll('.screen.active')].map((e) => e.id);
    if (skarm.length !== 1) F('en skärm', skarm.join(',') || 'ingen');
    const s = skarm[0], D3 = document.documentElement.classList.contains('i3d'), T = (q, r = document) => r.querySelector(q)?.textContent?.trim() ?? null;
    // Skräp i texten
    const txt = document.getElementById('game-canvas').innerText + document.getElementById('hud-bar').innerText; const skrap = txt.match(/undefined|NaN|\[object|\{name\}|null\b|Infinity|�/); if (skrap) F('skräptext', skrap[0] + ' i ' + txt.slice(Math.max(0, skrap.index - 30), skrap.index + 30).replace(/\s+/g, ' '));
    // Knappar som syns ska gå att trycka på
    const upplast = !!document.querySelector('.tangenter,.vila,.flyin-backdrop,.achievements-panel.open,.highscore-overlay,.name-prompt-overlay,[class*=overlay]:not(.achievement-unlock-overlay)');
    for (const e of knappar()) { if (e.closest('.tangenter')?.getAnimations().some(a => a.playState === 'running')) continue; const r = e.getBoundingClientRect(); if (e.closest('.interview-dialogue,.desk-leads') && D3 && !document.documentElement.classList.contains('pek')) continue; const x = r.left + r.width / 2, y = r.top + r.height / 2; if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) { const sc = e.closest('[style*=overflow],.achievements-panel,.screen'); if (!(sc && sc.scrollHeight > sc.clientHeight + 4)) F('knapp utanför skärmen', namn(e)); continue; }
      const t = document.elementFromPoint(x, y); if (t && t !== e && !e.contains(t) && !t.contains(e) && !upplast) F('täckt knapp', namn(e) + ' av ' + namn(t)); }
    // Avklippt text
    for (const q of ['.results-paper-headline', '.interview-story-title', '.question-text', '.lead-headline', '.lead-text', '.lead-npc', '.npc-title', '.npc-expression-hint', '.desk-investigate-btn', '.boss-bubble', '.dialogue-line', '.feedback-line', '.notesheet-text', '.transition-hint', '.gameover-epilogue']) for (const e of document.querySelectorAll(q)) { if (!syns(e)) continue; const c = getComputedStyle(e); if (/hidden|clip/.test(c.overflowY + c.overflowX) && (e.scrollHeight > e.clientHeight + 3 || e.scrollWidth > e.clientWidth + 3) && !(D3 && q === '.notesheet-text')) F('avklippt text', q + ' "' + e.textContent.slice(0, 40) + '"'); }
    // Sista svaret och omdömet ska synas när intervjun är klar
    if (s === 'screen-interview' && document.querySelector('.interview-questions .btn-paper') && !document.querySelector('.typewriter-cursor')) { const d = document.querySelector('.interview-dialogue'), l = d?.lastElementChild; if (l) { const a = l.getBoundingClientRect(), b = d.getBoundingClientRect(); if (a.bottom > b.bottom + 3) F('svaret döljs', namn(l) + ' ' + Math.round(a.bottom - b.bottom) + ' px "' + l.textContent.slice(0, 30) + '"'); } }
    // Anteckningarna ska inte täckas av andra knappar
    const nota = [...document.querySelectorAll('.notesheet-item')].filter(syns); for (const k of document.querySelectorAll('.mute-btn,.achievements-btn')) if (syns(k)) { const a = k.getBoundingClientRect(); for (const n of nota) { const b = n.getBoundingClientRect(); if (a.left < b.right - 2 && a.right > b.left + 2 && a.top < b.bottom - 2 && a.bottom > b.top + 2) { F('täckta anteckningar', namn(k)); break; } } }
    // Bordet
    if (s === 'screen-desk') { const k = [...document.querySelectorAll('.lead-card')], h = k.map((e) => T('.lead-headline', e)); if (k.length && k.length !== 8 && k.length !== 3) F('antal tips', k.length); if (new Set(h).size !== h.length) F('dubbla tips', h.join('|')); for (const e of k) { if (!T('.lead-npc', e) || !T('.lead-text', e)) F('tomt tips', T('.lead-headline', e)); } }
    // Kvällens räkning
    if (s === 'screen-results') { const rad = Object.fromEntries([...document.querySelectorAll('.breakdown-row')].map((r) => [r.firstElementChild.textContent.trim(), r.querySelector('.breakdown-value')?.textContent.trim()])); const tal = (v) => (v == null ? null : /✗|^0$/.test(v) ? 0 : /MAXED/.test(v) ? 13 : parseInt(v)); const N = tal(rad['News value']), A = tal(rad.Approach), U = tal(rad['Follow-up']), S = tal(rad['Your total']);
      if ([N, A, U, S].every((x) => x != null) && N + A + U !== S) F('räkning', `${N}+${A}+${U}≠${S}`);
      const p = [...document.querySelectorAll('.results-paper-score')].map((e) => parseInt(e.textContent)); if (p.length === 2 && !document.querySelector('.results-paper-score.rullar')) { const d = tal(rad["Today's change"]); if (d !== p[0] - p[1]) F('räkning', `${p[0]}-${p[1]}≠${d}`); if (S !== p[0]) F('räkning', `summa ${S} men tidningen visar ${p[0]}`); const v = [...document.querySelectorAll('.results-deficit-value')].map((e) => parseInt(e.textContent)); if (v.length === 2 && !/TRIAL/.test(T('.results-title') || '') && v[0] + d !== v[1]) F('räkning', `underskott ${v[0]}+${d}≠${v[1]}`); } }
    // Sparfilen
    try { const f = JSON.parse(localStorage.getItem('pop_save') || 'null'); if (f) { if (!(f.day >= 1 && f.day <= 5)) F('sparfil', 'dag ' + f.day); if (f.dayHistory.length !== f.day - 1) F('sparfil', `dag ${f.day} men ${f.dayHistory.length} dagar i historiken`); const sum = f.dayHistory.reduce((a, d) => a + d.points - d.competitorScore, 0); if (f.dayHistory.every((d) => d.points != null && d.storyId !== 'x') && sum !== f.deficit) F('sparfil', `underskott ${f.deficit} men dagarna ger ${sum}`); if (new Set(f.usedStoryIds).size !== f.usedStoryIds.length) F('sparfil', 'samma story två gånger'); if (f.deficit <= -10) F('sparfil', 'sparad fast tidningen är nedlagd'); } } catch (e) { F('sparfil', String(e)); }
    // Sidled
    if (document.documentElement.scrollWidth > innerWidth + 1) F('sidan går att dra i sidled', document.documentElement.scrollWidth + '>' + innerWidth);
    return { fel, skarm: s, knappar: knappar().length };
  }
  return { kolla, knappar, syns, namn };
})();
