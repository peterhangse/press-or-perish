/**
 * RUM — hooks for the 3D version. In 2D they do nothing at all.
 *
 * The game calls these functions at the moments when a room could react. The page
 * 3d/index.html swaps this file for 3d/js/rummet.js through its import map, so both
 * versions run the same game code, texts and rules. A new hook has to be added in both files.
 */
const nothing = () => {};

/** true in the 3D version */
export const aktiv = false;
/** Resolves when the rooms are ready */
export const klar = Promise.resolve();

export const skala = nothing;     // fit the game to the window
export const skarm = nothing;     // (screenId) a screen is shown
export const stad = nothing;      // (townId) which town we are in
export const steg = nothing;      // (step, sequence) one step of an opening or a farewell
export const bord = nothing;      // (leads, day, bossNote, container) the leads are on the desk
export const intervju = nothing;  // (story, npc) an interview begins
export const fragad = nothing;    // (archetype) the player has asked a question
export const uttryck = nothing;   // (expression) the source changes expression
export const prat = nothing;      // (0-1) mouth movement while text is typed
export const kvall = nothing;     // (results) the evening
export const chef = nothing;      // (text) the editor says something
export const replik = () => Promise.resolve(null); // (text) voice for an interview line, or null
export const slut = () => '';     // (survived, deficit, name) what the editor says on the last evening
