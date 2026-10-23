/* ---------- 🧒 v118 动画小学生版 (the user: 「把所有动画变成新手友好版，甚至小学生都能看懂」, chose A + B):
   every animation (▶ 运行动画, 🎬 答案动画, the line 🎬, ⭐ 的代码例子) names each variable by its Chinese nickname
   (written per card by agents, tiyi/vnick → card.nick) — 「记事本 seen」「好朋友 diff」 — and asks each if / while as a
   question with the real numbers: 「❓ 好朋友 diff（4）在记事本 seen 里吗？→ 不是 ❌，跳过里面的代码」.
   VNICK = the nickname map of the card being drawn, set by each animation before it draws. ---------- */
let VNICK = null;
function vnNick(n){ return VNICK && typeof n === 'string' && VNICK[n] ? VNICK[n] : ''; }
/** a name in a sentence: 「<b>记事本</b> seen」 */
function vnB(n){ const k = vnNick(n); return k ? '<b class="vn">' + esc(k) + '</b> <b class="vn-c">' + esc(n) + '</b>' : '<b>' + esc(n) + '</b>'; }
/** a name on a variable's box: the nickname above, the code name under it */
function vnLab(n){ const k = vnNick(n); return k ? '<span class="vn-k">' + esc(k) + '</span><span class="vn-c">' + esc(n) + '</span>' : esc(n); }
function vnCode(n, rest){ const k = vnNick(n); return (k ? '<b class="vn">' + esc(k) + '</b> ' : '') + '<code>' + esc(n) + (rest || '') + '</code>'; }
function kidVal(v){ return v === true ? '是' : v === false ? '不是' : v === null ? '空的' : shortVal(v); }
/** split s at the top-level occurrences of sep (outside brackets and quotes) */
function topSplit(s, sep){
  const out = [];
  let depth = 0, q = null, last = 0;
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (q) { if (ch === '\\') i++; else if (ch === q) q = null; continue; }
    if (ch === '"' || ch === "'") { q = ch; continue; }
    if ('([{'.indexOf(ch) >= 0) depth++;
    else if (')]}'.indexOf(ch) >= 0) depth--;
    else if (depth === 0 && s.startsWith(sep, i)) { out.push(s.slice(last, i)); i += sep.length - 1; last = i + 1; }
  }
  out.push(s.slice(last));
  return out;
}
/** one side of a comparison in words, with its value now when it is a plain one */
function kidSide(x, state){
  x = x.trim();
  const show = v => v !== undefined && isPrim(v) ? '（' + esc(kidVal(v)) + '）' : '';
  if (/^[A-Za-z_]\w*$/.test(x)) {
    if (x === 'None') return '空';
    if (x === 'True' || x === 'False') return x === 'True' ? '是' : '不是';
    return vnCode(x) + show(state[x]);
  }
  if (/^-?\d+(\.\d+)?$/.test(x) || /^(['"]).*\1$/.test(x)) return '<code>' + esc(x) + '</code>';
  let m = /^([A-Za-z_]\w*)\[([A-Za-z_]\w*|-?\d+)\]$/.exec(x);
  if (m) {
    const l = listOf(state[m[1]]), j = /^-?\d+$/.test(m[2]) ? +m[2] : state[m[2]];
    const v = l && typeof j === 'number' ? l.items[j < 0 ? l.items.length + j : j] : undefined;
    return vnCode(m[1], '[' + m[2] + ']') + show(v);
  }
  m = /^len\(([A-Za-z_]\w*)\)$/.exec(x);
  if (m) {
    const v = state[m[1]], l = listOf(v), n = typeof v === 'string' ? v.length : l ? l.items.length : undefined;
    return vnCode(m[1]) + ' 的长度' + (n !== undefined ? '（' + n + '）' : '');
  }
  return '<code>' + esc(x) + '</code>';
}
const KID_OPS = [[' not in ', (a, b) => a + ' 不在 ' + b + ' 里'], [' in ', (a, b) => a + ' 在 ' + b + ' 里'],
  [' is not ', (a, b) => b === '空' ? a + ' 不是空的' : a + ' 不是 ' + b], [' is ', (a, b) => b === '空' ? a + ' 是空的' : a + ' 是 ' + b],
  ['==', (a, b) => a + ' 等于 ' + b], ['!=', (a, b) => a + ' 不等于 ' + b], ['<=', (a, b) => a + ' 小于或等于 ' + b],
  ['>=', (a, b) => a + ' 大于或等于 ' + b], ['<', (a, b) => a + ' 比 ' + b + ' 小'], ['>', (a, b) => a + ' 比 ' + b + ' 大']];
const KID_CMP = {'==': (a, b) => a + ' 等于 ' + b, '!=': (a, b) => a + ' 不等于 ' + b, '<=': (a, b) => a + ' 小于或等于 ' + b,
  '>=': (a, b) => a + ' 大于或等于 ' + b, '<': (a, b) => a + ' 比 ' + b + ' 小', '>': (a, b) => a + ' 比 ' + b + ' 大'};
const KID_REV = {'==': '==', '!=': '!=', '<=': '>=', '>=': '<=', '<': '>', '>': '<'};
/** [operand, op, operand, …] at the top-level comparison operators (not ->, <<, >>) */
function cmpSplit(s){
  const out = [];
  let depth = 0, q = null, last = 0;
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (q) { if (ch === '\\') i++; else if (ch === q) q = null; continue; }
    if (ch === '"' || ch === "'") { q = ch; continue; }
    if ('([{'.indexOf(ch) >= 0) { depth++; continue; }
    if (')]}'.indexOf(ch) >= 0) { depth--; continue; }
    if (depth) continue;
    const two = s.substr(i, 2);
    let op = null;
    if (['<=', '>=', '==', '!='].includes(two)) op = two;
    else if ((ch === '<' || ch === '>') && s[i + 1] !== ch && s[i - 1] !== ch && s[i - 1] !== '-') op = ch;
    if (op) { out.push(s.slice(last, i).trim(), op); i += op.length - 1; last = i + 1; }
  }
  out.push(s.slice(last).trim());
  return out.some(x => x === '') ? [s] : out;
}
/** a condition as a statement a child can check, or null when it is too tangled to say simply */
function kidStmt(c, state){
  c = c.trim();
  while (/^\(.*\)$/.test(c) && topSplit(c.slice(1, -1), ')').length === 1) c = c.slice(1, -1).trim();
  for (const [sep, word] of [[' and ', '，并且 '], [' or ', '，或者 ']]) {
    const parts = topSplit(c, sep);
    if (parts.length > 1) { const ss = parts.map(x => kidStmt(x, state)); return ss.every(Boolean) && ss.length <= 5 ? ss.join(word) : null; }
  }
  let m = /^not\s+(.+)$/.exec(c);
  if (m) {
    const x = m[1].trim(), inner = /^[A-Za-z_]\w*$/.test(x) ? null : kidStmt(x, state);
    if (inner) return '不是「' + inner + '」';
    if (!/^[A-Za-z_][\w.]*$/.test(x) && !/^[A-Za-z_]\w*\[[^\]]+\]$/.test(x)) return null;
    const v = /^[A-Za-z_]\w*$/.test(x) ? state[x] : undefined;
    return kidSide(x, state) + (typeof v === 'boolean' ? ' 是「不是」' : ' 是空的（或者是 0）');
  }
  for (const [sep, say] of KID_OPS.slice(0, 4)) {                         // in / not in / is / is not
    const parts = topSplit(c, sep);
    if (parts.length !== 2 || !parts[0].trim() || !parts[1].trim()) continue;
    if (cmpSplit(parts[0]).length > 1 || cmpSplit(parts[1]).length > 1) return null;
    return say(kidSide(parts[0], state), kidSide(parts[1], state));
  }
  const cs = cmpSplit(c);
  if (cs.length === 3) return KID_CMP[cs[1]](kidSide(cs[0], state), kidSide(cs[2], state));
  if (cs.length === 5) {                                                   // 0 <= nr < rows: nr 大于或等于 0，而且比 rows 小
    const b = kidSide(cs[2], state);
    return KID_CMP[KID_REV[cs[1]]](b, kidSide(cs[0], state)) + '，而且 ' + KID_CMP[cs[3]](b, kidSide(cs[4], state));
  }
  if (cs.length > 1) return null;
  m = /^(.+)\.(isdigit|isalpha|islower|isupper|isalnum|isspace)\(\)$/.exec(c);
  if (m && /^[A-Za-z_][\w.]*(\[[^\]]+\])*$/.test(m[1])) return kidSide(m[1], state) + ' 是' + {isdigit: '数字', isalpha: '字母', islower: '小写字母', isupper: '大写字母', isalnum: '字母或数字', isspace: '空格'}[m[2]];
  if (/^[A-Za-z_][\w.]*$/.test(c) || /^[A-Za-z_]\w*(\[[^\]]+\])+$/.test(c) || /^len\(\w+\)$/.test(c)) {
    const v = /^[A-Za-z_]\w*$/.test(c) ? state[c] : undefined;
    return kidSide(c, state) + (typeof v === 'boolean' ? ' 是「是」' : ' 里有东西（不是空的，也不是 0）');
  }
  return null;
}
/** 「❓ …吗？→ 是 ✅，…」 for an if / while that was just checked (yes = the run went inside) */
function kidAsk(cond, state, yes, kw){
  const q = kidStmt(cond, state);
  if (!q) return null;
  const then = kw === 'while' ? (yes ? '再转一圈' : '不转了，循环结束') : (yes ? '进去做里面的代码' : '跳过里面的代码');
  return '问：' + q + '吗？→ <b class="' + (yes ? 'kid-yes' : 'kid-no') + '">' + (yes ? '是 ✅' : '不是 ❌') + '</b>，' + then;
}
