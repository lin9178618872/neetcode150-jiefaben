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
#bgPanel{position:fixed;inset:0;z-index:10000;display:grid;place-items:center;background:rgba(10,14,20,.45);padding:16px}
#bgPanel[hidden]{display:none}
.bgp-box{width:min(960px,100%);max-height:calc(100vh - 32px);overflow:auto;background:var(--surface);color:var(--ink);border-radius:16px;padding:16px 18px;box-shadow:0 20px 60px rgba(0,0,0,.3)}
.bgp-h{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:baseline}.bgp-h b{font-size:17px}
.bgp-tip,.bgp-now{font-size:13px;color:var(--muted);margin:4px 0}
.bgp-btns{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 12px}
.bgp-btns button{border:1px solid var(--line);background:var(--surface-2);color:var(--ink);border-radius:8px;padding:4px 12px;font:600 13px/1.6 var(--sans);cursor:pointer}
.bgp-btns button:hover{border-color:var(--accent);color:var(--accent)}
.bgp-part h4{margin:14px 0 8px;font:700 15px/1.5 var(--sans);color:var(--ink)}.bgp-part h4 span{margin-left:10px;font:400 12.5px/1.5 var(--sans);color:var(--muted)}
.bgp-it{position:relative}.bgp-fx{position:absolute;top:8px;left:8px;padding:0 7px;border-radius:999px;background:rgba(0,0,0,.55);color:#fff;font:600 11.5px/1.7 var(--sans);font-style:normal}
.bgp-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}
.bgp-it{display:grid;gap:4px;padding:4px;border:2px solid transparent;border-radius:12px;background:none;cursor:pointer;color:var(--ink);font:600 12.5px/1.4 var(--sans)}
.bgp-it canvas{width:100%;height:auto;aspect-ratio:16/10;border-radius:9px;display:block}
.bgp-it:hover{border-color:var(--line)}.bgp-it.on{border-color:var(--accent);background:var(--accent-soft,transparent)}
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
      g.lineTo(w, h); g.closePath(); const gr = g.createLinearGradient(0, y0 - h * 0.1, w, h); gr.addColorStop(0, p[k]); gr.addColorStop(1, p[Math.min(4, k + 1)]); g.fillStyle = gr; g.fill(); } }],
  ['樱花', (g, w, h, R) => { const v = Math.floor(R() * 3), sky = [['#fde7ef', '#e8f1ff'], ['#ffeef3', '#fff6e6'], ['#f4e8ff', '#e4f6ff']][v]; bgSky(g, w, h, sky);
    bgGlow(g, w * (0.6 + R() * 0.3), h * 0.3, Math.min(w, h) * 0.4, '#ffffff', 0.7);
    const br = (x, y, a, len, wd, d) => { if (d > 7 || len < 6) { for (let k = 0; k < 4; k++) { g.fillStyle = ['#ffb7cc', '#ffc9d8', '#ff9fbc', '#fff0f5'][Math.floor(R() * 4)];
        g.beginPath(); g.arc(x + (R() - 0.5) * 22, y + (R() - 0.5) * 22, 4 + R() * 7, 0, 6.29); g.fill(); } return; }
      const x2 = x + Math.cos(a) * len, y2 = y + Math.sin(a) * len; g.strokeStyle = '#4a3036'; g.lineWidth = wd; g.lineCap = 'round';
      g.beginPath(); g.moveTo(x, y); g.lineTo(x2, y2); g.stroke();
      br(x2, y2, a - 0.3 - R() * 0.4, len * (0.68 + R() * 0.15), wd * 0.7, d + 1); br(x2, y2, a + 0.2 + R() * 0.4, len * (0.62 + R() * 0.15), wd * 0.7, d + 1); };
    const left = R() < 0.5; br(left ? -10 : w + 10, h * (0.1 + R() * 0.2), left ? 0.25 : 3.14 - 0.25, Math.min(w, h) * 0.2, 14, 0);
    for (let k = 0; k < 140; k++) { g.save(); g.translate(R() * w, R() * h); g.rotate(R() * 6.28); g.globalAlpha = 0.35 + R() * 0.5; g.fillStyle = ['#ffb7cc', '#ffd1df', '#ff9fbc'][k % 3];
      g.beginPath(); g.ellipse(0, 0, 4 + R() * 4, 2 + R() * 2, 0, 0, 6.29); g.fill(); g.restore(); } }],
  ['雪山', (g, w, h, R) => { const v = Math.floor(R() * 3), sky = [['#5ea6e6', '#cfe7ff', '#ffffff'], ['#7f8fd6', '#d9d6ff', '#fff5f0'], ['#4aa3c7', '#bfeaf5', '#f5fbff']][v]; bgSky(g, w, h, sky);
    const peak = (base, amp, col, snow) => { const pts = [], n = 9 + Math.floor(R() * 5); for (let k = 0; k <= n; k++) pts.push([k / n * w, base - (k % 2 ? amp * (0.6 + R() * 0.4) : amp * (0.1 + R() * 0.35))]);
      g.beginPath(); g.moveTo(0, h); pts.forEach(p => g.lineTo(p[0], p[1])); g.lineTo(w, h); g.closePath(); g.fillStyle = col; g.fill();
      if (snow) { g.save(); g.clip(); const top = Math.min(...pts.map(p => p[1])); const s = g.createLinearGradient(0, top, 0, top + amp * 0.55); s.addColorStop(0, '#ffffff'); s.addColorStop(0.7, 'rgba(255,255,255,0.85)'); s.addColorStop(1, 'rgba(255,255,255,0)');
        g.fillStyle = s; g.fillRect(0, top, w, amp * 0.6); g.restore(); } };
    peak(h * 0.62, h * 0.38, ['#6f86a8', '#8a83b8', '#5d8ea3'][v], true); peak(h * 0.8, h * 0.25, ['#3f5677', '#544b7a', '#33606f'][v], true); bgRidge(g, w, h, h * 0.95, h * 0.04, R, ['#1f2d40', '#2a2440', '#18323a'][v], 0.3); }],
  ['城市夜景', (g, w, h, R) => { const v = Math.floor(R() * 3), sky = [['#0b0f2b', '#2a1f5c', '#ff7a8a'], ['#06131f', '#16354d', '#ffb36b'], ['#120a1f', '#3d1f4f', '#ff8fd0']][v]; bgSky(g, w, h, sky);
    for (let k = 0; k < 160; k++) { g.fillStyle = 'rgba(255,255,255,' + R() * 0.7 + ')'; g.fillRect(R() * w, R() * h * 0.5, 1.2, 1.2); }
    for (let layer = 0; layer < 2; layer++) { let x = -10; while (x < w) { const bw = 30 + R() * 70, bh = h * (layer ? 0.18 + R() * 0.3 : 0.3 + R() * 0.35), top = h - bh;
      g.fillStyle = layer ? '#05070f' : '#141a33'; g.fillRect(x, top, bw, bh);
      if (layer) for (let wy = top + 8; wy < h - 6; wy += 11) for (let wx = x + 5; wx < x + bw - 6; wx += 9) if (R() < 0.35) { g.fillStyle = ['#ffd27a', '#fff1b8', '#9ad7ff'][Math.floor(R() * 3)]; g.globalAlpha = 0.5 + R() * 0.5; g.fillRect(wx, wy, 4, 5); g.globalAlpha = 1; }
      x += bw + 2; } } }],
  ['月夜', (g, w, h, R) => { const v = Math.floor(R() * 3); bgSky(g, w, h, [['#0a1a3a', '#1e3c72', '#4b6cb7'], ['#10122b', '#2b2d6e', '#6a5fb5'], ['#061f2a', '#134e5e', '#4f8f9a']][v]);
    for (let k = 0; k < 300; k++) { g.fillStyle = 'rgba(255,255,255,' + R() * 0.8 + ')'; g.fillRect(R() * w, R() * h, 1.2, 1.2); }
    const mx = w * (0.15 + R() * 0.7), my = h * (0.2 + R() * 0.15), mr = Math.min(w, h) * 0.09; bgGlow(g, mx, my, mr * 5, '#fff8dc', 0.35);
    g.fillStyle = '#fdf6dc'; g.beginPath(); g.arc(mx, my, mr, 0, 6.29); g.fill();
    for (let k = 0; k < 6; k++) { g.fillStyle = 'rgba(200,190,160,0.35)'; g.beginPath(); g.arc(mx + (R() - 0.5) * mr * 1.2, my + (R() - 0.5) * mr * 1.2, mr * (0.08 + R() * 0.15), 0, 6.29); g.fill(); }
    for (let k = 0; k < 7; k++) { const y = h * (0.25 + R() * 0.5), x = R() * w; for (let j = 0; j < 6; j++) bgGlow(g, x + j * w * 0.04, y + Math.sin(j) * 8, w * 0.07, '#c9d6ff', 0.12); }
    bgRidge(g, w, h, h * 0.9, h * 0.05, R, '#050a18', 0.3); }],
  ['湖光倒影', (g, w, h, R) => { const v = Math.floor(R() * 3), p = [['#ffcf9f', '#ffe9d1', '#7a9cc6', '#4d6a94'], ['#c9e4ff', '#f2f8ff', '#6c8fb3', '#3f5d80'], ['#ffd1dc', '#fff0f3', '#8a7fb8', '#56508a']][v];
    const wl = h * 0.6; bgSky(g, w, wl, [p[0], p[1]]); bgGlow(g, w * (0.3 + R() * 0.4), wl * 0.6, Math.min(w, h) * 0.3, '#ffffff', 0.7);
    const ph = R() * 6.28, f = 1.5 + R() * 2, ridge = x => wl - h * (0.12 + 0.08 * Math.sin(x / w * f * 3.14 + ph) + 0.04 * Math.sin(x / w * 11 + ph));
    g.beginPath(); g.moveTo(0, wl); for (let x = 0; x <= w; x += 4) g.lineTo(x, ridge(x)); g.lineTo(w, wl); g.closePath(); g.fillStyle = p[2]; g.fill();
    const water = g.createLinearGradient(0, wl, 0, h); water.addColorStop(0, p[1]); water.addColorStop(1, p[3]); g.fillStyle = water; g.fillRect(0, wl, w, h - wl);
    g.globalAlpha = 0.5; g.beginPath(); g.moveTo(0, wl); for (let x = 0; x <= w; x += 4) g.lineTo(x, 2 * wl - ridge(x)); g.lineTo(w, wl); g.closePath(); g.fillStyle = p[2]; g.fill(); g.globalAlpha = 1;
    for (let k = 0; k < 60; k++) { g.fillStyle = 'rgba(255,255,255,' + (0.15 + R() * 0.25) + ')'; g.fillRect(R() * w, wl + R() * (h - wl), 20 + R() * 60, 1.2); } }],
  ['海底', (g, w, h, R) => { const v = Math.floor(R() * 3); bgSky(g, w, h, [['#7fe3e8', '#1b8aa8', '#0b3d5c'], ['#9be7ff', '#2f7fd1', '#16285c'], ['#a8f0d0', '#1f9a8a', '#0b3b3f']][v]);
    g.globalCompositeOperation = 'lighter';
    for (let k = 0; k < 7; k++) { const x = R() * w, wd = w * (0.03 + R() * 0.06), gr = g.createLinearGradient(0, 0, 0, h * 0.9); gr.addColorStop(0, 'rgba(255,255,255,0.18)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + wd, 0); g.lineTo(x + wd * 3 + w * 0.1, h); g.lineTo(x + w * 0.1, h); g.closePath(); g.fill(); }
    g.globalCompositeOperation = 'source-over';
    for (let k = 0; k < 40; k++) { const r = 2 + R() * 7; g.strokeStyle = 'rgba(255,255,255,0.5)'; g.lineWidth = 1; g.beginPath(); g.arc(R() * w, R() * h, r, 0, 6.29); g.stroke(); }
    for (let k = 0; k < 16; k++) { const x = R() * w, ht = h * (0.15 + R() * 0.25); g.strokeStyle = ['#2e7d5b', '#3f9f6a', '#1f5e4a'][k % 3]; g.lineWidth = 4 + R() * 4;
      g.beginPath(); g.moveTo(x, h); for (let y = 0; y < ht; y += 8) g.lineTo(x + Math.sin(y / 30 + k) * 10, h - y); g.stroke(); } }],
  ['草原', (g, w, h, R) => { const v = Math.floor(R() * 3); bgSky(g, w, h, [['#6ec3f4', '#d4f0ff'], ['#9bd4ff', '#fff6dc'], ['#7fb8f0', '#ffe8f0']][v]);
    for (let k = 0; k < 6; k++) { const y = h * (0.1 + R() * 0.3), x = R() * w; for (let j = 0; j < 6; j++) bgGlow(g, x + (j - 3) * w * 0.03, y + Math.sin(j * 2) * 6, w * 0.05, '#ffffff', 0.35); }
    const greens = [['#9fdc7a', '#6fbf5a', '#469c46', '#2f7a3a'], ['#c5e17a', '#94c75a', '#64a243', '#3f7d33'], ['#a6e3a1', '#74c27a', '#4a9e5c', '#2f7547']][v];
    for (let k = 0; k < 4; k++) { const y0 = h * (0.55 + k * 0.11), ph = R() * 6.28; g.beginPath(); g.moveTo(0, h);
      for (let x = 0; x <= w; x += 6) g.lineTo(x, y0 - Math.sin(x / w * 3.14 * (1 + k * 0.4) + ph) * h * 0.05); g.lineTo(w, h); g.closePath(); g.fillStyle = greens[k]; g.fill(); }
    for (let k = 0; k < 220; k++) { g.fillStyle = ['#ffffff', '#ffe066', '#ff8fb1', '#c7a3ff'][k % 4]; g.globalAlpha = 0.8; g.beginPath(); g.arc(R() * w, h * (0.72 + R() * 0.28), 1.5 + R() * 2, 0, 6.29); g.fill(); } g.globalAlpha = 1; }],
  ['彩霞', (g, w, h, R) => { const v = Math.floor(R() * 3), cs = [['#ff9a9e', '#fad0c4', '#a18cd1', '#fbc2eb', '#84fab0'], ['#89f7fe', '#66a6ff', '#fddb92', '#f6d365', '#c2e9fb'], ['#ffecd2', '#fcb69f', '#a1c4fd', '#c2ffd8', '#e0c3fc']][v];
    g.fillStyle = cs[0]; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 9; k++) bgGlow(g, R() * w, R() * h, Math.max(w, h) * (0.3 + R() * 0.35), cs[1 + k % 4], 0.65);
    for (let k = 0; k < 30; k++) { g.strokeStyle = 'rgba(255,255,255,0.12)'; g.lineWidth = 1 + R() * 2; g.beginPath(); const y = R() * h; g.moveTo(0, y);
      g.bezierCurveTo(w * 0.3, y + (R() - 0.5) * h * 0.3, w * 0.7, y + (R() - 0.5) * h * 0.3, w, y + (R() - 0.5) * h * 0.2); g.stroke(); } }]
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
  const n = document.querySelector('.bg-name'); if (n) n.textContent = bgLabel();
  // v207 ✨ the still picture is kept; the moving things are drawn over it every frame
  BGA.base = document.createElement('canvas'); BGA.base.width = c.width; BGA.base.height = c.height; BGA.base.getContext('2d').drawImage(c, 0, 0);
  BGA.cv = c; BGA.g = g; BGA.w = w; BGA.h = h; BGA.dpr = dpr; BGA.dim = dark ? 0.6 : 1;
  bgFxInit(); bgMotionRun();
}
/* ---------- v207 ✨ 动态背景 (user: 「有没有动态的图片加上去」) ----------
   each scene gets a moving layer: stars twinkle (+ a shooting star now and then), petals / snow fall, bubbles rise, glints on
   water, soft light orbs drift, fireflies, dandelion seeds, sand dust. ~30 frames a second, paused while the tab is hidden;
   「动态：开 / 关」 (ls bgMotion; default off when the system asks for reduced motion). */
