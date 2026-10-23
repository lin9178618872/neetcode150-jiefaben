"""How much memory the page holds and how long it takes to open, in headless Chrome in REAL time.
usage: python mem.py [page.html] [visits]
The page is copied to /tmp/claude-501/shots/mem_page.html without web fonts / highlight.js (nothing waits on the network),
zt/ data files from the project folder; no test hook (nothing extra keeps data alive). Then:
  ready  — ms from navigation until window.ncReady resolves (data unpacked, first problem drawn)
  heap   — JS heap after garbage collection, right after opening and again after visiting <visits> problems (spread over
           the four lists, each opened in its default view and then with every fold/tab button that opens more content)
  rss    — resident memory of the page's renderer process (macOS ps), same two moments
Talks to Chrome over --remote-debugging-pipe like rt.py. Fake keychain, real HOME: no keychain dialogs."""
import json, os, re, select, shutil, subprocess, sys, tempfile, time, urllib.parse

K = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(K)
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'neetcode150.html')
visits = int(sys.argv[2]) if len(sys.argv) > 2 else 40
h = open(src, encoding='utf-8').read() if src != 'blank' else '<p>blank</p><script>window.ncReady = Promise.resolve();</script>'
h = re.sub(r'<link rel="(preconnect|stylesheet)" href="https://fonts[^>]*>\n?', '', h)
h = h.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>', '', 1)
zt_url = 'file://' + urllib.parse.quote(os.path.join(ROOT, 'zt')) + '/'
h = h.replace('<script src="zt/', '<script src="' + zt_url)
os.makedirs('/tmp/claude-501/shots', exist_ok=True)
open('/tmp/claude-501/shots/mem_page.html', 'w', encoding='utf-8').write(h)
page = 'file:///tmp/claude-501/shots/mem_page.html'

ud = tempfile.mkdtemp(prefix='mem_', dir='/tmp/claude-501/shots')
cmd_r, cmd_w = os.pipe()
res_r, res_w = os.pipe()
def child():
    a, b = os.dup(cmd_r), os.dup(res_w)
    os.dup2(a, 3); os.dup2(b, 4)
    os.set_inheritable(3, True); os.set_inheritable(4, True)
