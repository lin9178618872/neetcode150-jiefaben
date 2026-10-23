"""The fourth 题单 「🏢 大厂真题」 (src 'zt'; the user asked to add every big-company problem the site lacked, with the same
小学生 content, as its own 专栏). Its problems are not in #nc-data: build.rb writes them to zt/zt-<batch>.js (gzip + base64
strings pushed onto window.NC_PARTS — the page alone would pass the 16 MB limit), puts <script src> tags for them at
__ZTPARTS__, and here the page appends them to DATA in their own order (`zo`) before anything reads DATA. Then the list is
added everywhere the three lists are named: ALL_CATS, LISTS, the switcher (2 × 2 when there are four), the subtitle, no
「做完这题，接着刷」, LeetCode's Example 1 label, 🆕 (taught by an earlier list → red), 🔗 by list, 问答本's order.
Run after patch_zip.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

# the data files, loaded before the page's own script; then put into DATA
sub('<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>',
    '__ZTPARTS__\n<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>')
sub("window.ncReady = (async function(){\nconst DATA = JSON.parse(await ncText('nc-data'));",
    """/** a gzip + base64 string (a 🏢 大厂真题 data file) unpacked */
async function ncUnzip(b64){
  const bin = atob(b64), bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
}
window.ncReady = (async function(){
const DATA = JSON.parse(await ncText('nc-data'));
{ // 🏢 大厂真题: the fourth list comes in its own files (zt/zt-<batch>.js → window.NC_PARTS), in its own order
  const zt = [];
  for (const b64 of (window.NC_PARTS || [])) {
    try { zt.push(...JSON.parse(await ncUnzip(b64))); } catch (e) { console.warn('大厂真题的一个数据文件没能读出来', e); }
  }
  zt.sort((a, b) => a.zo - b.zo).forEach(p => DATA.push(p));
}""")
sub("const byId = new Map(), ALL_CATS = {nc: [], carl: [], ext: []};", "const byId = new Map(), ALL_CATS = {nc: [], carl: [], ext: [], zt: []};")
sub("  ext: {key: 'ext', label: '接着刷', items: DATA.filter(p => p.src === 'ext')}\n};",
    "  ext: {key: 'ext', label: '接着刷', items: DATA.filter(p => p.src === 'ext')},\n  zt: {key: 'zt', label: '大厂真题', items: DATA.filter(p => p.src === 'zt')}\n};")
sub("    : n + ' 题 · 「做完这题，接着刷」里你还没做过的免费题 · 参考解法由 Claude 写';",
    "    : S.list === 'zt' ? n + ' 题 · 美国大厂近两年考过（再加上以前有 4 家以上考过）、前三个题单里没有的免费题 · 参考解法由 Claude 写'\n    : n + ' 题 · 「做完这题，接着刷」里你还没做过的免费题 · 参考解法由 Claude 写';")
sub("  $('#listSw').innerHTML = ['nc', 'carl', 'ext'].map(k => {",
    "  const keys = ['nc', 'carl', 'ext'].concat(LISTS.zt.items.length ? ['zt'] : []);\n  $('#listSw').classList.toggle('four', keys.length === 4);\n  $('#listSw').innerHTML = keys.map(k => {")
sub("  if (p.src === 'ext') return '';", "  if (p.src === 'ext' || p.src === 'zt') return '';")
sub("'按 ' + (curP().src === 'ext' ? 'LeetCode' : 'NeetCode') + ' 的 Example 1 运行'", "'按 ' + (curP().src === 'ext' || curP().src === 'zt' ? 'LeetCode' : 'NeetCode') + ' 的 Example 1 运行'")
sub("'用 ' + (p.src === 'ext' ? 'LeetCode' : 'NeetCode') + ' 的 Example 1 看每一行做了什么'", "'用 ' + (p.src === 'ext' || p.src === 'zt' ? 'LeetCode' : 'NeetCode') + ' 的 Example 1 看每一行做了什么'")
sub("const KP_BEFORE = {nc: [], carl: ['nc'], ext: ['nc', 'carl']};", "const KP_BEFORE = {nc: [], carl: ['nc'], ext: ['nc', 'carl'], zt: ['nc', 'carl', 'ext']};")
sub("    ['nc', 'carl', 'ext'].forEach(src => ALL_CATS[src].forEach(c => c.items.forEach(q => {", "    ['nc', 'carl', 'ext', 'zt'].forEach(src => ALL_CATS[src].forEach(c => c.items.forEach(q => {")
sub("    ['nc', 'carl', 'ext'].map(src => {", "    ['nc', 'carl', 'ext', 'zt'].map(src => {")
sub("  ALL_CATS.nc.concat(ALL_CATS.carl, ALL_CATS.ext).forEach(c => {", "  ALL_CATS.nc.concat(ALL_CATS.carl, ALL_CATS.ext, ALL_CATS.zt).forEach(c => {")
# four lists: two rows of two
sub(".listsw button{flex:1;", ".listsw.four{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}\n.listsw button{flex:1;")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched the fourth list 🏢 大厂真题; template bytes', len(t.encode('utf-8')))