const BG_FX = {'晨曦': 'orbs', '远山': 'orbs', '星空': 'stars', '极光': 'stars', '海浪': 'glint', '花海光斑': 'orbs', '森林': 'motes', '沙丘': 'dust',
  '樱花': 'petals', '雪山': 'snow', '城市夜景': 'stars', '月夜': 'stars', '湖光倒影': 'glint', '海底': 'bubbles', '草原': 'seeds', '彩霞': 'orbs'};
function bgMotionOn(){
  let d = true; try { d = !matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
  try { const f = bgFixed(); if (f && typeof f.m === 'boolean') return f.m; } catch (e) {}   // v208: a picked picture is 动态 or 静态 itself
  try { const v = ls.get('bgMotion', null); return v === null ? d : v !== false; } catch (e) { return d; }
}
function bgSprite(color, r){
  const c = document.createElement('canvas'); c.width = c.height = r * 2; const g = c.getContext('2d'), gr = g.createRadialGradient(r, r, 0, r, r, r);
  gr.addColorStop(0, color); gr.addColorStop(0.35, color.replace(/[\d.]+\)$/, '0.45)')); gr.addColorStop(1, color.replace(/[\d.]+\)$/, '0)')); g.fillStyle = gr; g.fillRect(0, 0, 2 * r, 2 * r); return c;
}
function bgFxInit(){
  const w = BGA.w, h = BGA.h, kind = BG_FX[BG_SCENES[BGA.theme][0]] || 'orbs', area = Math.max(0.4, w * h / (1280 * 800)), R = Math.random, P = [];
  const n = b => Math.round(b * area);
  BGA.kind = kind; BGA.t = 0; BGA.shoot = null; BGA.nextShoot = 3 + R() * 5;
  if (kind === 'stars') for (let k = 0; k < n(110); k++) P.push({x: R() * w, y: R() * h * 0.75, r: 0.6 + R() * 1.6, s: 1 + R() * 3, p: R() * 6.28});
  if (kind === 'petals') for (let k = 0; k < n(45); k++) P.push({x: R() * w, y: R() * h, vy: 25 + R() * 35, a: R() * 6.28, va: (R() - 0.5) * 2, sw: R() * 6.28, r: 3 + R() * 4, c: ['#ffb7cc', '#ffd1df', '#ff9fbc'][k % 3]});
  if (kind === 'snow') for (let k = 0; k < n(120); k++) P.push({x: R() * w, y: R() * h, vy: 15 + R() * 40, sw: R() * 6.28, r: 0.8 + R() * 2.4});
  if (kind === 'bubbles') for (let k = 0; k < n(40); k++) P.push({x: R() * w, y: R() * h, vy: 18 + R() * 40, sw: R() * 6.28, r: 2 + R() * 7});
  if (kind === 'glint') for (let k = 0; k < n(70); k++) P.push({x: R() * w, y: h * (0.6 + R() * 0.4), l: 8 + R() * 30, s: 1 + R() * 3, p: R() * 6.28});
  if (kind === 'orbs') { BGA.spr = bgSprite('rgba(255,255,255,0.9)', 64); for (let k = 0; k < n(16); k++) P.push({x: R() * w, y: R() * h, vx: (R() - 0.5) * 14, vy: (R() - 0.5) * 8, r: 20 + R() * 60, p: R() * 6.28}); }
  if (kind === 'motes') { BGA.spr = bgSprite('rgba(255,240,150,0.95)', 24); for (let k = 0; k < n(40); k++) P.push({x: R() * w, y: h * (0.3 + R() * 0.7), vx: (R() - 0.5) * 20, vy: (R() - 0.5) * 20, r: 6 + R() * 8, p: R() * 6.28}); }
  if (kind === 'dust') for (let k = 0; k < n(90); k++) P.push({x: R() * w, y: h * (0.4 + R() * 0.6), vx: 20 + R() * 50, vy: (R() - 0.5) * 6, r: 0.6 + R() * 1.4});
  if (kind === 'seeds') for (let k = 0; k < n(26); k++) P.push({x: R() * w, y: R() * h, vx: 12 + R() * 22, vy: -(6 + R() * 14), sw: R() * 6.28, r: 4 + R() * 4});
  BGA.P = P;
}
function bgFxFrame(dt){
  const g = BGA.g, w = BGA.w, h = BGA.h, t = (BGA.t += dt), P = BGA.P, kind = BGA.kind, dim = BGA.dim;
  g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(BGA.base, 0, 0); g.setTransform(BGA.dpr, 0, 0, BGA.dpr, 0, 0);
  const wrap = q => { if (q.y > h + 20) { q.y = -20; q.x = Math.random() * w; } if (q.y < -30) { q.y = h + 20; q.x = Math.random() * w; } if (q.x > w + 30) q.x = -30; if (q.x < -30) q.x = w + 30; };
  if (kind === 'stars') {
    g.fillStyle = '#ffffff';
    for (const q of P) { g.globalAlpha = dim * (0.25 + 0.75 * Math.abs(Math.sin(t * q.s + q.p))); g.beginPath(); g.arc(q.x, q.y, q.r, 0, 6.29); g.fill(); }
    if (!BGA.shoot && t > BGA.nextShoot) { BGA.shoot = {x: Math.random() * w * 0.7 + w * 0.2, y: Math.random() * h * 0.3, life: 0}; BGA.nextShoot = t + 5 + Math.random() * 8; }
    const s = BGA.shoot;
    if (s) { s.life += dt; const x = s.x - s.life * 520, y = s.y + s.life * 260, gr = g.createLinearGradient(x, y, x + 120, y - 60);
      gr.addColorStop(0, 'rgba(255,255,255,0.95)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.globalAlpha = dim * Math.max(0, 1 - s.life / 1.1);
      g.strokeStyle = gr; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 120, y - 60); g.stroke(); if (s.life > 1.1) BGA.shoot = null; }
  } else if (kind === 'petals') {
    for (const q of P) { q.y += q.vy * dt; q.x += Math.sin(t * 1.3 + q.sw) * 30 * dt + 12 * dt; q.a += q.va * dt; wrap(q);
      g.save(); g.translate(q.x, q.y); g.rotate(q.a); g.globalAlpha = 0.85 * dim; g.fillStyle = q.c; g.beginPath(); g.ellipse(0, 0, q.r, q.r * 0.55, 0, 0, 6.29); g.fill(); g.restore(); }
  } else if (kind === 'snow') {
    g.fillStyle = '#ffffff';
    for (const q of P) { q.y += q.vy * dt; q.x += Math.sin(t + q.sw) * 14 * dt; wrap(q); g.globalAlpha = 0.85 * dim; g.beginPath(); g.arc(q.x, q.y, q.r, 0, 6.29); g.fill(); }
  } else if (kind === 'bubbles') {
    g.strokeStyle = 'rgba(255,255,255,0.75)'; g.lineWidth = 1.2;
    for (const q of P) { q.y -= q.vy * dt; q.x += Math.sin(t * 2 + q.sw) * 10 * dt; wrap(q); g.globalAlpha = dim; g.beginPath(); g.arc(q.x, q.y, q.r, 0, 6.29); g.stroke();
      g.globalAlpha = 0.5 * dim; g.beginPath(); g.arc(q.x - q.r * 0.35, q.y - q.r * 0.35, q.r * 0.25, 0, 6.29); g.stroke(); }
  } else if (kind === 'glint') {
    g.fillStyle = '#fffbe8';
    for (const q of P) { const a = Math.max(0, Math.sin(t * q.s + q.p)); g.globalAlpha = 0.6 * a * a * dim; g.fillRect(q.x - q.l / 2, q.y, q.l, 1.6); }
  } else if (kind === 'orbs' || kind === 'motes') {
    for (const q of P) { q.x += q.vx * dt; q.y += q.vy * dt; if (kind === 'motes') { q.vx += (Math.random() - 0.5) * 40 * dt; q.vy += (Math.random() - 0.5) * 40 * dt; q.vx = Math.max(-25, Math.min(25, q.vx)); q.vy = Math.max(-25, Math.min(25, q.vy)); }
      wrap(q); g.globalAlpha = dim * (kind === 'orbs' ? 0.22 + 0.12 * Math.sin(t * 0.6 + q.p) : 0.35 + 0.6 * Math.abs(Math.sin(t * 1.5 + q.p)));
      g.drawImage(BGA.spr, q.x - q.r, q.y - q.r, q.r * 2, q.r * 2); }
  } else if (kind === 'dust') {
    g.fillStyle = '#fff3d6';
    for (const q of P) { q.x += q.vx * dt; q.y += q.vy * dt; wrap(q); g.globalAlpha = 0.55 * dim; g.fillRect(q.x, q.y, q.r * 2, q.r); }
  } else if (kind === 'seeds') {
    g.strokeStyle = 'rgba(255,255,255,0.9)'; g.fillStyle = '#ffffff'; g.lineWidth = 0.8;
    for (const q of P) { q.x += q.vx * dt + Math.sin(t + q.sw) * 8 * dt; q.y += q.vy * dt + Math.cos(t * 0.8 + q.sw) * 6 * dt; wrap(q); g.globalAlpha = 0.9 * dim;
      g.beginPath(); g.arc(q.x, q.y, 1.4, 0, 6.29); g.fill(); g.beginPath();
      for (let k = 0; k < 7; k++) { const a = k / 7 * 6.28 + t * 0.3; g.moveTo(q.x, q.y); g.lineTo(q.x + Math.cos(a) * q.r, q.y + Math.sin(a) * q.r); } g.stroke(); }
  }
  g.globalAlpha = 1;
}
function bgMotionStop(){ cancelAnimationFrame(BGA.raf || 0); clearInterval(BGA.iv || 0); clearInterval(BGA.wd || 0); BGA.raf = BGA.iv = BGA.wd = 0; }
function bgMotionRun(){
  bgMotionStop();
  if (!BGA.on || !bgMotionOn() || !BGA.base || document.hidden || /[?&]nomotion=1/.test(location.search)) return;
  let last = 0;
  const step = ts => { const dt = last ? Math.min(0.1, (ts - last) / 1000) : 0.033; last = ts; BGA.lastFrame = performance.now();
    try { bgFxFrame(dt); } catch (e) { window.__bgErr = String(e && e.stack || e); bgMotionStop(); } };
  const tick = ts => { BGA.raf = requestAnimationFrame(tick); if (ts - last >= 32) step(ts); };
  BGA.lastFrame = performance.now(); BGA.raf = requestAnimationFrame(tick);
  // where frames stop coming (some embedded or headless views), a timer takes over
  BGA.wd = setInterval(() => {
    if (BGA.iv || document.hidden) return;
    if (performance.now() - BGA.lastFrame > 600) { cancelAnimationFrame(BGA.raf || 0); BGA.raf = 0; BGA.iv = setInterval(() => step(performance.now()), 33); }
  }, 500);
}
function bgMotionSet(on){
  try { ls.set('bgMotion', on); } catch (e) {}
  document.querySelectorAll('.bg-motion').forEach(b => { b.textContent = on ? '✨ 动态：开' : '✨ 动态：关'; });
  if (on) bgMotionRun(); else { bgMotionStop(); if (BGA.g && BGA.base) { BGA.g.setTransform(1, 0, 0, 1, 0, 0); BGA.g.drawImage(BGA.base, 0, 0); } }
}
function bgPick(){
  let k = Math.floor(Math.random() * BG_SCENES.length);
  if (k === BGA.theme) k = (k + 1 + Math.floor(Math.random() * (BG_SCENES.length - 1))) % BG_SCENES.length;
  BGA.theme = k; BGA.seed = Math.floor(Math.random() * 4294967296);
}
/* v206 选背景: a panel of small pictures; clicking one keeps it for good (ls 'bgFix' = {t, s}); 「🎲 每次随机」 goes back to a new
   random one on every visit (user: 「给我更多背景图片，并且能够自定义喜欢哪张就设置哪张不用改」) */
