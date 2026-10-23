/* ---------- 📦 每道题的详细内容一直压缩着，打开那道题时才解开 ----------
   (v83: the user asked for a page that opens faster and uses less memory.) build.rb packs each problem's details — 变形题
   vary, 热身小题 mini, 题意 ti, 宝宝题 baby, 总结 sum, and per solution the line explanations ex, run steps tr, skeleton sk,
   idea — one problem at a time (raw DEFLATE with the shared dictionary #nc-zdict, make_zdict.py). Everything else (names,
   lists, search, 考频, 知识点, key lines) is the small JSON read at once. Here each detail field becomes a getter: the first
   read unpacks that problem (a few ms) and the last NCZ.max problems stay unpacked, so the rest of the page is unchanged and
   memory holds the packed bytes instead of every problem's details. */
const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum'], NCZ_S = ['ex', 'tr', 'sk', 'idea'];
const NCZ = {dict: new Uint8Array(0), cache: new Map(), max: 12, pin: null, unpacked: 0};
const NCZ_LB = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258],
  NCZ_LE = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0],
  NCZ_DB = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577],
  NCZ_DE = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13],
  NCZ_CL = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
/** the bytes of a base64 text */
function ncB64(b64){
  if (typeof Uint8Array.fromBase64 === 'function') { try { return Uint8Array.fromBase64(b64); } catch (e) {} }
  const bin = atob(b64), bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return bytes;
}
/** canonical Huffman code lengths → a table looked up with the next `bits` input bits (first bit lowest): symbol << 4 | length */
function nczTable(lens){
  let max = 0;
  for (let i = 0; i < lens.length; i++) if (lens[i] > max) max = lens[i];
  const count = new Uint16Array(16), next = new Uint16Array(16);
  for (let i = 0; i < lens.length; i++) count[lens[i]]++;
  count[0] = 0;
  for (let b = 1, code = 0; b <= 15; b++) { code = (code + count[b - 1]) << 1; next[b] = code; }
  const t = new Uint16Array(1 << max);
  for (let s = 0; s < lens.length; s++) {
    const l = lens[s]; if (!l) continue;
    let c = next[l]++, r = 0;
    for (let k = 0; k < l; k++) { r = (r << 1) | (c & 1); c >>= 1; }
    for (let j = r; j < t.length; j += 1 << l) t[j] = s << 4 | l;
  }
  return {t: t, bits: max};
}
let NCZ_FIX = null;
function nczFixed(){
  if (NCZ_FIX) return NCZ_FIX;
  const l = new Uint8Array(288);
  l.fill(8, 0, 144); l.fill(9, 144, 256); l.fill(7, 256, 280); l.fill(8, 280, 288);
  return NCZ_FIX = [nczTable(l), nczTable(new Uint8Array(30).fill(5))];
}
/** raw DEFLATE (RFC 1951) → bytes. `dict`: the preset dictionary the data was packed with; `size`: the unpacked length */
function nczInflate(src, dict, size){
  const D = dict.length, out = new Uint8Array(D + size), n = src.length;
  out.set(dict);
  let o = D, pos = 0, bb = 0, bc = 0, last = 0;
  const need = k => { while (bc < k) { bb |= (pos < n ? src[pos] : 0) << bc; pos++; bc += 8; } };
  do {
    need(3);
    last = bb & 1;
    const type = (bb >>> 1) & 3;
    bb >>>= 3; bc -= 3;
    if (type === 0) {                                   // stored: from the next whole byte, LEN, NLEN, then LEN bytes
      pos -= bc >> 3; bb = 0; bc = 0;
      const len = src[pos] | src[pos + 1] << 8;
      pos += 4;
      if (o + len > out.length) throw new Error('packed details: stored block too long');
      out.set(src.subarray(pos, pos + len), o); o += len; pos += len;
      continue;
    }
    if (type === 3) throw new Error('packed details: bad block');
    let lt, dt;
    if (type === 1) [lt, dt] = nczFixed();
    else {
      need(14);
      const hlit = (bb & 31) + 257, hdist = (bb >>> 5 & 31) + 1, hclen = (bb >>> 10 & 15) + 4;
      bb >>>= 14; bc -= 14;
      const cl = new Uint8Array(19);
      for (let i = 0; i < hclen; i++) { need(3); cl[NCZ_CL[i]] = bb & 7; bb >>>= 3; bc -= 3; }
      const ct = nczTable(cl), cm = (1 << ct.bits) - 1, lens = new Uint8Array(hlit + hdist);
      for (let i = 0; i < lens.length;) {
        need(ct.bits);
        const e = ct.t[bb & cm], l = e & 15, sym = e >>> 4;
        if (!l) throw new Error('packed details: bad code lengths');
        bb >>>= l; bc -= l;
        if (sym < 16) { lens[i++] = sym; continue; }
        let rep, val = 0;
        if (sym === 16) { need(2); rep = 3 + (bb & 3); bb >>>= 2; bc -= 2; val = lens[i - 1]; }
        else if (sym === 17) { need(3); rep = 3 + (bb & 7); bb >>>= 3; bc -= 3; }
        else { need(7); rep = 11 + (bb & 127); bb >>>= 7; bc -= 7; }
        if (i + rep > lens.length) throw new Error('packed details: bad code lengths');
        while (rep--) lens[i++] = val;
      }
      lt = nczTable(lens.subarray(0, hlit)); dt = nczTable(lens.subarray(hlit));
    }
    const LT = lt.t, DT = dt.t, lb = lt.bits, db = dt.bits, lm = (1 << lb) - 1, dm = (1 << db) - 1;
    for (;;) {
      need(lb);
      let e = LT[bb & lm], l = e & 15, sym = e >>> 4;
      if (!l) throw new Error('packed details: bad code');
      bb >>>= l; bc -= l;
      if (sym < 256) { out[o++] = sym; continue; }
      if (sym === 256) break;
      sym -= 257;
      let len = NCZ_LB[sym];
      const le = NCZ_LE[sym];
      if (le) { need(le); len += bb & ((1 << le) - 1); bb >>>= le; bc -= le; }
      need(db);
      e = DT[bb & dm]; l = e & 15;
      const ds = e >>> 4;
      if (!l) throw new Error('packed details: bad distance code');
      bb >>>= l; bc -= l;
      let dist = NCZ_DB[ds];
      const de = NCZ_DE[ds];
      if (de) { need(de); dist += bb & ((1 << de) - 1); bb >>>= de; bc -= de; }
      if (dist > o || o + len > out.length) throw new Error('packed details: bad distance');
      for (let k = 0; k < len; k++, o++) out[o] = out[o - dist];
    }
  } while (!last);
  if (o !== out.length) throw new Error('packed details: wrong size');
  return out.subarray(D);
}
const NCZ_TD = new TextDecoder();
/** one problem's details, unpacked (kept for the last NCZ.max problems; the open problem always) */
function ncDetails(p){
  let h = NCZ.cache.get(p);
  if (h) { NCZ.cache.delete(p); NCZ.cache.set(p, h); return h; }
  const z = p.z;
  h = JSON.parse(NCZ_TD.decode(nczInflate(p._zb.subarray(z[0], z[0] + z[1]), NCZ.dict, z[2])));
  NCZ.unpacked++;
  NCZ.cache.set(p, h);
  if (NCZ.cache.size > NCZ.max) for (const q of NCZ.cache.keys()) if (q !== p && q !== NCZ.pin) { NCZ.cache.delete(q); break; }
  return h;
}
function nczSet(k){ return function(v){ Object.defineProperty(this, k, {value: v, writable: true, enumerable: true, configurable: true}); }; }
const NCZ_GP = {}, NCZ_GS = {};
NCZ_P.forEach(k => { NCZ_GP[k] = {get(){ return ncDetails(this)[k]; }, set: nczSet(k), enumerable: true, configurable: true}; });
NCZ_S.forEach(k => { NCZ_GS[k] = {get(){ return ncDetails(this._zp).s[this._zi][k]; }, set: nczSet(k), enumerable: true, configurable: true}; });
/** problems from build.rb's small JSON + their packed details (`bin`) → each detail a getter that unpacks on first read */
function ncLazy(ps, bin){
  for (const p of ps) {
    if (!p.z) continue;
    Object.defineProperty(p, '_zb', {value: bin});
    (p.zk || []).forEach(k => { if (NCZ_GP[k]) Object.defineProperty(p, k, NCZ_GP[k]); });
    (p.sols || []).forEach((s, i) => {
      Object.defineProperty(s, '_zp', {value: p});
      Object.defineProperty(s, '_zi', {value: i});
      (s.zk || []).forEach(k => { if (NCZ_GS[k]) Object.defineProperty(s, k, NCZ_GS[k]); });
    });
  }
  return ps;
}
