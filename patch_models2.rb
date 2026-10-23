# One-off patch: full Claude model list (matching the Claude app picker) + fast mode for the offline Claude API provider
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end
def swap_fn!(t, header, stop, body)
  a = t.index(header) or raise "fn not found: #{header}"
  b = t.index(stop, a) or raise "stop not found: #{stop}"
  t[a...b] = body
end

rep!(t, ".model-row .hint{color:var(--faint)}",
        ".model-row .hint{color:var(--faint)}\n.fast-toggle{display:inline-flex;align-items:center;gap:5px;cursor:pointer}\n.fast-toggle input{margin:0}")

# model table (ids and prices from the Claude API model list)
rep!(t, "const A_MODELS = [['claude-opus-5', 'Claude Opus 5（最强，默认）'], ['claude-sonnet-5', 'Claude Sonnet 5（均衡，更便宜）'], ['claude-haiku-4-5', 'Claude Haiku 4.5（最快，最便宜）']];", <<~'JS'.chomp)
const AMODEL = {
  'claude-opus-5':     {name: 'Opus 5',     group: 'main', price: '$5 / $25',  note: '默认', thinking: true, fallback: true, fast: true},
  'claude-fable-5-1':  {name: 'Fable 5.1',  group: 'main', price: '$10 / $50', note: '最强，最贵', thinking: true, fallback: true},
  'claude-sonnet-5':   {name: 'Sonnet 5',   group: 'main', price: '$2 / $10',  note: '快又好，便宜', thinking: true},
  'claude-haiku-4-5':  {name: 'Haiku 4.5',  group: 'main', price: '$1 / $5',   note: '最快，最便宜'},
  'claude-fable-5':    {name: 'Fable 5',    group: 'more', price: '$10 / $50', thinking: true},
  'claude-opus-4-8':   {name: 'Opus 4.8',   group: 'more', price: '$5 / $25',  thinking: true, fast: true},
  'claude-opus-4-7':   {name: 'Opus 4.7',   group: 'more', price: '$5 / $25',  thinking: true},
  'claude-opus-4-6':   {name: 'Opus 4.6',   group: 'more', price: '$5 / $25',  thinking: true},
  'claude-sonnet-4-6': {name: 'Sonnet 4.6', group: 'more', price: '$3 / $15',  thinking: true}
};
function aModelName(id){ return AMODEL[id] ? 'Claude ' + AMODEL[id].name : id; }
function aModelOptions(short){
  const group = (g, label) => '<optgroup label="' + label + '">' + Object.keys(AMODEL).filter(id => AMODEL[id].group === g).map(id => {
    const m = AMODEL[id];
    return '<option value="' + id + '">' + m.name + (!short && m.note ? '（' + m.note + '）' : '') + ' · ' + m.price + '</option>';
  }).join('') + '</optgroup>';
  return group('main', '常用') + group('more', '更多模型');
}
JS
rep!(t, "anthropic: Object.assign({model: 'claude-opus-5', key: '', remember: true}, saved.anthropic || {}),",
        "anthropic: Object.assign({model: 'claude-opus-5', key: '', remember: true, fast: false}, saved.anthropic || {}),")