function bgFixed(){ try { const f = ls.get('bgFix', null); return f && f.t >= 0 && f.t < BG_SCENES.length ? f : null; } catch (e) { return null; } }
function bgLabel(){ const f = bgFixed(); return BGA.theme < 0 ? '' : BG_SCENES[BGA.theme][0] + ' · ' + (bgMotionOn() ? '动态' : '静态') + (f ? '（固定）' : '（每次随机）'); }
function bgSet(on){
  BGA.on = on; try { ls.set('bgArt', on); } catch (e) {}
  document.documentElement.classList.toggle('bg-art', on);
  if (on) { if (BGA.theme < 0) bgPick(); bgDraw(); } else bgMotionStop();
  document.querySelectorAll('.bg-onoff').forEach(b => { b.textContent = on ? '背景：开' : '背景：关'; });
  const n = document.querySelector('.bg-name'); if (n) { n.hidden = !on; n.textContent = bgLabel(); }
}
function bgCtlPlace(){
  if (document.querySelector('.bg-ctl')) return;
  const at = document.querySelector('.fs-ctl') || document.getElementById('sideBtn');
  if (!at) return;
  at.insertAdjacentHTML('afterend', '<span class="bg-ctl"><button type="button" class="bg-open" title="挑一张喜欢的背景图，或者每次随机">🖼️ 选背景</button>' +
    '<span class="bg-name"' + (BGA.on ? '' : ' hidden') + '></span></span>');
}
function bgThumb(t, s){
  const c = document.createElement('canvas'), w = 240, h = 150; c.width = w; c.height = h;
  try { BG_SCENES[t][1](c.getContext('2d'), w, h, bgRng(s)); } catch (e) {}
  return c;
}
/* v208 the panel in two parts (user: 「给我分开哪些动态哪些静态」): ✨ 动态背景 and 🖼️ 静态背景, one picture per scene in each;
   a pick remembers its own 动态 / 静态 (bgFix.m); two random buttons, one per kind */
