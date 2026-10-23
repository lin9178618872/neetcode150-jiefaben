/* ---------- ▶ 运行我的代码: the reader's answer runs on the card's tests in real Python (Pyodide = CPython in the browser) ----------
   Python runs in a worker, so the page never freezes and an endless loop is stopped after PYRUN_LIMIT ms (the worker is
   thrown away and a new one starts next time). On the published page Python's files are published next to it (py/: the
   standard library comes as a .js file, since .zip files are not served, and is handed to Pyodide from memory); the
   offline copy (file://) loads them from jsdelivr. The checking itself is pyrun/harness.py (PY_HARNESS): the same rules
   the reference answers were checked with — every card's own answer passes all of its tests. */
const PY_VER = '0.27.8', PYRUN_LIMIT = 8000;
const PY_WORKER_SRC = `
let py = null;
async function boot(m) {
  importScripts(m.base + 'pyodide.js');
  const opts = {indexURL: m.base};
  if (m.stdlibJs) {                                     // the standard library from a .js file, answered from memory
    importScripts(m.base + m.stdlibJs);
    const bin = atob(self.PY_STDLIB_B64), u8 = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    self.PY_STDLIB_B64 = null;
    const realFetch = self.fetch.bind(self);
    self.fetch = (u, o) => String(u).endsWith('/__stdlib__.zip') ? Promise.resolve(new Response(u8, {headers: {'Content-Type': 'application/zip'}})) : realFetch(u, o);
    opts.stdLibURL = m.base + '__stdlib__.zip';
  }
  py = await loadPyodide(opts);
  py.runPython(m.harness);
}
self.onmessage = async e => {
  const m = e.data;
  try {
    if (m.type === 'boot') { await boot(m); postMessage({type: 'ready'}); return; }
    py.globals.set('JOB', JSON.stringify(m.job));
    postMessage({type: 'result', id: m.id, res: JSON.parse(py.runPython('run_json(JOB)'))});
  } catch (err) {
    postMessage({type: m.type === 'boot' ? 'bootfail' : 'fail', id: m.id, msg: String((err && err.message) || err).slice(0, 400)});
  }
};`;
const PYRUN = {w: null, ready: null, id: 0, wait: new Map()};
function pyBase(){ return location.protocol === 'file:' ? 'https://cdn.jsdelivr.net/npm/pyodide@' + PY_VER + '/' : new URL('py/', location.href).href; }
/** the worker with Python ready in it (started once; again after an endless loop was stopped) */
function pyReady(){
  if (PYRUN.ready) return PYRUN.ready;
  const w = PYRUN.w = new Worker(URL.createObjectURL(new Blob([PY_WORKER_SRC], {type: 'text/javascript'})));
  PYRUN.ready = new Promise((ok, no) => {
    const t = setTimeout(() => no(new Error('Python 90 秒还没准备好：网络可能太慢')), 90000);
    w.onmessage = e => {
      const m = e.data;
      if (m.type === 'ready') { clearTimeout(t); ok(w); }
      else if (m.type === 'bootfail') { clearTimeout(t); no(new Error(m.msg)); }
      else { const f = PYRUN.wait.get(m.id); if (f) { PYRUN.wait.delete(m.id); f(m); } }
    };
    w.onerror = e => { clearTimeout(t); no(new Error(e.message || 'Python 没能启动')); };
  });
  PYRUN.ready.catch(() => pyReset());
  w.postMessage({type: 'boot', base: pyBase(), stdlibJs: location.protocol === 'file:' ? '' : 'python_stdlib.js', harness: PY_HARNESS});
  return PYRUN.ready;
}
function pyReset(){ if (PYRUN.w) PYRUN.w.terminate(); PYRUN.w = null; PYRUN.ready = null; PYRUN.wait.forEach(f => f({type: 'fail', msg: 'stopped'})); PYRUN.wait.clear(); }
/** run one job; {timeout: true} when it ran longer than PYRUN_LIMIT (Python is then started again) */
async function pyRun(job){
  const w = await pyReady(), id = ++PYRUN.id;
  return new Promise(ok => {
    const t = setTimeout(() => { PYRUN.wait.delete(id); pyReset(); ok({timeout: true}); }, PYRUN_LIMIT);
    PYRUN.wait.set(id, m => { clearTimeout(t); ok(m.type === 'result' ? m.res : {crash: m.msg}); });
    w.postMessage({type: 'run', id: id, job: job});
  });
}
/* what an error means, in 小学生 words */
const PY_ERR = {
  SyntaxError: '语法错误：Python 看不懂这一行。常见原因：if / for / def 后面少了冒号 :，括号或引号没配对，= 和 == 写混了。',
  IndentationError: '缩进不对：同一层的代码要对齐；if / for / while / def 下面那几行要往里多空 4 格。',
  TabError: '缩进里混用了 Tab 和空格：都改成空格（每层 4 个）。',
  NameError: '用了一个还不存在的名字：可能拼错了，或者还没给它赋值就先用了。用 heapq、deque 这些工具前要先 import。',
  UnboundLocalError: '这个名字在函数里还没赋值就先被用了。',
  TypeError: '类型不对：比如数字和字符串直接相加、参数个数对不上，或者对 None 做了运算。',
  IndexError: '下标越界：要拿的第几个超出了长度（最后一个是 len - 1），或者从空列表里 pop。',
  KeyError: '字典里没有这个键：先用 in 查一下，或者用 .get()。',
  AttributeError: '这个东西没有这个 .属性 或 .方法：检查拼写，或者它是不是 None。',
  ZeroDivisionError: '除以 0 了。',
  RecursionError: '递归太深：函数一直叫自己停不下来，检查一下递归什么时候结束。',
  ValueError: '值不对：比如把不是数字的字符串变成 int，或者对空的东西取 max / min。',
  StopIteration: '迭代器里已经没有东西可拿了。',
  Missing: '找不到要检查的函数：题目给的函数名（和 class Solution）不要改。'
};
function pyErrHTML(e, code, head){
  const lines = String(code).split('\n'), ln = e.line && lines[e.line - 1];
  return '<div class="pr-err"><b>' + head + (e.line ? '第 ' + e.line + ' 行' : '') + '出错了</b>' +
    (e.type !== 'Missing' ? '<code class="pr-ty">' + esc(e.type) + ': ' + esc(e.msg) + '</code>' : '<span>' + esc(e.msg) + '</span>') +
    (ln && ln.trim() ? '<pre class="pr-ln"><span>' + e.line + '</span>' + hlLine(ln.replace(/\s+$/, ''), 'py') + '</pre>' : '') +
    '<p>' + esc(PY_ERR[e.type] || '代码在这里出了错，看看上面的错误名字和这一行。') + '</p></div>';
}
function pyResultHTML(m, res, code){
  if (res.timeout) return '<div class="pr-head bad">⏱ 跑了 ' + PYRUN_LIMIT / 1000 + ' 秒还没结束</div><p class="pr-tip">多半是死循环：while 的条件一直成立，或者循环里忘了往前走一步。改好再运行（Python 已经重新准备好了）。</p>';
  if (res.crash) return '<div class="pr-head bad">Python 出了问题，没能跑完</div><p class="pr-tip">' + esc(res.crash) + '</p>';
  const printed = res.out ? '<div class="pr-print"><span>你 print 出来的：</span><pre>' + esc(res.out) + '</pre></div>' : '';
  if (res.fail) return '<div class="pr-head bad">代码跑不起来</div>' + pyErrHTML(res.fail, code, '') + printed;
  const tests = m.tests || [], n = res.tests.filter(r => r.ok).length, explained = new Set();
  const rows = res.tests.map((r, k) => {
    const t = tests[k] || {};
    const call = '<code>' + esc(miniCall(m, t)) + '</code>';
    if (r.err) {
      const once = !explained.has(r.err.type); explained.add(r.err.type);
      return '<div class="pr-t bad"><span class="pr-k">例子 ' + (k + 1) + '</span>' + call + '<b>✘</b>' + (once ? pyErrHTML(r.err, code, '') : '<div class="pr-err small">第 ' + (r.err.line || '?') + ' 行出错：<code>' + esc(r.err.type + ': ' + r.err.msg) + '</code></div>') + '</div>';
    }
    const none = !r.ok && r.got === null && t.out !== null ? '<span class="pr-hint">你交出了 None：是不是忘了写 return？</span>' : '';
    return '<div class="pr-t ' + (r.ok ? 'ok' : 'bad') + '"><span class="pr-k">例子 ' + (k + 1) + '</span>' + call +
      '<span class="pr-v">应该交出 <code>' + esc(pyRepr(t.out)) + '</code>' + (r.ok ? '' : '，你交出 <code>' + esc(pyRepr(r.got)) + '</code>') + '</span><b>' + (r.ok ? '✔' : '✘') + '</b>' + none + '</div>';
  }).join('');
  const all = n === tests.length;
  return '<div class="pr-head ' + (all ? 'ok' : 'bad') + '">' + (all ? '✔ 全部对了！' + tests.length + ' 个例子都通过' : '还差一点：' + tests.length + ' 个例子里对了 ' + n + ' 个') + '</div>' +
    '<div class="pr-list">' + rows + '</div>' + printed;
}
/** run the answer box of this card on all of the card's tests */
async function pyRunCard(btn){
  const sec = btn.closest('.mini'), p = curP(), m = sec && miniOf(p, sec);
  const out = sec && sec.querySelector('.mini-run-out'), pad = sec && sec.querySelector('.mini-pad');
  if (!m || !out || !pad || btn.disabled) return;
  const lv = miniLvOf(sec), code = pad.value;
  btn.disabled = true; out.hidden = false;
  out.innerHTML = '<div class="pr-head wait">' + (PYRUN.ready ? '正在运行…' : '正在准备 Python（第一次要下载约 14 MB，可能要十几秒；以后会快很多）…') + '</div>';
  try {
    const res = await pyRun({code: code, fn: m.fn, tests: m.tests || [], kind: MINI_LV[lv].vary ? 'leet' : 'func', pid: p.id});
    if (sec.isConnected) out.innerHTML = pyResultHTML(m, res, code);
  } catch (e) {
    if (sec.isConnected) out.innerHTML = '<div class="pr-head bad">Python 没能准备好</div><p class="pr-tip">' + esc(e.message || String(e)) + (location.protocol === 'file:' ? '（离线版要联网才能下载 Python）' : '') + '</p>';
  } finally { btn.disabled = false; }
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('.mini-run-b'); if (b) pyRunCard(b); });
  // Ctrl + Enter (⌘ + Enter) in the answer box runs it too
  document.addEventListener('keydown', e => {
    if (e.key !== 'Enter' || !(e.metaKey || e.ctrlKey) || !e.target.classList || !e.target.classList.contains('mini-pad')) return;
    const b = e.target.closest('.mini') && e.target.closest('.mini').querySelector('.mini-run-b');
    if (b) { e.preventDefault(); pyRunCard(b); }
  });
}
