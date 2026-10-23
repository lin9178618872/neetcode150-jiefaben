# One-off patch: lets the ask panel switch between Claude (membership, online),
# the Claude API with the user's own key, and any OpenAI-compatible endpoint (offline copy).
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end
# Replace a whole top-level function: from its header up to the line before `stop`.
def swap_fn!(t, header, stop, body)
  a = t.index(header) or raise "fn not found: #{header}"
  b = t.index(stop, a) or raise "stop not found: #{stop}"
  t[a...b] = body
end

# ---------- CSS ----------
rep!(t, ".tier{display:flex;flex-wrap:wrap;", <<~'CSS' + ".tier{display:flex;flex-wrap:wrap;")
.model-row{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;font-size:12.5px;color:var(--muted)}
.model-row select{height:30px;max-width:100%;border:1px solid var(--line);border-radius:7px;background:var(--surface);color:var(--ink);font:inherit;font-size:12.5px;padding:0 8px}
.model-row button{border:1px solid var(--line);background:var(--surface);border-radius:7px;height:30px;padding:0 11px;font-size:12.5px;color:var(--accent)}
.model-row button:hover{border-color:var(--accent)}
.model-row .hint{color:var(--faint)}
.model-cfg{border:1px solid var(--line);border-radius:10px;background:var(--surface);padding:12px 14px;display:grid;gap:10px}
.cfg-note{margin:0;font-size:12.5px;color:var(--muted);line-height:1.65}
.cfg-grid{display:grid;grid-template-columns:auto minmax(0,1fr);gap:8px 10px;align-items:center;font-size:13px}
.cfg-grid input,.cfg-grid select{height:34px;width:100%;min-width:0;border:1px solid var(--line);border-radius:8px;background:var(--surface-2);color:var(--ink);font:inherit;font-size:13px;padding:0 10px}
.cfg-grid input:focus,.cfg-grid select:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-soft)}
.cfg-check{display:flex;align-items:center;gap:6px;font-size:12.5px;color:var(--muted)}
.cfg-actions{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.cfg-actions .btn{padding:5px 12px}
.cfg-msg{font-size:12.5px;color:var(--muted)}
CSS

# ---------- markup: model row + settings box above the tier row ----------
rep!(t, %q{    '<div class="tier" id="askTier"></div>' +},
        %q{    '<div class="model-row" id="askModel"></div>' +
    '<div class="model-cfg" id="askCfg" hidden></div>' +
    '<div class="tier" id="askTier"></div>' +})

# ---------- where we are running ----------
rep!(t, "const pad = n => String(n).padStart(2,'0');",
        "const pad = n => String(n).padStart(2,'0');\nconst IN_ARTIFACT = !!(window.claude && typeof window.claude.use === 'function');")

# ---------- error copy for the API providers ----------
rep!(t, "  upstream_error: '连接中断了，可以再发一次。'\n};", <<~'JS'.chomp)
  upstream_error: '连接中断了，可以再发一次。',
  nokey: '还没填 API Key，点「设置」填一下。',
  nocfg: '还没设置接口地址和模型名，点「设置」填一下。',
  sdk: '加载 Claude SDK 失败，检查一下网络。',
  auth: 'API Key 不对，或者这个 Key 没有权限用这个模型。',
  notfound: '接口地址或模型名不对，检查一下设置。',
  rate: '请求太频繁，或者账户余额 / 额度用完了。',
  network: '连不上这个接口：可能没联网、地址不对，或者这个服务不允许浏览器直接调用。',
  server: '服务暂时繁忙，稍后再试。',
  bad: '请求被拒绝了',
  empty: '没有收到回答内容，换个问法再试一次。'
};
JS

