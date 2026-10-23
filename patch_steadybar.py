"""The control bars of 运行动画 and 播放讲解 stay the same elements while they play (the user: 「有时候鼠标不能准确点击」 — each
step used to draw the whole bar anew, and a button replaced between mouse-down and mouse-up loses the click). Each bar is
drawn once; on a step only what changes is updated (播放/暂停, 第几步, the slider, 显示说明). Run after patch_animex.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

# 运行动画: the top (input line + bar) is kept; the rest of the panel is drawn anew
sub("""  stopMotion(el);
  el.innerHTML =
    '<div class="anim-top">' +
    inputLine('运行动画',""", """  stopMotion(el);
  const topHTML =
    '<div class="anim-top">' +
    inputLine('运行动画',""")
sub("""    '</div>' +
    (pic.op ? '<div class="anim-op"' + mh('op') + '>' + pic.op + '</div>' : '') +""", """    '</div>';
  const restHTML =
    (pic.op ? '<div class="anim-op"' + mh('op') + '>' + pic.op + '</div>' : '') +""")
sub("""    (tr.trunc ? '<p class="anim-note">这题步数很多，动画只录了前 ' + steps.length + ' 步。</p>' : '');
  $('#anPrev').onclick""", """    (tr.trunc ? '<p class="anim-note">这题步数很多，动画只录了前 ' + steps.length + ' 步。</p>' : '');
  // the bar stays the same elements from step to step (a button replaced between mouse-down and mouse-up loses the click,
  // which happened while playing): drawn once for a recording, then only what changes is updated
  const barKey = steps.length + '#' + curP().id + '#' + S.sol, oldTop = el.querySelector(':scope > .anim-top');
  if (oldTop && ANIM.shown === tr && el.dataset.bar === barKey) {
    $('#anToggle').textContent = ANIM.playing ? '⏸ 暂停' : '▶ 播放';
    oldTop.querySelector('.pos').textContent = (ANIM.i + 1) + ' / ' + steps.length + ' 步';
    $('#anSeek').value = String(ANIM.i);
    const cb = $('#anCard'); cb.setAttribute('aria-pressed', String(!!ANIM.card)); cb.textContent = ANIM.card ? '隐藏说明' : '显示说明';
    [...el.children].forEach(x => { if (x !== oldTop) x.remove(); });
    oldTop.insertAdjacentHTML('afterend', restHTML);
  } else { el.innerHTML = topHTML + restHTML; el.dataset.bar = barKey; }
  $('#anPrev').onclick""")
# 播放讲解: the bar is drawn again only when what it holds changes (朗读 on/off, the list of voices)
sub("""  if (!PLAY.on) { bar.innerHTML = ''; return; }
  bar.innerHTML =""", """  if (!PLAY.on) { bar.innerHTML = ''; bar.dataset.key = ''; return; }
  // the bar stays the same elements while it plays (a button replaced between mouse-down and mouse-up loses the click):
  // drawn again only when what it holds changes, otherwise only its words change
  const key = [PLAY.steps.length, !!PLAY.voice, PLAY.voice ? zhVoices().map(v => v.name).join('|') : ''].join('#');
  if (bar.dataset.key === key && $('#plToggle')) {
    $('#plToggle').textContent = PLAY.paused ? '▶ 继续' : '⏸ 暂停';
    bar.querySelector('.pos').textContent = (PLAY.i + 1) + ' / ' + PLAY.steps.length;
    return;
  }
  bar.dataset.key = key;
  bar.innerHTML =""")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched steady bars; template bytes', len(t.encode('utf-8')))
