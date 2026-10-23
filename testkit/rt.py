"""Run a test page in headless Chrome in REAL time (dump.sh uses --virtual-time-budget, which fast-forwards timers while the
page looks idle — so work done by a worker over the network, like starting Python, never gets its time there).
usage: [SHOT=file.png] python rt.py name [max_seconds] [query]   → opens /tmp/claude-501/shots/<name>_page.html?<query>, waits for
<pre id="testout">TESTOUT…TESTEND</pre>, prints the JSON. Talks to Chrome over --remote-debugging-pipe (fds 3/4), so no
port is opened. Fake keychain, real HOME: no keychain dialogs."""
import json, os, select, shutil, subprocess, sys, tempfile, time

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
name = sys.argv[1]
limit = float(sys.argv[2]) if len(sys.argv) > 2 else 300
query = sys.argv[3] if len(sys.argv) > 3 else ''
page = 'file:///tmp/claude-501/shots/%s_page.html%s' % (name, ('?' + query) if query else '')
ud = tempfile.mkdtemp(prefix='rt_', dir='/tmp/claude-501/shots')
cmd_r, cmd_w = os.pipe()           # we write commands → Chrome reads fd 3
res_r, res_w = os.pipe()           # Chrome writes fd 4 → we read

def child():
    # fds 3 and 4 for Chrome; via fresh copies (a pipe end may already sit on 3 or 4), and kept open across exec
    a, b = os.dup(cmd_r), os.dup(res_w)
    os.dup2(a, 3); os.dup2(b, 4)
    os.set_inheritable(3, True); os.set_inheritable(4, True)

proc = subprocess.Popen([CHROME, '--headless=new', '--use-mock-keychain', '--disable-gpu', '--no-first-run',
                         '--no-default-browser-check', '--remote-debugging-pipe', '--user-data-dir=' + ud,
                         '--window-size=' + os.environ.get('SIZE', '1280,900'), 'about:blank'],
                        close_fds=False, preexec_fn=child, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)   # keep fds 3/4 (set up in child) open
os.close(cmd_r); os.close(res_w)
buf, nid = b'', 0

def send(method, params=None, session=None):
    global nid
    nid += 1
    msg = {'id': nid, 'method': method, 'params': params or {}}
    if session: msg['sessionId'] = session
    os.write(cmd_w, json.dumps(msg).encode() + b'\0')
    return nid

def reply(want, timeout=30):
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

t0 = time.time()
try:
    tid = reply(send('Target.createTarget', {'url': page}))['result']['targetId']
    sid = reply(send('Target.attachToTarget', {'targetId': tid, 'flatten': True}))['result']['sessionId']
    text = ''
    while time.time() - t0 < limit:
        time.sleep(1)
        r = reply(send('Runtime.evaluate', {'expression': "(document.getElementById('testout')||{}).textContent||''", 'returnByValue': True}, sid))
        text = (((r.get('result') or {}).get('result') or {}).get('value')) or ''
        if 'TESTEND' in text: break
    i, j = text.find('TESTOUT'), text.find('TESTEND')
    out = json.loads(text[i + 7:j]) if i >= 0 and j > i else None
    if os.environ.get('SHOT'):                     # SHOT=file.png: a screenshot once the test is done
        import base64
        r = reply(send('Page.captureScreenshot', {'format': 'png'}, sid))
        open(os.environ['SHOT'], 'wb').write(base64.b64decode(r['result']['data']))
    print('[%s %ds] %s' % (name, time.time() - t0, json.dumps(out, ensure_ascii=False) if out is not None else 'NO RESULT'))
finally:
    proc.kill()
    shutil.rmtree(ud, ignore_errors=True)