# ---------- providers, settings, calls ----------
rep!(t, "const QUICK_LINE = [", <<~'JS' + "const QUICK_LINE = [")
const A_MODELS = [['claude-opus-5', 'Claude Opus 5（最强，默认）'], ['claude-sonnet-5', 'Claude Sonnet 5（均衡，更便宜）'], ['claude-haiku-4-5', 'Claude Haiku 4.5（最快，最便宜）']];
const O_PRESETS = [
  ['deepseek', 'DeepSeek', 'https://api.deepseek.com/v1', 'deepseek-chat'],
  ['openai', 'OpenAI', 'https://api.openai.com/v1', ''],
  ['openrouter', 'OpenRouter（一个 Key 用很多模型）', 'https://openrouter.ai/api/v1', ''],
  ['ollama', '本地 Ollama（免费，要自己安装）', 'http://localhost:11434/v1', ''],
  ['custom', '自定义', '', '']
];
const PROVIDERS = [['claude', 'Claude 会员'], ['anthropic', 'Claude API · 自己的 Key'], ['openai', '其他模型 · OpenAI 兼容接口']];
const CFG = (() => {
  const saved = ls.get('cfg', {}) || {};
  return {
    anthropic: Object.assign({model: 'claude-opus-5', key: '', remember: true}, saved.anthropic || {}),
    openai: Object.assign({preset: 'deepseek', base: 'https://api.deepseek.com/v1', model: 'deepseek-chat', key: '', remember: true}, saved.openai || {})
  };
})();
function persistCfg(){
  const out = {};
  ['anthropic', 'openai'].forEach(k => { out[k] = Object.assign({}, CFG[k]); if (!CFG[k].remember) out[k].key = ''; });
  ls.set('cfg', out);
}
ASK.provider = IN_ARTIFACT ? 'claude' : (ls.get('provider', 'anthropic') === 'openai' ? 'openai' : 'anthropic');
ASK.cfgOpen = false;
function providerReady(){
  if (ASK.provider === 'claude') return IN_ARTIFACT && !!ASK.sample;
  if (IN_ARTIFACT) return false;
  if (ASK.provider === 'anthropic') return !!(CFG.anthropic.key && CFG.anthropic.model);
  return !!(CFG.openai.base && CFG.openai.model);
}
function setupMsg(){
  return ASK.provider === 'anthropic' ? '先点「设置」填上你的 Claude API Key。' : '先点「设置」填好接口地址和模型名。';
}
function errMsg(e){
  const code = e && e.code;
  let m = ASK_ERR[code] || ASK_ERR.upstream_error;
  if (code === 'bad' && e.message) m += '：' + String(e.message).slice(0, 200);
  return m;
}

