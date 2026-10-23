/* ---------- 🏷️ 记忆贴纸：每道题一个代表物 + 一小段动作 + 一句口诀，看一眼就想起这道题 ----------
   Data: p.stk = {sym: [emoji, …1–3], fx: one of STK_FX, cap: "口诀"} (tiyi/sticker/<id>.json).
   Every effect is a few emoji placed in a small stage; CSS moves them (vivid_sticker.css). The resting picture (no motion)
   is the last frame, so with reduced motion, or once the motion has played, the sticker still tells the story. */
const STK_FX = {
  // each piece: [class, which emoji of sym (-1: a drawn shape), text instead of an emoji, if sym is too short: 'r' = reuse the first, or a default]
  meet:    [['a1', 0], ['a2', 1, undefined, 'r'], ['a3', 2]],                                  // two come together, the result pops up
  twins:   [['a1', 0], ['a2', 1, undefined, 'r'], ['a3', 2]],                                  // two of the same, bouncing in turn
  swap:    [['a1', 0], ['a2', 1, undefined, 'r']],                                             // the two change places
  flip:    [['a1', 0], ['a2', 1]],                                                             // turns over like in a mirror
  rain:    [['a1', 0], ['a2 r1', 1, undefined, '💧'], ['a2 r2', 1, undefined, '💧'], ['a2 r3', 1, undefined, '💧']],   // drops fall onto the ground
  climb:   [['st deco', -1], ['a1', 0], ['a2', 1]],                                            // hops up a staircase to the top
  grow:    [['a1', 0], ['a2', 1]],                                                             // gets bigger and bigger
  shrink:  [['a1', 0], ['a2', 1]],                                                             // gets smaller / is taken away
  stack:   [['a1 s1', 0], ['a1 s2', 0], ['a1 s3', 0], ['a2', 1]],                              // pieces drop onto a pile
  march:   [['a1', 0], ['a2', 1, undefined, 'r'], ['a3', 2, undefined, 'r']],                  // walk in a line one after another
  orbit:   [['a1', 0], ['a2', 1, undefined, '⭐']],                                            // one goes round the other
  spin:    [['a1', 0], ['a2', 1]],                                                             // turns around
  split:   [['a1 h1', 0], ['a1 h2', 0], ['a2', 1]],                                            // one breaks into two parts
  scan:    [['a1 c1', 0], ['a1 c2', 0], ['a1 c3', 0], ['a1 c4', 0], ['a2', 1, undefined, '🔍'], ['a3', 2]],          // a looking glass finds one in a row
  spread:  [['a1', 0], ['a2 d1', 1, undefined, 'r'], ['a2 d2', 1, undefined, 'r'], ['a2 d3', 1, undefined, 'r'], ['a2 d4', 1, undefined, 'r']],   // spreads out to the four sides
  chain:   [['a1 k1', 0], ['ar r1', -1, '→'], ['a1 k2', 0], ['ar r2', -1, '→'], ['a1 k3', 0], ['a2', 1]],          // linked one to the next
  branch:  [['ln l1 deco', -1], ['ln l2 deco', -1], ['a1', 0], ['a2 b1', 1, undefined, 'r'], ['a2 b2', 1, undefined, 'r']],   // a parent with two children
  window:  [['a1 w1', 0], ['a1 w2', 0], ['a1 w3', 0], ['a1 w4', 0], ['a1 w5', 0], ['fr deco', -1], ['a2', 1]],   // a frame slides along a row
  zigzag:  [['a1', 0], ['a2', 1, undefined, '🏁']],                                            // walks a winding path to the goal
  pulse:   [['a1', 0], ['a2', 1, undefined, '✅']],                                            // a heartbeat, then a tick
  balance: [['bar deco', -1], ['a1', 0], ['a2', 1, undefined, 'r']],                           // a seesaw comes level
  door:    [['a3', 2, undefined, '🚪'], ['a1', 0], ['a2', 1, undefined, 'r']],                 // goes in one side, something comes out the other
  jump:    [['a2 p1', 1, undefined, '🪨'], ['a2 p2', 1, undefined, '🪨'], ['a2 p3', 1, undefined, '🪨'], ['a1', 0]],    // hops from stone to stone
  sort:    [['a1 z1', 0], ['a1 z2', 0], ['a1 z3', 0]],                                         // big and small line up in order
  bits:    [['bt t1', -1, '0'], ['bt t2', -1, '1'], ['bt t3', -1, '1'], ['bt t4', -1, '0'], ['a1', 0]]               // ones and zeros flip
};
function stkStage(st, size){
  const fx = STK_FX[st && st.fx] ? st.fx : 'pulse', sym = (st && Array.isArray(st.sym) && st.sym.length ? st.sym : ['❓']);
  const piece = p => p[2] !== undefined ? p[2] : p[1] < 0 ? '' : p[1] < sym.length ? sym[p[1]] : p[3] === 'r' ? sym[0] : (p[3] || '');
  return '<span class="stk ' + (size || 'big') + ' fx-' + fx + '" aria-hidden="true">' + STK_FX[fx].map(p =>
    '<i class="' + p[0] + '">' + esc(piece(p)) + '</i>').join('') + '</span>';
}
/** the sticker beside the problem's title: it plays a few times when the problem opens; a click plays it again */
function stkHTML(p){
  const st = p.stk;
  if (!st) return '';
  return '<button type="button" class="stk-tile" title="点一下再动一次" aria-label="记忆贴纸：' + esc(st.cap || '') + '">' + stkStage(st, 'big') +
    '<span class="stk-cap">' + esc(st.cap || '') + '</span></button>';
}
/** the small one in the list: just the first two pieces, no motion */
function stkMini(p){
  const st = p.stk;
  return st && Array.isArray(st.sym) && st.sym.length ? '<span class="stk-mini" title="' + esc(st.cap || '') + '" aria-hidden="true">' + esc(st.sym.slice(0, 2).join('')) + '</span>' : '';
}
function stkPlay(tile){
  const s = tile && tile.querySelector('.stk');
  if (!s) return;
  s.classList.remove('play');
  void s.offsetWidth;                     // restart the CSS animations
  s.classList.add('play');
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const t = e.target.closest && e.target.closest('.stk-tile');
  if (t) stkPlay(t);
});
