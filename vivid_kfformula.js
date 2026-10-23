/* ---------- 🧮 公式化 (v109): the user wants every ★ line also as a plain formula, like c[i] = a[i] + b[j] ----------
   Made here from the line itself, no data: names become letters in the order they first appear — the ones used as positions
   inside [ ] become i, j, k …, the others a, b, c …; Python words, built-ins, numbers, strings, .methods and .fields stay. */
const KF_KEEP = new Set(('if elif else for while in not and or is None True False return def class lambda break continue pass del with as ' +
  'import from yield global nonlocal try except finally raise assert self len max min range enumerate sum abs sorted list dict set ' +
  'int str float zip map filter any all print reversed tuple bool ord chr divmod pow round isinstance type iter next heapq ' +
  'collections deque Counter defaultdict OrderedDict math bisect inf float functools lru_cache cache itertools heappush heappop ' +
  'heapify heappushpop nlargest nsmallest bisect_left bisect_right gcd lcm sqrt log2 ceil floor comb perm string ascii_lowercase List Optional').split(' '));
function kfFormula(line){
  const toks = [], re = /("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\d+(?:\.\d+)?|[A-Za-z_]\w*|\S)/g;
  let m;
  while ((m = re.exec(line))) toks.push({t: m[0], at: m.index});
  const T = k => (toks[k] || {}).t;
  const isName = k => /^[A-Za-z_]\w*$/.test(T(k)) && !KF_KEEP.has(T(k)) && T(k - 1) !== '.' && !/^[A-Z]/.test(T(k));
  // the role of each name: called → f g h; used as a position inside [ ] (or the loop variable of range) → i j k; else a b c
  let depth = 0;
  const role = new Map(), idx = new Set(), call = new Set();
  const ranged = /\bfor\s+(\w+)\s+in\s+(?:reversed\()?range\(/.exec(line);
  if (ranged) idx.add(ranged[1]);
  toks.forEach((x, k) => {
    if (x.t === '[') depth++;
    else if (x.t === ']') depth = Math.max(0, depth - 1);
    else if (isName(k)) {
      if (!role.has(x.t)) role.set(x.t, 'a');
      if (T(k + 1) === '(') call.add(x.t);
      else if (depth > 0 && T(k + 1) !== '[' && T(k + 1) !== '.') idx.add(x.t);
    }
  });
  const box = new Set(toks.filter((x, k) => isName(k) && (T(k + 1) === '[' || T(k + 1) === '.')).map(x => x.t));   // a list / dict / object
  for (const n of role.keys()) role.set(n, call.has(n) ? 'f' : idx.has(n) && !box.has(n) ? 'i' : 'a');
  if (!role.size) return null;
  const used = new Set(toks.filter(x => /^[A-Za-z_]\w*$/.test(x.t) && !role.has(x.t)).map(x => x.t));
  const pool = {a: 'abcdemnpqrsuvw'.split(''), i: 'ijktxyz'.split(''), f: 'fgh'.split('')};
  const map = new Map(), taken = new Set(used);
  for (const [n, r] of role) if (n.length === 1 && pool[r].includes(n) && !taken.has(n)) { map.set(n, n); taken.add(n); }
  for (const [n, r] of role) {
    if (map.has(n)) continue;
    const L = pool[r].find(c => !taken.has(c) && !role.has(c));
    if (!L) return null;
    map.set(n, L); taken.add(L);
  }
  const changed = [...map].filter(([n, l]) => n !== l);
  if (!changed.length || (map.size < 2 && !/[\[(.]/.test(line))) return null;
  let out = '', pos = 0;
  toks.forEach((x, k) => { if (isName(k) && map.get(x.t) !== x.t) { out += line.slice(pos, x.at) + map.get(x.t); pos = x.at + x.t.length; } });
  out += line.slice(pos);
  return {f: out, legend: changed.map(([n, l]) => l + ' = ' + n)};
}
function kfFormulaHTML(line){
  const r = kfFormula((line || '').trim());
  if (!r) return '';
  return '<div class="kf-fx"><span class="kf-exk">🧮 公式</span><code>' + hlLine(r.f, 'py') + '</code><span class="kf-leg">' + r.legend.map(esc).join('，') + '</span></div>';
}