let AnthropicSDK = null;
async function loadAnthropicSDK(){
  if (!AnthropicSDK) {
    const mod = await import('https://cdn.jsdelivr.net/npm/@anthropic-ai/sdk@0.127.0/+esm');
    AnthropicSDK = mod.default || mod.Anthropic;
  }
  return AnthropicSDK;
}
function anthropicErr(e, A, text){
  const is = C => !!C && e instanceof C;
  if (is(A.APIUserAbortError)) return {code: 'cancelled', text: text};
  if (is(A.AuthenticationError) || is(A.PermissionDeniedError)) return {code: 'auth', text: text};
  if (is(A.NotFoundError)) return {code: 'notfound', text: text};
  if (is(A.RateLimitError)) return {code: 'rate', text: text};
  if (is(A.BadRequestError)) return {code: 'bad', message: e.message, text: text};
  if (is(A.APIConnectionError)) return {code: 'network', text: text};
  if (is(A.APIError)) return {code: e.status >= 500 ? 'server' : 'bad', message: e.message, text: text};
  return {code: 'network', text: text};
}
async function callAnthropic(sys, msgs, opt){
  const c = CFG.anthropic;
  if (!c.key) throw {code: 'nokey'};
  let A;
  try { A = await loadAnthropicSDK(); } catch (e) { throw {code: 'sdk'}; }
  const client = new A({apiKey: c.key, dangerouslyAllowBrowser: true});
  const params = {model: c.model, max_tokens: 64000, system: sys, messages: msgs};
  let text = '';
  try {
    // Opus 5: let the API re-run a declined request on Anthropic's recommended fallback model.
    const stream = c.model === 'claude-opus-5'
      ? client.beta.messages.stream(Object.assign({}, params, {betas: ['server-side-fallback-2026-07-01'], fallbacks: 'default'}), {signal: opt.signal})
      : client.messages.stream(params, {signal: opt.signal});
    for await (const ev of stream) {
      if (ev.type === 'content_block_start' && ev.content_block && ev.content_block.type === 'fallback') { text = ''; opt.onText(''); }
      else if (ev.type === 'content_block_delta' && ev.delta && ev.delta.type === 'text_delta') { text += ev.delta.text; opt.onText(text); }
    }
    const msg = await stream.finalMessage();
    if (msg.stop_reason === 'refusal') throw {code: 'refused'};
    const blocks = msg.content || [];
    let start = 0;
    blocks.forEach((b, i) => { if (b.type === 'fallback') start = i + 1; });
    const final = blocks.slice(start).filter(b => b.type === 'text').map(b => b.text).join('') || text;
    if (!final.trim()) throw {code: 'empty'};
    return {text: final, truncated: msg.stop_reason === 'max_tokens', model: c.model, fb: start > 0};
  } catch (e) {
    if (e && typeof e.code === 'string' && !(e instanceof Error)) throw e;
    if (opt.signal.aborted) throw {code: 'cancelled', text: text};
    throw anthropicErr(e, A, text);
  }
}
async function callOpenAI(sys, msgs, opt){
  const c = CFG.openai;
  if (!c.base || !c.model) throw {code: 'nocfg'};
  const headers = {'Content-Type': 'application/json'};
  if (c.key) headers.Authorization = 'Bearer ' + c.key;
  let res;
  try {
    res = await fetch(c.base.replace(/\/+$/, '') + '/chat/completions', {
      method: 'POST', headers: headers, signal: opt.signal,
      body: JSON.stringify({model: c.model, stream: true, messages: [{role: 'system', content: sys}].concat(msgs)})
    });
  } catch (e) { throw {code: opt.signal.aborted ? 'cancelled' : 'network'}; }
  if (!res.ok) {
    let m = '';
    try { const j = await res.json(); m = (j.error && (j.error.message || j.error)) || j.message || ''; } catch (e) {}
    const s = res.status;
    throw {code: s === 401 || s === 403 ? 'auth' : s === 404 ? 'notfound' : s === 429 ? 'rate' : s >= 500 ? 'server' : 'bad', message: String(m)};
  }
  const reader = res.body.getReader(), dec = new TextDecoder();
  let buf = '', text = '', truncated = false;
  try {
    for (;;) {
      const r = await reader.read();
      if (r.done) break;
      buf += dec.decode(r.value, {stream: true});
      const lines = buf.split(/\r?\n/); buf = lines.pop();
      for (const line of lines) {
        if (line.indexOf('data:') !== 0) continue;
        const d = line.slice(5).trim();
        if (!d || d === '[DONE]') continue;
        let j; try { j = JSON.parse(d); } catch (e) { continue; }
        if (j.error) throw {code: 'bad', message: String(j.error.message || j.error), text: text};
        const ch = j.choices && j.choices[0];
        if (!ch) continue;
        if (ch.delta && typeof ch.delta.content === 'string' && ch.delta.content) { text += ch.delta.content; opt.onText(text); }
        if (ch.finish_reason === 'length') truncated = true;
      }
    }
  } catch (e) {
    if (e && typeof e.code === 'string' && !(e instanceof Error)) throw e;
    throw {code: opt.signal.aborted ? 'cancelled' : 'network', text: text};
  }
  if (!text.trim()) throw {code: 'empty'};
  return {text: text, truncated: truncated, model: c.model};
}
async function callModel(sys, msgs, opt){
  if (ASK.provider === 'claude') {
    const r = await ASK.sample([{role: 'user', content: sys}].concat(msgs), {cache: false, modelTier: opt.tier, signal: opt.signal, onText: u => opt.onText(u.text)});
    return {text: r.text, truncated: r.truncated, tier: r.modelTierApplied || opt.tier};
  }
  return ASK.provider === 'anthropic' ? callAnthropic(sys, msgs, opt) : callOpenAI(sys, msgs, opt);
}

