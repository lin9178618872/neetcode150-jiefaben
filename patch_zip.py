"""Keep the problems gzip-compressed in the page (base64; build.rb compresses them when the block says data-z="gzip"):
the 12 MB of data becomes ~3.5 MB, so the page stays far under the artifact's 16 MB. The page script first lets the browser
unpack them (DecompressionStream, a few tens of milliseconds), then runs as before; window.ncReady resolves once the page is
drawn. Run last (after patch_mobile.py)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80])
    t = t.replace(a, b)

LOADER = r"""/** the text of one of the data blocks above. The problems are kept gzip-compressed in base64 (data-z="gzip"), and the
    browser unpacks them itself */
async function ncText(id){
  const el = document.getElementById(id);
  if (!el.dataset.z) return el.textContent;
  if (typeof DecompressionStream === 'undefined') {
    document.body.insertAdjacentHTML('afterbegin', '<p style="margin:16px;padding:12px 16px;border:1px solid #CF3F48;border-radius:10px;font:15px/1.6 sans-serif">这个浏览器太旧了，打不开压缩过的题目。请用新版的 Chrome、Edge、Safari 或 Firefox 打开这个页面。</p>');
    throw new Error('DecompressionStream is not supported here');
  }
  const bin = atob(el.textContent.trim()), bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
}
"""
sub('<script type="application/json" id="nc-data">__DATA__</script>', '<script type="text/plain" id="nc-data" data-z="gzip">__DATA__</script>')
sub("<script>\n(function(){\nconst DATA = JSON.parse(document.getElementById('nc-data').textContent);",
    "<script>\n" + LOADER + "window.ncReady = (async function(){\nconst DATA = JSON.parse(await ncText('nc-data'));")
# an error while starting up would otherwise only reject the promise: let it show like any other error
sub("initDownloads();\n})();\n</script>", "initDownloads();\n})();\nwindow.ncReady.catch(function(e){ setTimeout(function(){ throw e; }); });\n</script>")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 压缩数据; template bytes', len(t.encode('utf-8')))
