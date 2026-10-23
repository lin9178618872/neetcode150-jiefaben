/* ---------- 🤔 为什么是这个答案：每张 🍼/🧩/🔀/🏢 卡片的例子，点一下让 Claude 用小学生的话讲这个例子 ----------
   The user (2026-10-11) could not see why an example gives its answer (minChanges([1,2,3,2,5]) → 1); first on demand, then
   (they may not keep a Claude plan) written ahead for every example: card.why[i] (tiyi/exwhy) is shown at once, offline too;
   only an example without one asks Claude. One button after each example; the answer appears under it, streamed, and is
   kept in this browser (ls 'exwhy.<id>.<lv>.<i>'), so a second look costs nothing. It asks through the same callModel as
   💬 问 Claude: the published page uses the viewer's Claude (sample), the offline copy the API key set in 问 Claude. */
const EXWHY = {busy: null};
function exWhyBtn(){ return '<button type="button" class="exwhy-b" aria-expanded="false" title="让 Claude 用小学生的话讲讲：这个例子为什么是这个答案">🤔 为什么？</button>'; }
function exWhyKey(p, lv, i){ return 'exwhy.' + p.id + '.' + lv + '.' + i; }
function exWhyPrompt(p, m, lv, t){
  const L = MINI_LV[lv] || {name: '题目'};
  return [
    '这是一道编程练习题（' + L.name + '），它是从 LeetCode「' + (p.cn ? p.name + ' ' + p.cn : p.name || p.id) + '」改出来的。',
    m.was ? '原题是：' + m.was + '；这道题改成：' + m.now + '。' : '',
    m.q ? '面试官追问：' + m.q : '',
    '题目：' + m.title + '。' + m.ask,
    '例子：' + miniCall(m, t) + ' → ' + pyRepr(t.out),
    '参考答案代码（只用来核对答案，不要讲代码）：\n```python\n' + (m.code || '') + '\n```',
    '请讲：为什么这个例子的答案是 ' + pyRepr(t.out) + '？'
  ].filter(Boolean).join('\n');
}
const EXWHY_SYS = '你是给刚学编程的小学生讲题的老师。只讲题目意思和这个例子为什么得到这个答案，不讲代码怎么写。' +
  '先用一句话说清楚题目要什么，再拿例子里的数一步一步算给他看（可以用编号的小步骤或列表），最后一句说「所以答案是 …」。' +
  '用简体中文，短句，不超过 220 字；数字和名字用 `反引号` 标出来。';
function exWhyShow(box, text, note, own){
  box.hidden = false;
  box.innerHTML = '<div class="exwhy-h">' + (own ? '📝 例子讲解' : '🤔 为什么是这个答案<span class="exwhy-by">Claude 讲的，仅供参考</span>') + '</div>' +
    (text ? '<div class="exwhy-t">' + md(text) + '</div>' : note ? '' : '<div class="exwhy-t"><p class="exwhy-wait">Claude 正在想…</p></div>') + (note ? '<p class="exwhy-note">' + esc(note) + '</p>' : '');
}
async function exWhy(btn){
  const card = btn.closest('.mini'), row = btn.closest('.mini-ex'), box = row && row.nextElementSibling, p = curP();
  if (!card || !box || !box.classList.contains('exwhy') || !p) return;
  const lv = miniLvOf(card), m = miniOf(p, card), i = [...card.querySelectorAll('.mini-ex')].indexOf(row), t = m && (m.tests || [])[i];
  if (!t) return;
  if (!box.hidden && !EXWHY.busy) { box.hidden = true; btn.setAttribute('aria-expanded', 'false'); return; }   // 再点一下：收起
  btn.setAttribute('aria-expanded', 'true');
  if (m.why && m.why[i]) { exWhyShow(box, m.why[i], '', true); return; }      // written ahead (tiyi/exwhy): no Claude needed
  const key = exWhyKey(p, lv, i), kept = ls.get(key, null);
  if (kept) { exWhyShow(box, kept); return; }
  if (EXWHY.busy) return;
  if (!providerReady()) {
    exWhyShow(box, '', IN_ARTIFACT ? (ASK.err || '这个页面现在还不能使用 Claude：刷新页面，在弹出的提示里允许使用 Claude 就可以了。')
      : '离线版要先在下面「💬 问 Claude」里设置好 API Key，这个按钮才能用。（网上那份不用设置。）');
    return;
  }
  EXWHY.busy = key; btn.disabled = true;
  exWhyShow(box, '');
  let text = '', note = '';
  try {
    const r = await callModel(EXWHY_SYS, [{role: 'user', content: exWhyPrompt(p, m, lv, t)}],
      {signal: new AbortController().signal, tier: ASK.tier, onText: s => { text = s; if (box.isConnected) exWhyShow(box, s); }});
    text = r.text;
    if (text.trim()) ls.set(key, text);
  } catch (e) {
    const code = (e && e.code) || 'upstream_error';
    text = (e && e.text) || text;
    note = (text ? '（讲到一半断了）' : '') + errMsg(e);
    if (ASK.provider === 'claude' && ASK_OFF[code]) { ASK.state = 'off'; ASK.err = ASK_ERR[code]; }
  }
  EXWHY.busy = null; btn.disabled = false;
  if (box.isConnected) exWhyShow(box, text, note);
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.exwhy-b');
  if (b) exWhy(b);
});