function renderModelRow(){
  const row = $('#askModel'); if (!row) return;
  const opts = PROVIDERS.map(([v, label]) => {
    const disabled = IN_ARTIFACT ? v !== 'claude' : v === 'claude';
    const tail = disabled ? (IN_ARTIFACT ? '（离线版可用）' : '（只在在线版可用）') : '';
    return '<option value="' + v + '"' + (v === ASK.provider ? ' selected' : '') + (disabled ? ' disabled' : '') + '>' + label + tail + '</option>';
  }).join('');
  let hint = '';
  if (IN_ARTIFACT) hint = '想换其他模型，用离线版网页文件';
  else if (ASK.provider === 'anthropic') hint = providerReady() ? CFG.anthropic.model : '还没填 API Key';
  else if (ASK.provider === 'openai') {
    let host = ''; try { host = new URL(CFG.openai.base).host; } catch (e) {}
    hint = providerReady() ? CFG.openai.model + (host ? ' · ' + host : '') : '还没设置';
  }
  row.innerHTML = '<label for="askProvider">回答模型</label><select id="askProvider">' + opts + '</select>' +
    (ASK.provider !== 'claude' ? '<button type="button" id="askCfgBtn" aria-expanded="' + ASK.cfgOpen + '">' + (ASK.cfgOpen ? '收起设置' : '设置') + '</button>' : '') +
    '<span class="hint">' + esc(hint) + '</span>';
  $('#askTier').hidden = ASK.provider !== 'claude';
}
function renderCfg(){
  const box = $('#askCfg'); if (!box) return;
  if (!ASK.cfgOpen || IN_ARTIFACT || ASK.provider === 'claude') { box.hidden = true; box.innerHTML = ''; return; }
  box.hidden = false;
  const actions = '<div class="cfg-actions"><button type="button" class="btn primary" id="cfgSave">保存</button><button type="button" class="btn" id="cfgTest">测试连接</button><button type="button" class="btn" id="cfgForget">删除已保存的 Key</button><span class="cfg-msg" id="cfgMsg" role="status"></span></div>';
  if (ASK.provider === 'anthropic') {
    box.innerHTML =
      '<p class="cfg-note">用你自己在 Anthropic 控制台（console.anthropic.com）创建的 API Key。按用量付费，和 Claude 会员分开计费，会员到期也能用。Key 只存在这个浏览器里，只会直接发给 Anthropic。</p>' +
      '<div class="cfg-grid"><label for="cfgKey">API Key</label><input id="cfgKey" type="password" autocomplete="off" spellcheck="false" placeholder="sk-ant-...">' +
      '<label for="cfgModel">模型</label><select id="cfgModel">' + A_MODELS.map(m => '<option value="' + m[0] + '">' + m[1] + '</option>').join('') + '</select></div>' +
      '<label class="cfg-check"><input type="checkbox" id="cfgRemember"> 在这台电脑上记住 Key</label>' + actions;
    $('#cfgKey').value = CFG.anthropic.key || '';
    $('#cfgModel').value = CFG.anthropic.model;
    $('#cfgRemember').checked = CFG.anthropic.remember !== false;
  } else {
    box.innerHTML =
      '<p class="cfg-note">填任何兼容 OpenAI 接口的服务：先选服务商，再按它的文档填模型名和 API Key。本地 Ollama 不需要 Key；如果连不上，可能要设置 OLLAMA_ORIGINS 允许浏览器访问。Key 只存在这个浏览器里，只会直接发给你填的地址。</p>' +
      '<div class="cfg-grid"><label for="cfgPreset">服务商</label><select id="cfgPreset">' + O_PRESETS.map(p => '<option value="' + p[0] + '">' + p[1] + '</option>').join('') + '</select>' +
      '<label for="cfgBase">接口地址</label><input id="cfgBase" type="url" autocomplete="off" spellcheck="false" placeholder="https://.../v1">' +
      '<label for="cfgModel">模型名</label><input id="cfgModel" type="text" autocomplete="off" spellcheck="false" placeholder="以服务商文档为准">' +
      '<label for="cfgKey">API Key</label><input id="cfgKey" type="password" autocomplete="off" spellcheck="false" placeholder="本地模型可以不填"></div>' +
      '<label class="cfg-check"><input type="checkbox" id="cfgRemember"> 在这台电脑上记住 Key</label>' + actions;
    $('#cfgPreset').value = CFG.openai.preset || 'custom';
    $('#cfgBase').value = CFG.openai.base || '';
    $('#cfgModel').value = CFG.openai.model || '';
    $('#cfgKey').value = CFG.openai.key || '';
    $('#cfgRemember').checked = CFG.openai.remember !== false;
    $('#cfgPreset').onchange = () => {
      const p = O_PRESETS.find(x => x[0] === $('#cfgPreset').value);
      if (p && p[0] !== 'custom') { $('#cfgBase').value = p[2]; $('#cfgModel').value = p[3]; }
    };
  }
  $('#cfgSave').onclick = () => { readCfg(); ASK.cfgOpen = false; ASK.err = ''; renderCfg(); renderAskForm(); toast('已保存模型设置'); };
  $('#cfgTest').onclick = testCfg;
  $('#cfgForget').onclick = () => { CFG[ASK.provider].key = ''; persistCfg(); const k = $('#cfgKey'); if (k) k.value = ''; $('#cfgMsg').textContent = '已删除保存的 Key'; renderModelRow(); };
}
function readCfg(){
  const c = CFG[ASK.provider];
  c.key = $('#cfgKey').value.trim();
  c.model = $('#cfgModel').value.trim();
  c.remember = $('#cfgRemember').checked;
  if (ASK.provider === 'openai') { c.preset = $('#cfgPreset').value; c.base = $('#cfgBase').value.trim(); }
  persistCfg();
}
async function testCfg(){
  readCfg();
  renderModelRow();
  const el = $('#cfgMsg');
  if (!providerReady()) { el.textContent = setupMsg(); return; }
  el.textContent = '正在测试…';
  try {
    const r = await callModel('你是连接测试助手。', [{role: 'user', content: '请只回复四个字：连接成功'}], {signal: new AbortController().signal, onText: () => {}});
    el.textContent = '连接成功 ✓ 模型回复：' + r.text.trim().slice(0, 40);
  } catch (e) { el.textContent = errMsg(e); }
}