proc = subprocess.Popen([CHROME, '--headless=new', '--use-mock-keychain', '--disable-gpu', '--no-first-run',
                         '--no-default-browser-check', '--remote-debugging-pipe', '--user-data-dir=' + ud,
                         '--enable-precise-memory-info', '--window-size=1280,900', 'about:blank'],
                        close_fds=False, preexec_fn=child, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
os.close(cmd_r); os.close(res_w)
buf, nid = b'', 0

def send(method, params=None, session=None):
    global nid
    nid += 1
    msg = {'id': nid, 'method': method, 'params': params or {}}
    if session: msg['sessionId'] = session
    os.write(cmd_w, json.dumps(msg).encode() + b'\0')
    return nid

def reply(want, timeout=120):
    global buf
    end = time.time() + timeout
    while time.time() < end:
        while b'\0' in buf:
            raw, buf = buf.split(b'\0', 1)
            m = json.loads(raw)
            if m.get('id') == want: return m
        r, _, _ = select.select([res_r], [], [], 0.5)
        if r:
            chunk = os.read(res_r, 1 << 20)
            if not chunk: raise SystemExit('chrome closed the pipe')
            buf += chunk
    raise SystemExit('no reply to %s' % want)

def call(method, params=None, session=None, timeout=120):
    r = reply(send(method, params, session), timeout)
    if 'error' in r: raise SystemExit('%s: %s' % (method, r['error']))
    return r.get('result', {})

def js(expr, sid, wait=True):
    r = call('Runtime.evaluate', {'expression': expr, 'returnByValue': True, 'awaitPromise': wait}, sid, 600)
    if r.get('exceptionDetails'): raise SystemExit('js: ' + json.dumps(r['exceptionDetails'])[:400])
    return (r.get('result') or {}).get('value')

def renderer():
    """(pid, KB resident) of the biggest renderer process of this Chrome (the page's)"""
    out = subprocess.run(['ps', '-axo', 'pid=,rss=,command='], capture_output=True, text=True).stdout
    best = (0, 0)
    for line in out.splitlines():
        if ud in line and '--type=renderer' in line and '--extension-process' not in line:
            pid, rss = line.split(None, 2)[:2]
            if int(rss) > best[1]: best = (int(pid), int(rss))
    return best

FOOT = {}
def foot_table(pid, tag):
    """footprint's own table (region kinds → dirty bytes), kept to compare two moments"""
    out = subprocess.run(['footprint', '-p', str(pid), '-f', 'bytes'], capture_output=True, text=True).stdout
    rows = {}
    for line in out.splitlines():
        m = re.match(r'\s*([\d,]+)\s*B\s+([\d,]+)\s*B\s+([\d,]+)\s*B\s+(\d+)\s+(.+)$', line)
        if m: rows[m.group(5).strip()] = int(m.group(1).replace(',', ''))
    FOOT[tag] = rows
    if not rows: FOOT[tag + '_raw'] = out[:1500]

def footprint(pid):
    """MB of the process's physical footprint (dirty + compressed memory; what macOS counts against the app)"""
    if not pid: return None
    out = subprocess.run(['footprint', '-p', str(pid), '-f', 'bytes'], capture_output=True, text=True).stdout
    m = re.search(r'Footprint:\s*([\d,]+)\s*B', out) or re.search(r'phys_footprint:\s*([\d,]+)', out)
    return round(int(m.group(1).replace(',', '')) / 1e6, 1) if m else out[:300]

def heap(sid):
    call('HeapProfiler.collectGarbage', None, sid); call('HeapProfiler.collectGarbage', None, sid)
    time.sleep(0.5)
    u = call('Runtime.getHeapUsage', None, sid)
    m = {x['name']: x['value'] for x in call('Performance.getMetrics', None, sid)['metrics']}
    return {'heapMB': round(u['usedSize'] / 1e6, 1), 'heapTotalMB': round(u['totalSize'] / 1e6, 1),
            'nodes': int(m.get('Nodes', 0)), 'rssMB': round(renderer()[1] / 1024, 1), 'footMB': footprint(renderer()[0])}

VISIT = r"""(async function(N){
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const T0 = performance.now(), lists = {};
  // every problem id in page order, by list (the list switcher's buttons tell which lists there are)
  const ids = [...document.querySelectorAll('#listSw button')].map(b => b.dataset.list);
  const all = (window.__memIds || []);
  const pick = [], mode = window.__memMode || '';
  if (mode.startsWith('same')) for (let i = 0; i < N && all.length; i++) pick.push(all[(i % 5) * 7]);   // 5 problems over and over
  else for (let i = 0; i < N && all.length; i++) pick.push(all[Math.floor(i * all.length / N)]);
  let opened = 0, clicks = 0;
  for (const id of pick) {
    location.hash = '#/' + id;
    for (let k = 0; k < 200; k++) { const r = document.querySelector('#list .row[aria-current="true"]'); if (r && r.dataset.id === id) break; await wait(5); }
    await wait(30);
    opened++;
    // open every fold / tab that shows more (not the ones that start Python or play sounds)
    if (!mode.endsWith('noclick')) for (const b of [...document.querySelectorAll('#detail details:not([open]) > summary')].slice(0, 30)) { b.click(); clicks++; }
    await wait(30);
  }
  return {lists: ids, opened, clicks, ms: Math.round(performance.now() - T0)};
})"""

t0 = time.time()
try:
    tid = call('Target.createTarget', {'url': 'about:blank'})['targetId']
    sid = call('Target.attachToTarget', {'targetId': tid, 'flatten': True})['sessionId']
    for d in ['Page', 'Runtime', 'Performance', 'HeapProfiler']: call(d + '.enable', None, sid)
    call('Page.navigate', {'url': page}, sid)
    for k in range(600):
        if js("typeof window.ncReady === 'object' ? 'y' : 'n'", sid, False) == 'y': break
        time.sleep(0.05)
    ready = js("window.ncReady.then(() => Math.round(performance.now()))", sid)
    nav = js("(() => { const n = performance.getEntriesByType('navigation')[0]; return n ? {dcl: Math.round(n.domContentLoadedEventEnd), load: Math.round(n.loadEventEnd)} : null; })()", sid)
    time.sleep(3)
    first = heap(sid)
    if os.environ.get('FOOTV'): foot_table(renderer()[0], 'open')
    # the ids to visit: from the page's own list buttons → every problem link in the sidebar of each list
    js(r"""(async () => { const wait = ms => new Promise(r => setTimeout(r, ms)); const ids = [];
      for (const k of [...document.querySelectorAll('#listSw button')].map(b => b.dataset.list)) { document.querySelector('#listSw button[data-list="' + k + '"]').click(); await wait(500);
        document.querySelectorAll('#list a[href^="#/"]').forEach(a => ids.push(a.getAttribute('href').slice(2))); }
      window.__memIds = [...new Set(ids)]; const b0 = document.querySelector('#listSw button'); if (b0) b0.click(); await wait(80); return window.__memIds.length; })()""", sid)
    n_ids = js('window.__memIds.length', sid)
    if os.environ.get('PROBE'):                    # PROBE='<js expression>' (may be async): printed, then stop
        print('PROBE', json.dumps(js(os.environ['PROBE'], sid), ensure_ascii=False)); raise SystemExit
    js('window.__memMode = %s' % json.dumps(os.environ.get('MODE', '')), sid)
    v = js(VISIT + '(%d)' % visits, sid)
    time.sleep(2)
    after = heap(sid)
    if os.environ.get('FOOTV'): foot_table(renderer()[0], 'after')
    # what the browser gives back when the system is short of memory (caches): a critical pressure signal
    call('Memory.simulatePressureNotification', {'level': 'critical'}, sid)
    time.sleep(2)
    pressed = heap(sid)
    print(json.dumps({'page': os.path.basename(src), 'pageMB': round(os.path.getsize(src) / 1e6, 2) if src != 'blank' else 0, 'readyMs': ready, 'nav': nav,
                      'atOpen': first, 'ids': n_ids, 'visit': v, 'afterVisits': after, 'afterPressure': pressed, 'wall': round(time.time() - t0)}, ensure_ascii=False))
    if FOOT.get('open') is not None and FOOT.get('after') is not None:
        keys = set(FOOT['open']) | set(FOOT['after'])
        diff = sorted(((FOOT['after'].get(k, 0) - FOOT['open'].get(k, 0), k) for k in keys), reverse=True)
        print('footprint growth by kind (MB):', [(k, round(d / 1e6, 1), round(FOOT['after'].get(k, 0) / 1e6, 1)) for d, k in diff[:12]])
    elif FOOT: print({k: v for k, v in FOOT.items() if k.endswith('_raw')})
finally:
    proc.kill()
    shutil.rmtree(ud, ignore_errors=True)
