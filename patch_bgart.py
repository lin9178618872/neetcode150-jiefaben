"""v205 🎨 随机的漂亮背景 (the user: 「给我把这个网站的背景颜色图片改成随机变成一些很漂亮的图片」). The artifact can't load pictures
from other sites, so each one is painted in the page on a <canvas> fixed behind everything: 8 scenes (晨曦 · 远山 · 星空 · 极光 ·
海浪 · 花海光斑 · 森林 · 沙丘), each with random colours, a new random one on every visit. Only <body>'s grey was behind the cards
(probed), so the body turns transparent and the cards keep their own colours; a light wash of the theme's --bg keeps small text
on the page readable (stronger in dark mode). Header buttons 「🎨 换一张」 and 「背景：开 / 关」 (ls 'bgArt', default on). Runs before
patch_fontsize."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("/* ---------- 入门基础 ---------- */\n.bs{display:none;", """/* ---------- v205 🎨 随机背景 ---------- */
#bgArt{position:fixed;inset:0;width:100vw;height:100vh;z-index:-1;pointer-events:none;display:none}
html.bg-art #bgArt{display:block}
html.bg-art body{background:transparent}
html.bg-art :is(#detail .sheet,#bs .bs-wrap,#zt .zt-wrap,#nb .nb-wrap,#lg){background:color-mix(in srgb,var(--bg) 80%,transparent);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-radius:18px;box-shadow:0 10px 40px rgba(0,0,0,.12)}
html.bg-art #detail .sheet{padding-inline:14px;padding-block:10px}
.bg-ctl{display:inline-flex;gap:4px;align-items:center}
.bg-ctl button{border:1px solid var(--line);background:var(--surface);color:var(--ink);border-radius:8px;padding:2px 9px;font:600 12.5px/1.6 var(--sans);cursor:pointer}
.bg-ctl button:hover{border-color:var(--accent);color:var(--accent)}
.bg-name{font:12px/1.6 var(--sans);color:var(--muted)}
/* ---------- 入门基础 ---------- */
.bs{display:none;""")

JS = r"""/* ---------- v205 🎨 随机的漂亮背景 (patch_bgart.py) ---------- */
const BGA = {on: true, theme: -1, seed: 0, timer: 0};
function bgRng(seed){ let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const BG_PAL = {
  dawn: [['#2b5876', '#ff9a8b', '#ffd3a5', '#fff1d6'], ['#3a1c71', '#d76d77', '#ffaf7b', '#ffe9c7'], ['#355c7d', '#c06c84', '#f8b195', '#fde3cf']],
  hill: [['#cfe8ff', '#8fb8de', '#5b7fa6', '#34506f', '#1d3047'], ['#ffe2c6', '#e9a07c', '#b06a6a', '#6e4a6b', '#3a2c4a'], ['#e3f4e8', '#9ccfae', '#5e9c7c', '#35694f', '#1c3b2d']],
  night: [['#0b1026', '#1d2a5a', '#4b3a7a'], ['#05141f', '#123a4f', '#2e5f6b'], ['#140a24', '#3b1d4f', '#7a3b69']],
  aurora: [['#04101c', '#0a2a33', '#3ef2b5', '#7a6cff'], ['#060a1a', '#16234a', '#5effc2', '#ff7ad9'], ['#020d12', '#0b3033', '#9bff6b', '#46c7ff']],
  sea: [['#ff7e5f', '#feb47b', '#ffe3b3', '#2c5d8a', '#13324f'], ['#a1c4fd', '#c2e9fb', '#fdfbfb', '#3a7bd5', '#1c3d6e'], ['#f6d365', '#fda085', '#ffecd2', '#2b5a77', '#14293b']],
  bokeh: [['#fbe3e8', '#e6f0ff', ['#ff9bb3', '#ffd28a', '#9ad7ff', '#c7a3ff']], ['#e8fff4', '#fff4e0', ['#7fe0b8', '#ffd36e', '#ff9f9f', '#8fc7ff']], ['#f3ecff', '#e3f6ff', ['#b49bff', '#7ad3ff', '#ffb3d9', '#ffe08a']]],
  forest: [['#e9f5ee', '#b9dcc6', '#6f9f85', '#3e6e58', '#1e3d30'], ['#fde9d9', '#d8b7a0', '#8d7a6a', '#56514a', '#2c2c2a'], ['#e3eef8', '#a9c3d9', '#6f8ea8', '#41607a', '#22364a']],
  dune: [['#ffe8c9', '#f7c08a', '#e39a5f', '#c0703f', '#8a4a2a'], ['#fde2e4', '#f4b6a6', '#d98c7a', '#a8645a', '#6e3e3e'], ['#fff4d6', '#f1d18a', '#d9a650', '#b07a35', '#7a5222']]
};
function bgSky(g, w, h, stops){ const gr = g.createLinearGradient(0, 0, 0, h); stops.forEach((c, i) => gr.addColorStop(i / (stops.length - 1), c)); g.fillStyle = gr; g.fillRect(0, 0, w, h); }
function bgGlow(g, x, y, r, c, a){ const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, c); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.globalAlpha = a; g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.globalAlpha = 1; }
function bgRidge(g, w, h, base, amp, R, color, rough){
  const ph = [R() * 6.28, R() * 6.28, R() * 6.28], f = [1 + R() * 2, 3 + R() * 4, 9 + R() * 8];
  g.beginPath(); g.moveTo(0, h);
  for (let x = 0; x <= w; x += 4) { const u = x / w; g.lineTo(x, base - amp * (0.55 * Math.sin(u * f[0] * 3.14 + ph[0]) + 0.3 * Math.sin(u * f[1] * 3.14 + ph[1]) + rough * Math.sin(u * f[2] * 3.14 + ph[2]))); }
  g.lineTo(w, h); g.closePath(); g.fillStyle = color; g.fill();
}
const BG_SCENES = [
  ['晨曦', (g, w, h, R) => { const p = BG_PAL.dawn[Math.floor(R() * 3)]; bgSky(g, w, h, p);
    bgGlow(g, w * (0.25 + R() * 0.5), h * (0.55 + R() * 0.15), Math.max(w, h) * 0.45, '#fff6d8', 0.9);
    for (let k = 0; k < 9; k++) { const y = h * (0.12 + R() * 0.45), x = R() * w, s = w * (0.08 + R() * 0.14);
      for (let j = 0; j < 7; j++) bgGlow(g, x + (j - 3) * s * 0.35, y + Math.sin(j) * s * 0.08, s * (0.35 + R() * 0.2), '#ffffff', 0.18); } }],
  ['远山', (g, w, h, R) => { const p = BG_PAL.hill[Math.floor(R() * 3)]; bgSky(g, w, h, [p[0], '#ffffff']);
    bgGlow(g, w * (0.2 + R() * 0.6), h * 0.32, Math.min(w, h) * 0.35, '#fffbe8', 0.8);
    for (let k = 1; k < 5; k++) { bgRidge(g, w, h, h * (0.42 + k * 0.12), h * (0.12 - k * 0.012), R, p[k], 0.12);
      const m = g.createLinearGradient(0, h * (0.35 + k * 0.12), 0, h); m.addColorStop(0, 'rgba(255,255,255,0.22)'); m.addColorStop(0.4, 'rgba(255,255,255,0)'); g.fillStyle = m; g.fillRect(0, 0, w, h); } }],
  ['星空', (g, w, h, R) => { const p = BG_PAL.night[Math.floor(R() * 3)]; bgSky(g, w, h, p);
    const a = -0.5 + R(), cx = w / 2, cy = h / 2;
    for (let k = 0; k < 1400; k++) { const t = (R() - 0.5) * Math.max(w, h) * 1.6, d = (R() + R() + R() - 1.5) * h * 0.12;
      const x = cx + t * Math.cos(a) - d * Math.sin(a), y = cy + t * Math.sin(a) + d * Math.cos(a);
      g.fillStyle = 'rgba(255,255,255,' + (0.15 + R() * 0.5) + ')'; g.fillRect(x, y, 1.2, 1.2); }
    for (let k = 0; k < 6; k++) bgGlow(g, cx + (R() - 0.5) * w, cy + (R() - 0.5) * h * 0.4, w * 0.18, ['#9db4ff', '#ffb3e6', '#a8fff0'][k % 3], 0.12);
    for (let k = 0; k < 380; k++) { const r = R() < 0.92 ? R() * 1.1 + 0.3 : R() * 1.8 + 1; g.fillStyle = 'rgba(255,255,255,' + (0.5 + R() * 0.5) + ')';
      g.beginPath(); g.arc(R() * w, R() * h, r, 0, 6.29); g.fill(); } }],
  ['极光', (g, w, h, R) => { const p = BG_PAL.aurora[Math.floor(R() * 3)]; bgSky(g, w, h, [p[0], p[1], p[0]]);
    for (let k = 0; k < 260; k++) { g.fillStyle = 'rgba(255,255,255,' + (0.3 + R() * 0.6) + ')'; g.fillRect(R() * w, R() * h * 0.7, 1.1, 1.1); }
    g.globalCompositeOperation = 'lighter';
    for (let b = 0; b < 3; b++) { const base = h * (0.25 + b * 0.12 + R() * 0.08), ph = R() * 6.28, f = 1.5 + R() * 2, col = b % 2 ? p[3] : p[2];
      for (let x = 0; x < w; x += 2) { const y = base + Math.sin(x / w * f * 6.28 + ph) * h * 0.08 + Math.sin(x / w * 17 + ph) * h * 0.015, len = h * (0.12 + 0.1 * Math.sin(x / w * 9 + ph * 2) ** 2);
        const gr = g.createLinearGradient(0, y - len, 0, y); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, col);
        g.globalAlpha = 0.05 + 0.04 * Math.sin(x / w * 23 + ph) ** 2; g.fillStyle = gr; g.fillRect(x, y - len, 2, len + 6); } }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    bgRidge(g, w, h, h * 0.9, h * 0.05, R, 'rgba(2,8,12,0.95)', 0.25); }],
  ['海浪', (g, w, h, R) => { const p = BG_PAL.sea[Math.floor(R() * 3)]; bgSky(g, w, h * 0.55, [p[0], p[1], p[2]]);
    const sx = w * (0.3 + R() * 0.4); bgGlow(g, sx, h * 0.5, Math.min(w, h) * 0.3, '#fff7e0', 0.95);
    const sea = g.createLinearGradient(0, h * 0.55, 0, h); sea.addColorStop(0, p[3]); sea.addColorStop(1, p[4]); g.fillStyle = sea; g.fillRect(0, h * 0.55, w, h * 0.45);
    for (let k = 0; k < 40; k++) { const y = h * (0.56 + k * 0.011), ww = w * (0.04 + R() * 0.1) * (1 - k / 50); g.fillStyle = 'rgba(255,240,210,' + (0.35 - k * 0.007) + ')'; g.fillRect(sx - ww / 2 + (R() - 0.5) * 20, y, ww, 1.5); }
    for (let k = 0; k < 6; k++) { const y0 = h * (0.62 + k * 0.07), ph = R() * 6.28; g.beginPath(); g.moveTo(0, h);
      for (let x = 0; x <= w; x += 6) g.lineTo(x, y0 + Math.sin(x / w * (6 + k * 2) * 3.14 + ph) * (3 + k * 2));
      g.lineTo(w, h); g.closePath(); g.fillStyle = 'rgba(255,255,255,' + (0.03 + k * 0.012) + ')'; g.fill(); } }],
  ['花海光斑', (g, w, h, R) => { const p = BG_PAL.bokeh[Math.floor(R() * 3)]; const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, p[0]); gr.addColorStop(1, p[1]); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 70; k++) { const r = Math.min(w, h) * (0.03 + R() * R() * 0.16); bgGlow(g, R() * w, R() * h, r, p[2][k % 4], 0.25 + R() * 0.35);
      g.globalAlpha = 0.12; g.strokeStyle = '#ffffff'; g.lineWidth = 1.5; g.beginPath(); g.arc(R() * w, R() * h, r * 0.6, 0, 6.29); g.stroke(); g.globalAlpha = 1; } }],
  ['森林', (g, w, h, R) => { const p = BG_PAL.forest[Math.floor(R() * 3)]; bgSky(g, w, h, [p[0], '#ffffff', p[1]]);
    bgGlow(g, w * (0.2 + R() * 0.6), h * 0.25, Math.min(w, h) * 0.4, '#fffdf0', 0.7);
    for (let k = 1; k < 5; k++) { const base = h * (0.5 + k * 0.11), n = 14 + k * 8;
      bgRidge(g, w, h, base + 10, h * 0.02, R, p[k], 0.2);
      for (let j = 0; j < n; j++) { const x = (j + R()) * w / n, th = h * (0.1 + k * 0.03) * (0.6 + R() * 0.6), tw = th * 0.32;
        g.fillStyle = p[k]; g.beginPath(); g.moveTo(x, base - th); g.lineTo(x - tw, base + 12); g.lineTo(x + tw, base + 12); g.closePath(); g.fill(); }
      const fog = g.createLinearGradient(0, base - h * 0.08, 0, base + h * 0.06); fog.addColorStop(0, 'rgba(255,255,255,0)'); fog.addColorStop(1, 'rgba(255,255,255,0.18)'); g.fillStyle = fog; g.fillRect(0, base - h * 0.08, w, h * 0.14); } }],
  ['沙丘', (g, w, h, R) => { const p = BG_PAL.dune[Math.floor(R() * 3)]; bgSky(g, w, h, [p[0], '#fffaf2']);
    bgGlow(g, w * (0.15 + R() * 0.7), h * 0.28, Math.min(w, h) * 0.22, '#ffffff', 0.9);
    for (let k = 1; k < 5; k++) { const y0 = h * (0.45 + k * 0.12), ph = R() * 6.28, f = 0.6 + R() * 0.8;
      g.beginPath(); g.moveTo(0, h);
      for (let x = 0; x <= w; x += 5) g.lineTo(x, y0 - Math.sin(x / w * f * 3.14 + ph) * h * 0.08 - Math.sin(x / w * 5 + ph) * h * 0.01);
      g.lineTo(w, h); g.closePath(); const gr = g.createLinearGradient(0, y0 - h * 0.1, w, h); gr.addColorStop(0, p[k]); gr.addColorStop(1, p[Math.min(4, k + 1)]); g.fillStyle = gr; g.fill(); } }]
];
function bgDark(){ try { const c = getComputedStyle(document.documentElement).getPropertyValue('--bg').trim(); const m = c.match(/^#([0-9a-f]{6})$/i); if (!m) return false; const n = parseInt(m[1], 16); return ((n >> 16) + ((n >> 8) & 255) + (n & 255)) / 3 < 100; } catch (e) { return false; } }
function bgDraw(){
  if (!BGA.on || BGA.theme < 0) return;
  let c = document.getElementById('bgArt');
  if (!c) { c = document.createElement('canvas'); c.id = 'bgArt'; c.setAttribute('aria-hidden', 'true'); document.body.insertBefore(c, document.body.firstChild); }
  const dpr = Math.min(window.devicePixelRatio || 1, 1.5), w = Math.max(320, window.innerWidth), h = Math.max(320, window.innerHeight);
  c.width = Math.round(w * dpr); c.height = Math.round(h * dpr);
  const g = c.getContext('2d'); if (!g) return;
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  try { BG_SCENES[BGA.theme][1](g, w, h, bgRng(BGA.seed)); } catch (e) {}
  // a light wash of the page colour so small text right on the background still reads
  const dark = bgDark(); g.globalAlpha = dark ? 0.42 : 0.16; g.fillStyle = dark ? '#000000' : '#ffffff'; g.fillRect(0, 0, w, h); g.globalAlpha = 1;
  const n = document.querySelector('.bg-name'); if (n) n.textContent = BG_SCENES[BGA.theme][0];
}
function bgPick(){
  let k = Math.floor(Math.random() * BG_SCENES.length);
  if (k === BGA.theme) k = (k + 1 + Math.floor(Math.random() * (BG_SCENES.length - 1))) % BG_SCENES.length;
  BGA.theme = k; BGA.seed = Math.floor(Math.random() * 4294967296);
}
function bgSet(on){
  BGA.on = on; try { ls.set('bgArt', on); } catch (e) {}
  document.documentElement.classList.toggle('bg-art', on);
  if (on) { if (BGA.theme < 0) bgPick(); bgDraw(); }
  const b = document.querySelector('.bg-onoff'); if (b) b.textContent = on ? '背景：开' : '背景：关';
  const n = document.querySelector('.bg-name'); if (n) n.hidden = !on;
}
function bgCtlPlace(){
  if (document.querySelector('.bg-ctl')) return;
  const at = document.querySelector('.fs-ctl') || document.getElementById('sideBtn');
  if (!at) return;
  at.insertAdjacentHTML('afterend', '<span class="bg-ctl"><button type="button" class="bg-next" title="随机换一张背景图">🎨 换一张</button>' +
    '<button type="button" class="bg-onoff" title="打开 / 关掉背景图">' + (BGA.on ? '背景：开' : '背景：关') + '</button><span class="bg-name"' + (BGA.on ? '' : ' hidden') + '></span></span>');
}
if (typeof document !== 'undefined' && typeof window !== 'undefined' && !/[?&]nobg=1/.test(location.search)) {
  BGA.on = ls.get('bgArt', true) !== false;
  const qk = (location.search.match(/[?&]bg=(\d+)/) || [])[1];   // tests / screenshots: ?bg=K picks scene K
  if (qk !== undefined) { BGA.theme = (+qk) % BG_SCENES.length; BGA.seed = 12345 + (+qk); }
  const start = () => { bgCtlPlace(); bgSet(BGA.on); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else setTimeout(start, 0);
  window.addEventListener('resize', () => { clearTimeout(BGA.timer); BGA.timer = setTimeout(bgDraw, 250); });
  try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => setTimeout(bgDraw, 50)); } catch (e) {}
  document.addEventListener('click', e => {
    if (!e.target.closest) return;
    if (e.target.closest('.bg-next')) { if (!BGA.on) bgSet(true); bgPick(); bgDraw(); }
    else if (e.target.closest('.bg-onoff')) bgSet(!BGA.on);
  });
}
"""
sub("/* ---------- v204 简单的刷题总结 (patch_sumsimple.py) ---------- */", JS + "/* ---------- v204 简单的刷题总结 (patch_sumsimple.py) ---------- */")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_bgart: 🎨 随机背景 (8 scenes)')
