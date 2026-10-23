/* ---------- ⭐ 先看关键的几行：each problem's key lines, taken out on their own and explained, above the 🍼 🧩 cards ----------
   The user asked (2026-10-13) to see the few key lines of every problem first, before the cards. No new data: the ★ lines
   of the solution that has them (keySol: s.key = [{l, why}], s.keysum), each with its 「为什么关键」 (k.why), its own line
   explanation (s.ex), its 🎬, and (v105, written by agents: tiyi/kuse) 平时怎么用 k.how / 什么情况用 k.when. Open by default; folded while 先遮住代码 / 默写 hides the code. */
function keyFirstHTML(p){
  const s = keySol(p);
  if (!s) return '';
  const lines = s.c.split('\n'), ex = s.ex || [], hide = S.drill || (S.recall && !S.revealed);
  const say = (k, label) => speechOK() ? '<button type="button" class="say' + (k === 'all' ? '' : ' say-ln') + '" data-say="keyf" data-k="' + k + '" aria-pressed="false" aria-label="' + esc(label) +
    '" title="' + esc(label) + '，再点一下停止">' + (k === 'all' ? '🔊 朗读全部' : '🔊') + '</button>' : '';
  const items = s.key.map((k0, i) => {
    const k = Object.assign({}, k0, (s.kx || [])[i] || {}), x = ex[k.l - 1] || '';
    return '<li class="kf-it" data-i="' + i + '">' +
      '<div class="kf-code"><span class="kb' + (i === 0 ? ' top' : '') + '">' + (i === 0 ? '★ 最关键' : '★ 关键') + '</span><span class="kf-n">第 ' + k.l + ' 行</span>' +
        '<pre><code>' + hlLine((lines[k.l - 1] || '').trim(), s.l) + '</code></pre>' + (lvRuns(s, k.l).length ? lvBtn(k.l) : '') + '</div>' +
      kfFormulaHTML(lines[k.l - 1]) +
      (x ? '<p class="kf-p"><b class="kf-l">这一行在做什么：</b><span class="kf-t" data-e="x' + i + '">' + fmtEx(x) + '</span></p>' : '') +
      (k.why ? '<p class="kf-p"><b class="kf-l">为什么它最关键：</b><span class="kf-t" data-e="w' + i + '">' + fmtEx(k.why) + '</span>' + say(i, '朗读这一行') + '</p>' : '') +
      (k.how || k.when || simHas(p, k0) ? '<details class="kf-more"><summary>🛠️ 用法和例子<span class="kf-more-sub">平时怎么用 · 💻 代码例子和动画 · 什么情况用 · 📝 题目例子 · 同一招</span></summary>' : '') +
      (k.how || k.when ? '<div class="kf-use">' +
        (k.how ? '<p class="kf-p"><b class="kf-l u">🛠️ 平时怎么用：</b><span class="kf-t" data-e="h' + i + '">' + fmtEx(k.how) + '</span></p>' : '') +
        (k.hx ? '<div class="kf-ex"><span class="kf-exk">💻 代码例子</span><pre><code>' + k.hx.split('\n').map(l => hlLine(l, 'py')).join('\n') + '</code></pre>' +
          (k.ho ? '<div class="kf-out"><span>运行结果</span><code>' + esc(k.ho) + '</code></div>' : '') + kfStepsHTML(k) + '</div>' : '') +
        (k.when ? '<p class="kf-p"><b class="kf-l u">🔎 什么情况用：</b><span class="kf-t" data-e="n' + i + '">' + fmtEx(k.when) + '</span></p>' : '') +
        (k.wx ? '<p class="kf-p kf-wx"><span class="kf-exk">📝 题目例子</span><span class="kf-t" data-e="q' + i + '">' + fmtEx(k.wx.replace(/^比如：/, '')) + '</span></p>' : '') +
        (k.ws && k.ws.length ? '<details class="kf-steps"><summary>👣 一步一步算出来</summary><button type="button" class="kfw-play">▶ 一步一步播放</button><ol class="kf-ws">' + k.ws.map(x => '<li>' + fmtEx(x) + '</li>').join('') + '</ol></details>' : '') + '</div>' : '') +
      kfSimHTML(p, k0, i) + (k.how || k.when || simHas(p, k0) ? '</details>' : '') +
    '</li>';
  }).join('');
  return '<details class="keyfirst"' + (hide ? '' : ' open') + '><summary class="kf-h"><span class="tag">⭐ 先看关键的几行</span>' +
      '<span class="kf-sub">' + (hide ? '代码先遮住了，点开再看' : '这题最关键的 ' + s.key.length + ' 行，先看懂它们，再从下面的宝宝题一步一步做；每行的「🛠️ 用法和例子」点开看') + '</span></summary>' +
    '<div class="kf-body">' +
      (s.keysum ? '<p class="kf-sum"><span class="kf-t" data-e="sum">' + fmtEx(s.keysum) + '</span>' + say('all', '朗读全部关键行') + '</p>' : '') +
      '<ol class="kf-list">' + items + '</ol>' +
      '<p class="kf-from">来自下面「' + (p.src === 'nc' && !s.ref ? '我的解法' : '参考解法') + '」里 ' + esc(evoSolName(p, s)) + ' 那一份的 ★ 行；在那里还可以聚焦、默写它们。</p>' +
    '</div></details>';
}
/** 👣 the code example run line by line (recorded, tiyi/kuse_steps.py): each step = the line, what it changed, what it printed */
function kfStepsHTML(k){
  const st = k.st && k.st.steps;
  if (!st || !st.length) return '';
  const lines = k.hx.split('\n'), seen = {};
  const rows = st.map(([n, chg, out]) => {
    const names = Object.keys(chg), again = seen[n] = (seen[n] || 0) + 1;
    const what = names.map(v => '<code class="kf-v">' + esc(v) + ' = ' + esc(chg[v]) + '</code>').join(' ') +
      (out ? '<span class="kf-pr">🖨️ 打印 <code>' + esc(out.replace(/\n$/, '')) + '</code></span>' : '');
    return '<li><span class="kf-ln">' + n + '</span><code class="kf-c">' + hlLine((lines[n - 1] || '').trim(), 'py') + '</code>' +
      (again > 1 ? '<span class="kf-again">第 ' + again + ' 次</span>' : '') +
      '<span class="kf-to">' + (what || '<span class="kf-none">只是判断 / 进下一轮，没有东西变</span>') + '</span></li>';
  }).join('');
  return '<button type="button" class="kfa-open">🎬 做成动画看</button>' +
    '<details class="kf-steps"><summary>👣 一步一步看它怎么跑（' + st.length + (k.st.cut ? '+' : '') + ' 步）</summary><ol class="kf-tr">' + rows + '</ol>' +
    (k.st.cut ? '<p class="kf-cut">后面还有，步数太多，只列了前 ' + st.length + ' 步</p>' : '') + '</details>';
}
/** 🔗 the other problems of the site whose ★ lines use the same 招式 (k.p, keypat/): the page's own 同一招 list, folded here */
function simHas(p, k){ return !!(k.p && PATS[k.p] && (patOcc()[k.p] || []).some(o => o.q !== p)); }
function kfSimHTML(p, k, i){
  const h = simHTML(p, k, i);
  if (!h) return '';
  const key = p.id + ':' + k.l, open = SIM_OPEN.get(key) === true;
  return h.replace('<details class="ksim"', '<details class="ksim kf-sim"').replace(/^(<details[^>]*?) open>/, open ? '$1 open>' : '$1>');
}
function keyFirstParts(btn){
  const p = curP(), s = p && keySol(p), box = btn.closest('.keyfirst');
  if (!s || !box) return [];
  const one = i => {
    const k = Object.assign({}, s.key[i], (s.kx || [])[i] || {}), out = [], ex = (s.ex || [])[k.l - 1], ex2 = box.querySelector('[data-e="x' + i + '"]'), w = box.querySelector('[data-e="w' + i + '"]');
    if (ex && ex2) out.push({el: ex2, text: (i === 0 ? '最关键的' : '关键的') + '第 ' + k.l + ' 行：' + ex, sweep: true});
    if (k.why && w) out.push({el: w, text: '为什么关键：' + k.why, sweep: true});
    const h = box.querySelector('[data-e="h' + i + '"]'), n = box.querySelector('[data-e="n' + i + '"]');
    if (k.how && h) out.push({el: h, text: '平时怎么用：' + k.how, sweep: true});
    if (k.when && n) out.push({el: n, text: '什么情况用：' + k.when, sweep: true});
    const q = box.querySelector('[data-e="q' + i + '"]');
    if (k.wx && q) out.push({el: q, text: k.wx, sweep: true});
    return out;
  };
  const k = btn.dataset.k;
  if (k === 'all') {
    const sum = box.querySelector('[data-e="sum"]');
    return (sum && s.keysum ? [{el: sum, text: s.keysum, sweep: true}] : []).concat(...s.key.map((x, i) => one(i)));
  }
  return one(+k);
}