JS

# initAsk: offline copies use the API providers
swap_fn!(t, "async function initAsk(){", "function solLabel(s, i){", <<~'JS')
async function initAsk(){
  if (!IN_ARTIFACT) {
    ASK.state = 'on';
    if (S.cur) { renderSol(); renderAsk(); }
    return;
  }
  try { ASK.sample = await window.claude.use('sample'); } catch(e) { ASK.sample = null; }
  ASK.state = ASK.sample ? 'on' : 'off';
  if (ASK.state === 'on' && S.cur) { renderSol(); renderAsk(); }
}
JS

# answer label: model name for API providers, tier for Claude membership
swap_fn!(t, "function tierNote(a){", "function renderThread(){", <<~'JS')
function tierNote(a){
  if (!a) return '';
  if (a.model) return '<p class="tier-note">由 ' + esc(a.model) + ' 回答' + (a.fb ? '（原模型没有回答，由备用模型接手）' : '') + '</p>';
  if (!a.tier || !TIER_CN[a.tier]) return '';
  const s = a.tierAsked && a.tierAsked !== a.tier && TIER_CN[a.tierAsked]
    ? '你选了「' + TIER_CN[a.tierAsked] + '」，这次由「' + TIER_CN[a.tier] + '」档回答'
    : '由「' + TIER_CN[a.tier] + '」档回答';
  return '<p class="tier-note">' + s + '</p>';
}
JS
rep!(t, "(m.content ? md(m.content) : '<span class=\"thinking\">Claude 正在思考</span>')",
        "(m.content ? md(m.content) : '<span class=\"thinking\">' + (m.model || m.provider === 'anthropic' || m.provider === 'openai' ? '正在思考' : 'Claude 正在思考') + '</span>')")
swap_fn!(t, "function paintLive(am){", "function renderAskForm(){", <<~'JS')
function paintLive(am){
  if (ASK.pid !== S.cur) return;
  const el = document.querySelector('#thread .msg-a[data-live]');
  if (el) el.innerHTML = am.content ? md(am.content) : '<span class="thinking">正在思考</span>';
}
JS

# model row inside the form render; wire provider select + settings button once
rep!(t, "  const tierNow = TIERS.find(x => x[0] === ASK.tier);",
        "  renderModelRow();\n  const tierNow = TIERS.find(x => x[0] === ASK.tier);")
rep!(t, "  $('#askTier').onclick = e => {",
        "  $('#askModel').onchange = e => {\n" \
        "    if (e.target.id !== 'askProvider') return;\n" \
        "    ASK.provider = e.target.value; if (!IN_ARTIFACT) ls.set('provider', ASK.provider);\n" \
        "    ASK.err = ''; ASK.cfgOpen = !IN_ARTIFACT && ASK.provider !== 'claude' && !providerReady();\n" \
        "    renderCfg(); renderAskForm();\n" \
        "  };\n" \
        "  $('#askModel').onclick = e => { if (e.target.id !== 'askCfgBtn') return; ASK.cfgOpen = !ASK.cfgOpen; renderCfg(); renderModelRow(); };\n" \
        "  if (!IN_ARTIFACT && !providerReady()) ASK.cfgOpen = true;\n" \
        "  renderCfg();\n" \
        "  $('#askTier').onclick = e => {")

