"""v160 字体大小可以自己调 (the user: 「麻烦你把这个网站的字体设置能自定义调大小」): every text size in the page is in px, so the root
font size would change nothing — instead each one (font-size: Npx, the size and a px line height in font: shorthands, the
clamp() titles) becomes calc(Npx * var(--fs, 1)). --fs is set on <html> from the 「A− 100% A+」 buttons in the header
(80 %–180 %, ls 'fontScale'); clicking the % puts 100 % back. Text grows, the layout widths stay. Runs last in build.sh."""
import re
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

S = lambda v: 'calc(%s*var(--fs,1))' % v
n0 = len(t)
t, n_fs = re.subn(r'font-size:(\s*)(\d+(?:\.\d+)?px)', lambda m: 'font-size:' + m.group(1) + S(m.group(2)), t)

def short(m):
    v = m.group(2)
    v2, k = re.subn(r'^((?:\d{3}|bold|italic|normal|[a-z-]+\s)?\s*)(\d+(?:\.\d+)?px|clamp\([^()]*\))(/(\d+(?:\.\d+)?px))?(?=[\s/])',
                    lambda s: s.group(1) + S(s.group(2)) + ('/' + S(s.group(4)) if s.group(4) else ''), v)
    return m.group(1) + v2 if k else m.group(0)
t, n_sh = re.subn(r'((?<![-\w])font:\s*)([^;}"\']+)', short, t)
changed = sum(1 for _ in re.finditer(r'calc\([^)]*var\(--fs,1\)\)', t))

sub("window.addEventListener('resize', spPlace);\nspPlace();\n", r"""window.addEventListener('resize', spPlace);
spPlace();
/* v160 字体大小: 「A− 100% A+」 in the header; every text size is calc(Npx * var(--fs)) (patch_fontsize.py) */
const FS_STEPS = [0.8, 0.9, 1, 1.1, 1.2, 1.3, 1.4, 1.5, 1.65, 1.8];
const fsCtl = document.createElement('span');
fsCtl.className = 'fs-ctl'; fsCtl.setAttribute('role', 'group'); fsCtl.setAttribute('aria-label', '字体大小');
fsCtl.innerHTML = '<button type="button" data-fs="-1" title="字变小">A−</button><button type="button" data-fs="0" class="fs-now" title="现在的字体大小；点一下恢复 100%">100%</button><button type="button" data-fs="1" title="字变大">A+</button>';
$('#sideBtn').insertAdjacentElement('beforebegin', fsCtl);
function fsSet(v, save){
  v = Math.min(FS_STEPS[FS_STEPS.length - 1], Math.max(FS_STEPS[0], +v || 1));
  document.documentElement.style.setProperty('--fs', String(v));
  fsCtl.querySelector('.fs-now').textContent = Math.round(v * 100) + '%';
  fsCtl.querySelector('[data-fs="-1"]').disabled = v <= FS_STEPS[0];
  fsCtl.querySelector('[data-fs="1"]').disabled = v >= FS_STEPS[FS_STEPS.length - 1];
  if (save) { ls.set('fontScale', v); window.dispatchEvent(new Event('resize')); }   // the animation windows and grips measure again
}
fsCtl.addEventListener('click', e => {
  const b = e.target.closest('button[data-fs]'); if (!b) return;
  const cur = +getComputedStyle(document.documentElement).getPropertyValue('--fs') || 1, d = +b.dataset.fs;
  if (!d) return fsSet(1, true);
  const i = FS_STEPS.reduce((best, s, k) => Math.abs(s - cur) < Math.abs(FS_STEPS[best] - cur) ? k : best, 0);
  fsSet(FS_STEPS[Math.max(0, Math.min(FS_STEPS.length - 1, i + d))], true);
});
fsSet(ls.get('fontScale', 1), false);
""")
css = (".fs-ctl{display:inline-flex;align-items:center;height:30px;border:1px solid var(--line);border-radius:8px;background:var(--surface);overflow:hidden}"
       ".fs-ctl button{height:100%;padding:0 10px;border:0;background:none;color:var(--ink);font:600 13px/1 var(--sans);cursor:pointer}"
       ".fs-ctl button+button{border-left:1px solid var(--line)}.fs-ctl button:hover:not(:disabled){color:var(--accent);background:var(--accent-soft)}"
       ".fs-ctl button:disabled{opacity:.35;cursor:default}.fs-ctl .fs-now{min-width:4.2em;font-variant-numeric:tabular-nums}")
sub(".side-btn{height:30px;", css + ".side-btn{height:30px;")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched template.html (字体大小: %d font-size + %d font shorthands scaled)' % (n_fs, n_sh))
