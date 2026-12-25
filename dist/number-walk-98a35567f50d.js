(() => {
  function row(name, values, hl, idx = false) {
    return {name, t: 'arr', v: values, hl, idx};
  }

  function duplicates(numbers) {
    const first = new Map();
    const frames = [{
      say: '从左到右看。每看到一个数，先查袋子。袋子里没有它，就放进去。',
      items: [row('这排数', numbers, {}, true), row('袋子里见过的数', [])]
    }];
    for (const [i, number] of numbers.entries()) {
      const previous = first.get(number);
      if (previous !== undefined) {
        frames.push({
          say: '又看到 ' + number + '。袋子里已经有 ' + number + '，所以这排数里有重复。',
          items: [row('这排数', numbers, {[previous]: 'ok', [i]: 'ok'}, true),
            row('袋子里见过的数', [...first.keys()])]
        });
        return frames;
      }
      first.set(number, i);
      frames.push({
        say: '袋子里还没有 ' + number + '，把 ' + number + ' 放进去。',
        items: [row('这排数', numbers, {[i]: 'pick'}, true), row('袋子里见过的数', [...first.keys()], {[first.size - 1]: 'new'})]
      });
    }
    frames.push({
      say: '全部看完了。每次查袋子都没撞见同一个数，所以没有重复。',
      items: [row('这排数', numbers, {}, true), row('袋子里见过的数', [...first.keys()])]
    });
    return frames;
  }

  function majority(numbers) {
    const counts = new Map();
    const half = numbers.length / 2;
    const frames = [{
      say: '一共有 ' + numbers.length + ' 个数，一半是 ' + half + '。我们要找出现次数比 ' + half + ' 更多的那个数。',
      items: [row('这排数', numbers, {}, true), row('每个数出现了几次', [])]
    }];
    for (const [i, number] of numbers.entries()) {
      const count = (counts.get(number) || 0) + 1;
      counts.set(number, count);
      frames.push({
        say: '看到 ' + number + '，给它多记一次。到这里，' + number + ' 出现了 ' + count + ' 次。',
        items: [row('这排数', numbers, {[i]: 'pick'}, true), row('每个数出现了几次',
          [...counts].map(([value, times]) => value + '：' + times + ' 次'), {[Array.from(counts.keys()).indexOf(number)]: 'new'})]
      });
    }
    const answer = [...counts].find(([, times]) => times > half);
    frames.push({
      say: answer ? answer[0] + ' 出现了 ' + answer[1] + ' 次，比一半 ' + half + ' 多。它就是答案。'
        : '没有一个数的出现次数超过一半。刚好一半也不算。原题会给一排一定有答案的数。',
      items: frames.at(-1).items.map(item => ({...item, hl: {}}))
    });
    return frames;
  }

  function runningSum(numbers) {
    let sum = 0;
    const totals = [];
    const frames = [{
      say: '总数先记成 0。每走到一个格子，就把这个格子的数加进去，再把新的总数写下来。',
      items: [row('这排数', numbers, {}, true), row('一路加出来的总数', [])]
    }];
    for (const [i, number] of numbers.entries()) {
      const before = sum;
      sum += number;
      totals.push(sum);
      frames.push({
        say: '刚才的总数是 ' + before + '，再加上 ' + number + '，得到 ' + sum + '。把 ' + sum + ' 写到第 ' + (i + 1) + ' 格。',
        items: [row('这排数', numbers, {[i]: 'pick'}, true), row('一路加出来的总数', [...totals], {[i]: 'new'}, true)]
      });
    }
    frames.push({
      say: '把每一步写下的总数连起来，答案是 [' + totals.join('、') + ']。',
      items: [row('这排数', numbers, {}, true), row('一路加出来的总数', totals, {}, true)]
    });
    return frames;
  }

  const lessons = new Map([
    ['duplicate-integer', {example: [4, 2, 4, 7], makeFrames: duplicates}],
    ['zt-majority-element', {example: [8, 5, 8, 8, 5], makeFrames: majority}],
    ['zt-running-sum-of-1d-array', {example: [2, -1, 0, 3], makeFrames: runningSum}]
  ]);

  function parse(text) {
    const pieces = text.trim().replace(/^\[([^\]]*)\]$/, '$1').split(/[,，、]/).map(piece => piece.trim());
    if (pieces.length > 12 || !pieces.every(piece => /^[-+]?\d+$/.test(piece))) return null;
    const numbers = pieces.map(piece => Number(piece) + 0);
    return numbers.every(number => Math.abs(number) <= 1000000) ? numbers : null;
  }

  function build(id, numbers) {
    const {example, makeFrames} = lessons.get(id);
    return {frames: makeFrames(numbers || example), example: example.join(', ')};
  }

  function mount(host, id, renderBoard) {
    const form = host.querySelector('form');
    const input = host.querySelector('input');
    const error = host.querySelector('.number-walk-error');
    const board = host.querySelector('.number-walk-board');
    const caption = host.querySelector('.number-walk-caption');
    const count = host.querySelector('.number-walk-count');
    const prev = host.querySelector('[data-walk="prev"]');
    const next = host.querySelector('[data-walk="next"]');
    const restart = host.querySelector('[data-walk="restart"]');
    const initial = build(id);
    let frames = initial.frames;
    let position = 0;

    function render() {
      board.innerHTML = renderBoard(frames, position);
      count.textContent = '第 ' + (position + 1) + ' / ' + frames.length + ' 步';
      caption.textContent = frames[position].say;
      prev.disabled = restart.disabled = position === 0;
      next.disabled = position === frames.length - 1;
    }

    function setError(message) {
      error.textContent = message;
      input.setAttribute('aria-invalid', String(!!message));
    }

    form.addEventListener('submit', event => {
      event.preventDefault();
      const numbers = parse(input.value);
      if (!numbers) {
        setError('请输入 1 到 12 个整数，每个数从 -1000000 到 1000000。用逗号隔开，比如 4, -2, 4。');
        input.focus();
        return;
      }
      setError('');
      frames = build(id, numbers).frames;
      position = 0;
      render();
      next.focus();
    });

    input.addEventListener('input', () => setError(''));
    prev.addEventListener('click', () => {
      position--;
      render();
      if (prev.disabled) next.focus();
    });
    next.addEventListener('click', () => {
      position++;
      render();
      if (next.disabled) restart.focus();
    });
    restart.addEventListener('click', () => {
      position = 0;
      render();
      next.focus();
    });
    input.value = initial.example;
    render();
  }

  window.NCNumberWalk = {eligible: id => lessons.has(id), parse, build, mount};
})();
