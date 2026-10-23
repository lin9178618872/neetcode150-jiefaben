/* ---------- 🌐 English: the created problems (🍼 宝宝题, 🧩 热身小题, 🔀 变式, 🏢 大厂面试追问) in English at a button ----------
   Data: m.en = {title, ask, hint[, was, now, q, talk]} on p.baby, p.mini and every p.vary[k] (tiyi/en, checked by
   tiyi/verify_en.py). Both languages are on the page; the button flips html.qen (kept in this browser, the same for every
   card), so nothing is drawn again and nothing moves. 🔊 reads whichever is shown — the English in an English voice. */
const EN_LV = {
  baby: {name: 'Baby Problem', sub: 'Step ①: the smallest step. Once you can do it, the warm-up is easy'},
  mini: {name: 'Warm-up', sub: 'Step ②: once you can do it, the original problem is half solved'},
  v0: {name: 'Variant 1', sub: 'Change one condition and it becomes a new problem'},
  v1: {name: 'Variant 2', sub: 'Change another condition for another new problem'},
  v2: {name: 'Interview Follow-up', sub: 'After you solve the original, interviewers often ask this next'}
};
/** the Chinese and the English of one piece of a card (just the Chinese when there is no English) */
function bi(zh, en){ return en == null || en === '' || en === false ? zh : '<span class="qz">' + zh + '</span><span class="qe" lang="en">' + en + '</span>'; }
function enLabel(on){ return on ? '🌐 中文' : '🌐 English'; }
function enBtn(m){
  return m && m.en ? '<button type="button" class="mini-en" aria-pressed="' + S.qen + '" title="' + (S.qen ? '题目换回中文' : '题目换成英文') + '">' + enLabel(S.qen) + '</button>' : '';
}
function enSet(on){
  S.qen = !!on;
  ls.set('qen', S.qen);
  document.documentElement.classList.toggle('qen', S.qen);
  document.querySelectorAll('.mini-en').forEach(b => { b.setAttribute('aria-pressed', String(S.qen)); b.textContent = enLabel(S.qen); b.title = S.qen ? '题目换回中文' : '题目换成英文'; });
}
S.qen = !!ls.get('qen', false);
if (typeof document !== 'undefined') {
  document.documentElement.classList.toggle('qen', S.qen);
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.mini-en');
    if (!b) return;
    if (SAY.btn) sayStop();
    enSet(!S.qen);
  });
}
/** 🔊 in English: the best English voice there is (a natural US or British one, no novelty voices) */
function enVoice(){
  try {
    const vs = (window.speechSynthesis.getVoices() || []).filter(v => /^en[-_]/i.test(v.lang));
    const score = v => (/^en[-_]?US/i.test(v.lang) ? 30 : /^en[-_]?GB/i.test(v.lang) ? 20 : 0) +
      (/samantha|ava|allison|susan|karen|daniel|serena|google us english|google uk english|aria|jenny|guy|zira|natural|neural|premium|enhanced/i.test(v.name) ? 15 : 0) +
      (v.localService ? 3 : 0) - (NOVELTY.test(v.name) ? 60 : 0);
    return vs.sort((a, b) => score(b) - score(a))[0] || null;
  } catch (e) { return null; }
}
function speakableEn(s){
  return plainText(s).replace(/\s*!=\s*/g, ' not equal to ').replace(/\s*==\s*/g, ' equals ').replace(/\s*<=\s*/g, ' at most ')
    .replace(/\s*>=\s*/g, ' at least ').replace(/\s*(->|→)\s*/g, ' to ');
}
/** English is read sentence by sentence too (Chrome stops one utterance after about 15 seconds) */
function sayChunksEn(text){
  const out = [];
  let cur = '';
  (text.match(/[^.!?;]+(?:[.!?;]+|$)\s*/g) || [text]).forEach(seg => {
    if (cur && (cur + seg).length > 220) { out.push(cur); cur = ''; }
    cur += seg;
    while (cur.length > 300) {
      const cut = Math.max(cur.lastIndexOf(', ', 300), cur.lastIndexOf(' ', 300), 120);
      out.push(cur.slice(0, cut + 1)); cur = cur.slice(cut + 1);
    }
  });
  if (cur.trim()) out.push(cur);
  return out;
}
/** 🔊 on a card shown in English */
function miniPartsEn(box, m){
  const e = m.en, N = EN_LV[miniLvOf(box)].name, t = (m.tests || [])[0];
  const ask = {el: box.querySelector('[data-k="ask"]'), lang: 'en', text: (m.was ? '' : N + ': ' + e.title + '. ') + e.ask + (t ? ' Example: ' + miniCall(m, t) + ' returns ' + pyRepr(t.out) + '.' : '')};
  const q = e.q ? [{el: box.querySelector('[data-k="q"]'), lang: 'en', text: N + ': ' + e.title + '. The interviewer asks: ' + e.q}] : [];
  return m.was ? q.concat([{el: box.querySelector('[data-k="chg"]'), lang: 'en', text: (e.q ? '' : N + ': ' + e.title + '. ') + 'Original: ' + e.was + '. Now: ' + e.now + '.'}, ask]) : [ask];
}