# Claude API call: per-model params, fallbacks on Opus 5 / Fable 5.1, fast mode with graceful retries
swap_fn!(t, "async function callAnthropic(sys, msgs, opt){", "async function callOpenAI(sys, msgs, opt){", <<~'JS')
async function callAnthropic(sys, msgs, opt){
  const c = CFG.anthropic;
  if (!c.key) throw {code: 'nokey'};
  let mod;
  try { mod = await loadAnthropicSDK(); } catch (e) { throw {code: 'sdk'}; }
  const Anthropic = mod.default || mod.Anthropic;
  const client = new Anthropic({apiKey: c.key, dangerouslyAllowBrowser: true});
  const info = AMODEL[c.model] || {};
  let text = '';
  async function attempt(o){
    text = ''; opt.onText('');
    const params = {model: c.model, max_tokens: 64000, system: sys, messages: msgs};
    if (info.thinking) params.thinking = {type: 'adaptive'};
    const betas = [];
    // Opus 5 / Fable 5.1: let the API re-run a declined request on Anthropic's recommended fallback model.
    if (o.fallback) { betas.push('server-side-fallback-2026-07-01'); params.fallbacks = 'default'; }
    if (o.fast) { betas.push('fast-mode-2026-02-01'); params.speed = 'fast'; }
    const stream = betas.length
      ? client.beta.messages.stream(Object.assign(params, {betas: betas}), {signal: opt.signal})
      : client.messages.stream(params, {signal: opt.signal});
    for await (const ev of stream) {
      if (ev.type === 'content_block_start' && ev.content_block && ev.content_block.type === 'fallback') { text = ''; opt.onText(''); }
      else if (ev.type === 'content_block_delta' && ev.delta && ev.delta.type === 'text_delta') { text += ev.delta.text; opt.onText(text); }
    }
    return stream.finalMessage();
  }
  const want = {fallback: !!info.fallback, fast: !!(c.fast && info.fast)};
  let used = want, fastNote = '';
  try {
    let msg;
    try { msg = await attempt(want); }
    catch (e) {
      if (opt.signal.aborted || !want.fast) throw e;
      if (mod.RateLimitError && e instanceof mod.RateLimitError) {
        used = {fallback: want.fallback, fast: false};
        fastNote = '快速模式暂时被限流，这次改用普通速度回答。';
      } else if (want.fallback && mod.BadRequestError && e instanceof mod.BadRequestError) {
        used = {fallback: false, fast: true};
      } else throw e;
      msg = await attempt(used);
    }
    if (msg.stop_reason === 'refusal') throw {code: 'refused'};
    const blocks = msg.content || [];
    let start = 0;
    blocks.forEach((b, i) => { if (b.type === 'fallback') start = i + 1; });
    const final = blocks.slice(start).filter(b => b.type === 'text').map(b => b.text).join('') || text;
    if (!final.trim()) throw {code: 'empty'};
    return {text: final, truncated: msg.stop_reason === 'max_tokens', model: c.model, fb: start > 0, fast: used.fast, fastNote: fastNote};
  } catch (e) {
    if (e && typeof e.code === 'string' && !(e instanceof Error)) throw e;
    if (opt.signal.aborted) throw {code: 'cancelled', text: text};
    throw anthropicErr(e, mod, text);
  }
}
JS

# model row: quick model switch + fast toggle
rep!(t, "  if (IN_ARTIFACT) hint = '想换其他模型，用离线版网页文件';\n  else if (ASK.provider === 'anthropic') hint = providerReady() ? CFG.anthropic.model : '还没填 API Key';",
        "  let extra = '';\n" \
        "  if (IN_ARTIFACT) hint = '在线版只能选档位；想指定 Opus 5、Fable 5.1 等具体模型，请用离线版';\n" \
        "  else if (ASK.provider === 'anthropic') {\n" \
        "    if (providerReady()) {\n" \
        "      extra = '<select id=\"askAModel\" aria-label=\"Claude 模型\">' + aModelOptions(true) + '</select>' +\n" \
        "        (AMODEL[CFG.anthropic.model] && AMODEL[CFG.anthropic.model].fast ? '<label class=\"fast-toggle\"><input type=\"checkbox\" id=\"askFast\"' + (CFG.anthropic.fast ? ' checked' : '') + '> 快速模式</label>' : '');\n" \
        "    } else hint = '还没填 API Key';\n" \
        "  }")
rep!(t, "  row.innerHTML = '<label for=\"askProvider\">回答模型</label><select id=\"askProvider\">' + opts + '</select>' +",
        "  row.innerHTML = '<label for=\"askProvider\">回答模型</label><select id=\"askProvider\">' + opts + '</select>' + extra +")
rep!(t, "  $('#askTier').hidden = ASK.provider !== 'claude';\n}",
        "  $('#askTier').hidden = ASK.provider !== 'claude';\n  const qm = $('#askAModel'); if (qm) qm.value = CFG.anthropic.model;\n}")