function bgPanelFill(){
  const box = document.querySelector('#bgPanel .bgp-parts'); if (!box) return;
  const f = bgFixed(), fm = f ? bgMotionOn() : null; box.innerHTML = '';
  BGA.batch = [];
  [[true, '✨ 动态背景', '会动：星星闪、流星、花瓣和雪飘落、泡泡往上冒、水面闪光……'], [false, '🖼️ 静态背景', '不会动，最安静、最省电']].forEach(([m, title, tip]) => {
    const sec = document.createElement('section'); sec.className = 'bgp-part'; sec.innerHTML = '<h4>' + title + '<span>' + tip + '</span></h4><div class="bgp-grid"></div>';
    const grid = sec.querySelector('.bgp-grid'), items = BG_SCENES.map((sc, t) => [t, Math.floor(Math.random() * 4294967296), m]);
    if (f && fm === m) items.unshift([f.t, f.s, m]);
    items.forEach(([t, sd], k) => {
      const i = BGA.batch.push([t, sd, m]) - 1, cur = f && fm === m && k === 0;
      const b = document.createElement('button'); b.type = 'button'; b.className = 'bgp-it' + (cur ? ' on' : ''); b.dataset.i = i;
      b.title = '一直用这张：' + BG_SCENES[t][0] + (m ? '（动态）' : '（静态）');
      b.appendChild(bgThumb(t, sd)); b.insertAdjacentHTML('beforeend', (m ? '<em class="bgp-fx">✨ 会动</em>' : '') + '<span>' + BG_SCENES[t][0] + (cur ? ' · 现在用的' : '') + '</span>');
      grid.appendChild(b);
    });
    box.appendChild(sec);
  });
}
function bgPanelNote(){
  const n = document.querySelector('#bgPanel .bgp-now'), f = bgFixed();
  if (n) n.textContent = !BGA.on ? '背景现在关着。点一张图就会打开并固定用它。' : f ? '现在固定用：' + BG_SCENES[f.t][0] + (bgMotionOn() ? '（动态）' : '（静态）') + '，以后打开都是这张'
    : '现在是每次打开随机换一张' + (bgMotionOn() ? '动态' : '静态') + '的：' + (BGA.theme >= 0 ? BG_SCENES[BGA.theme][0] : '');
}
function bgPanelOpen(){
  let p = document.getElementById('bgPanel');
  if (!p) {
    document.body.insertAdjacentHTML('beforeend', '<div id="bgPanel" role="dialog" aria-label="选背景"><div class="bgp-box">' +
      '<div class="bgp-h"><b>🖼️ 选背景图</b><span class="bgp-tip">上面是会动的，下面是不会动的。点一张，就一直用它，不会再自己换。</span></div>' +
      '<p class="bgp-now"></p>' +
      '<div class="bgp-btns"><button type="button" class="bgp-rand" data-m="1">🎲 每次随机 · 动态</button><button type="button" class="bgp-rand" data-m="0">🎲 每次随机 · 静态</button>' +
      '<button type="button" class="bgp-more">🔄 换一批小图</button><button type="button" class="bg-onoff">' + (BGA.on ? '背景：开' : '背景：关') + '</button><button type="button" class="bgp-done">完成</button></div>' +
      '<div class="bgp-parts"></div></div></div>');
    p = document.getElementById('bgPanel');
  }
  p.hidden = false; bgPanelFill(); bgPanelNote();
}
if (typeof document !== 'undefined' && typeof window !== 'undefined' && !/[?&]nobg=1/.test(location.search)) {
  BGA.on = ls.get('bgArt', true) !== false;
  const fx = bgFixed(); if (fx) { BGA.theme = fx.t; BGA.seed = fx.s; }
  const qk = (location.search.match(/[?&]bg=(\d+)/) || [])[1];   // tests / screenshots: ?bg=K picks scene K
  if (qk !== undefined) { BGA.theme = (+qk) % BG_SCENES.length; BGA.seed = 12345 + (+qk); }
  const start = () => { bgCtlPlace(); bgSet(BGA.on); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else setTimeout(start, 0);
  window.addEventListener('resize', () => { clearTimeout(BGA.timer); BGA.timer = setTimeout(bgDraw, 250); });
  try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => setTimeout(bgDraw, 50)); } catch (e) {}
  document.addEventListener('visibilitychange', () => { if (document.hidden) bgMotionStop(); else bgMotionRun(); });
  document.addEventListener('keydown', e => { const p = document.getElementById('bgPanel'); if (e.key === 'Escape' && p && !p.hidden) p.hidden = true; });
  document.addEventListener('click', e => {
    const tg = e.target; if (!tg.closest) return;
    const p = document.getElementById('bgPanel');
    if (tg.closest('.bg-open')) { bgPanelOpen(); return; }
    if (tg.closest('.bg-onoff')) { bgSet(!BGA.on); bgPanelNote(); return; }
    if (tg.closest('.bg-motion')) { bgMotionSet(!bgMotionOn()); return; }
    if (!p || p.hidden) return;
    const it = tg.closest('.bgp-it');
    if (it) { const [t, s, m] = BGA.batch[+it.dataset.i]; BGA.theme = t; BGA.seed = s; ls.set('bgFix', {t: t, s: s, m: m}); bgSet(true);
      p.querySelectorAll('.bgp-it').forEach(x => x.classList.toggle('on', x === it)); bgPanelNote(); return; }
    const rb = tg.closest('.bgp-rand');
    if (rb) { ls.set('bgFix', null); ls.set('bgMotion', rb.dataset.m === '1'); bgPick(); bgSet(true); p.querySelectorAll('.bgp-it').forEach(x => x.classList.remove('on')); bgPanelNote(); return; }
    if (tg.closest('.bgp-more')) { bgPanelFill(); return; }
    if (tg.closest('.bgp-done') || tg === p) p.hidden = true;
  });
}
"""
sub("/* ---------- v204 简单的刷题总结 (patch_sumsimple.py) ---------- */", JS + "/* ---------- v204 简单的刷题总结 (patch_sumsimple.py) ---------- */")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_bgart: 🎨 随机背景 + 选背景 (16 scenes) + ✨ 动态')