# sendAsk: route through callModel
swap_fn!(t, "async function sendAsk(preset){", "/* ---------- 问答本 (Q&A notebook) ---------- */", <<~'JS')
async function sendAsk(preset){
  if (ASK.state !== 'on' || ASK.busy) return;
  const ta = $('#askInput');
  const q = String(preset != null ? preset : ta.value).trim();
  if (!q) { ta.focus(); return; }
  if (!providerReady()) {
    ASK.err = IN_ARTIFACT ? ASK_ERR.capability_disabled : setupMsg();
    ASK.cfgOpen = !IN_ARTIFACT; renderCfg(); renderAskForm();
    return;
  }
  const p = curP(), s = solsFor(p)[S.sol], pid = p.id;
  if (!QA[pid]) QA[pid] = [];
  const um = {role: 'user', q: q, ver: solLabel(s, S.sol), t: new Date().toISOString()};
  if (ASK.line) { um.line = ASK.line; um.code = codeLine(s, ASK.line); }
  const hist = QA[pid].filter(m => m.role === 'user' || m.content).slice(-12);
  while (hist.length && hist[0].role !== 'user') hist.shift();
  const msgs = hist.map(m => ({role: m.role, content: m.role === 'user' ? userFull(m) : m.content.slice(0, 4000)}));
  msgs.push({role: 'user', content: userFull(um)});
  const am = {role: 'assistant', content: '', t: '', provider: ASK.provider};
  if (ASK.provider === 'claude') am.tierAsked = ASK.tier;
  QA[pid].push(um, am);
  if (preset == null) ta.value = '';
  ASK.busy = true; ASK.pid = pid; ASK.line = null; ASK.err = '';
  const ctl = new AbortController(); ASK.ctl = ctl;
  renderThread(); renderAskForm();
  try {
    const r = await callModel(askContext(p, s), msgs, {signal: ctl.signal, tier: am.tierAsked, onText: txt => { am.content = txt; paintLive(am); }});
    am.content = r.text;
    if (r.tier) am.tier = r.tier;
    if (r.model) am.model = r.model;
    if (r.fb) am.fb = true;
    if (r.truncated) am.note = '回答太长被截断了，可以让它分几次讲。';
  } catch (e) {
    const code = (e && e.code) || 'upstream_error';
    am.content = code === 'refused' ? '' : ((e && e.text) || am.content || '');
    if (code === 'cancelled') { if (am.content) am.note = '（已停止）'; }
    else if (am.content) am.note = '（回答中断了）' + errMsg(e);
    else ASK.err = errMsg(e);
    if (am.provider === 'claude' && ASK_OFF[code]) { ASK.state = 'off'; ASK.err = ASK_ERR[code]; }
  }
  am.t = new Date().toISOString();
  ASK.busy = false; ASK.ctl = null;
  saveQA(pid);
  if (pid === S.cur) {
    if (ASK.state === 'off') renderSol();
    renderAsk();
  }
}

JS

# notebook export: offline copies download directly
swap_fn!(t, "async function initDownloads(){", "async function loadAllQA(){", <<~'JS')
async function initDownloads(){
  if (!IN_ARTIFACT) return;
  try { NB.dl = await window.claude.use('downloads'); } catch(e) { NB.dl = null; }
  const b = $('#nbExport'); if (b) b.hidden = !NB.dl;
}
JS
rep!(t, "'<button type=\"button\" class=\"btn\" id=\"nbExport\"' + (NB.dl ? '' : ' hidden') + '>导出 Markdown</button>' +",
        "'<button type=\"button\" class=\"btn\" id=\"nbExport\"' + (NB.dl || !IN_ARTIFACT ? '' : ' hidden') + '>导出 Markdown</button>' +")
swap_fn!(t, "async function exportNotebook(){", "/* ---------- actions ---------- */", <<~'JS')
async function exportNotebook(){
  const list = nbFiltered();
  if (!list.length) return;
  const name = 'NeetCode150-问答本-' + today() + '.md', data = notebookMarkdown(list);
  if (!IN_ARTIFACT) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([data], {type: 'text/markdown;charset=utf-8'}));
    a.download = name; document.body.appendChild(a); a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    toast('已下载问答本');
    return;
  }
  if (!NB.dl) return;
  try {
    await NB.dl.save({filename: name, data: data});
    toast('已保存问答本');
  } catch (e) {
    const code = e && e.code;
    if (code === 'declined') return;
    if (code === 'rate_limited') { toast('已经有一个保存窗口打开了'); return; }
    NB.dl = null; const b = $('#nbExport'); if (b) b.hidden = true;
    toast('这里不能保存文件');
  }
}

JS
rep!(t, "    if (x.a && x.a.tier && TIER_CN[x.a.tier]) lines.push('', '*由「' + TIER_CN[x.a.tier] + '」档回答*');",
        "    if (x.a && x.a.model) lines.push('', '*由 ' + x.a.model + ' 回答*');\n" \
        "    else if (x.a && x.a.tier && TIER_CN[x.a.tier]) lines.push('', '*由「' + TIER_CN[x.a.tier] + '」档回答*');")

File.write("template.html", t)
puts "patched"