# settings panel: grouped model list with prices + fast mode
rep!(t, "      '<label for=\"cfgModel\">模型</label><select id=\"cfgModel\">' + A_MODELS.map(m => '<option value=\"' + m[0] + '\">' + m[1] + '</option>').join('') + '</select></div>' +\n" \
        "      '<label class=\"cfg-check\"><input type=\"checkbox\" id=\"cfgRemember\"> 在这台电脑上记住 Key</label>' + actions;\n" \
        "    $('#cfgKey').value = CFG.anthropic.key || '';\n" \
        "    $('#cfgModel').value = CFG.anthropic.model;",
        "      '<label for=\"cfgModel\">模型</label><select id=\"cfgModel\">' + aModelOptions(false) + '</select></div>' +\n" \
        "      '<p class=\"cfg-note\">价格是每 100 万 token 的美元价（输入 / 输出）。问一个问题大约用几千 token 输入、几百 token 输出。</p>' +\n" \
        "      '<label class=\"cfg-check\"><input type=\"checkbox\" id=\"cfgFast\"> <span id=\"cfgFastLbl\"></span></label>' +\n" \
        "      '<label class=\"cfg-check\"><input type=\"checkbox\" id=\"cfgRemember\"> 在这台电脑上记住 Key</label>' + actions;\n" \
        "    $('#cfgKey').value = CFG.anthropic.key || '';\n" \
        "    $('#cfgModel').value = AMODEL[CFG.anthropic.model] ? CFG.anthropic.model : 'claude-opus-5';\n" \
        "    $('#cfgFast').checked = !!CFG.anthropic.fast;\n" \
        "    const syncFast = () => {\n" \
        "      const ok = !!(AMODEL[$('#cfgModel').value] || {}).fast;\n" \
        "      $('#cfgFast').disabled = !ok;\n" \
        "      $('#cfgFastLbl').textContent = ok ? '快速模式：输出最快约 2.5 倍，价格更高（Opus 5 快速模式为 $10 / $50）' : '快速模式：只支持 Opus 5 和 Opus 4.8';\n" \
        "    };\n" \
        "    $('#cfgModel').onchange = syncFast; syncFast();")
rep!(t, "  if (ASK.provider === 'openai') { c.preset = $('#cfgPreset').value; c.base = $('#cfgBase').value.trim(); }\n  persistCfg();",
        "  if (ASK.provider === 'openai') { c.preset = $('#cfgPreset').value; c.base = $('#cfgBase').value.trim(); }\n  else c.fast = $('#cfgFast').checked;\n  persistCfg();")

# handler: provider / quick model / fast toggle
rep!(t, "  $('#askModel').onchange = e => {\n    if (e.target.id !== 'askProvider') return;\n",
        "  $('#askModel').onchange = e => {\n" \
        "    if (e.target.id === 'askAModel') {\n" \
        "      CFG.anthropic.model = e.target.value; persistCfg(); renderModelRow();\n" \
        "      const cm = $('#cfgModel'); if (cm && ASK.provider === 'anthropic') { cm.value = CFG.anthropic.model; cm.dispatchEvent(new Event('change')); }\n" \
        "      return;\n" \
        "    }\n" \
        "    if (e.target.id === 'askFast') {\n" \
        "      CFG.anthropic.fast = e.target.checked; persistCfg();\n" \
        "      const cf = $('#cfgFast'); if (cf) cf.checked = CFG.anthropic.fast;\n" \
        "      return;\n" \
        "    }\n" \
        "    if (e.target.id !== 'askProvider') return;\n")

# answer labels
rep!(t, "  if (a.model) return '<p class=\"tier-note\">由 ' + esc(a.model) + ' 回答' + (a.fb ? '（原模型没有回答，由备用模型接手）' : '') + '</p>';",
        "  if (a.model) return '<p class=\"tier-note\">由 ' + esc(aModelName(a.model)) + (a.fast ? ' · 快速模式' : '') + ' 回答' + (a.fb ? '（原模型没有回答，由备用模型接手）' : '') + '</p>';")
rep!(t, "    if (x.a && x.a.model) lines.push('', '*由 ' + x.a.model + ' 回答*');",
        "    if (x.a && x.a.model) lines.push('', '*由 ' + aModelName(x.a.model) + (x.a.fast ? ' · 快速模式' : '') + ' 回答*');")
rep!(t, "    if (r.fb) am.fb = true;",
        "    if (r.fb) am.fb = true;\n    if (r.fast) am.fast = true;\n    if (r.fastNote) am.note = r.fastNote;")

File.write("template.html", t)
puts "patched"
