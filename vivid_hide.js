/* ---------- 隐藏 / 显示：🧩 热身小题 和 🔀 一题多变的两道变形题 (the user asked, 2026-10-10: two buttons, hidden by default) ----------
   The whole card goes (everything on it), not a part. One choice for every problem, remembered (ls 'hideMini2' / 'hideVary'; 热身小题 shown by default since v96);
   where the card was, a row with the button stays. The 🏢 大厂面试追问 (lv-v2) is not one of the two and stays. */
// v96: the user asked for the 🧩 热身小题 SHOWN by default (变形题 stay hidden): its choice moved to a new key 'hideMini2',
// so every browser starts shown again whatever 'hideMini' said
const HIDE = {mini: ls.get('hideMini2', false) === true, vary: ls.get('hideVary', true) !== false};
const HIDE_NAME = {mini: '🧩 热身小题', vary: '🔀 两道变形题'};
function hideLabel(k){ return (HIDE[k] ? '显示 ' : '隐藏 ') + HIDE_NAME[k]; }
function hideBar(k, note){
  return '<div class="hide-bar hb-' + k + '"><button type="button" class="hide-b" data-hide="' + k + '" aria-pressed="' + String(!HIDE[k]) + '">' + hideLabel(k) + '</button>' +
    '<span class="hide-note" data-hide="' + k + '"' + (HIDE[k] ? '' : ' hidden') + '>' + note + '</span></div>';
}
function hideApply(){
  const r = document.documentElement;
  r.classList.toggle('hide-mini', HIDE.mini);
  r.classList.toggle('hide-vary', HIDE.vary);
  document.querySelectorAll('.hide-b').forEach(b => { const k = b.dataset.hide; b.textContent = hideLabel(k); b.setAttribute('aria-pressed', String(!HIDE[k])); });
  document.querySelectorAll('.hide-note').forEach(n => { n.hidden = !HIDE[n.dataset.hide]; });
}
if (typeof document !== 'undefined') {
  hideApply();
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.hide-b');
    if (!b) return;
    const k = b.dataset.hide;
    HIDE[k] = !HIDE[k];
    ls.set(k === 'mini' ? 'hideMini2' : 'hideVary', HIDE[k]);
    hideApply();
  });
}
