"""Record how each 热身小题's reference answer runs on one of its tests (for the page's 🎬 答案动画), in the same step format
as trace_runner.py: steps [{l: line in the mini code, d: changed names}], args, ret, ti (which test). The first test (the
例子 on the card) unless it takes more than LONG steps; then the test that finishes in the fewest steps.
Writes tiyi/mini_tr/<id>.json; `python trace_mini.py baby` does the same for the 🍼 宝宝题 (tiyi/baby → tiyi/baby_tr)."""
import json, os, sys, glob, copy, signal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import trace_runner as T

MAX = 300
LONG = 120
SRC = sys.argv[1] if len(sys.argv) > 1 else 'mini'
os.makedirs(os.path.join(HERE, SRC + '_tr'), exist_ok=True)

def trace(m, ti=0):
    ns = {'deque': T.deque, 'defaultdict': T.defaultdict, 'Counter': T.Counter, 'OrderedDict': T.OrderedDict, 'collections': T.collections,
          'heapq': T.heapq, 'math': T.math, 'bisect': T.bisect, 'itertools': T.itertools, 'functools': T.functools, 'string': T.string}
    exec(compile(m['code'], T.SOL_FILE, 'exec'), ns)
    fn = ns[m['fn']]
    args = copy.deepcopy(m['tests'][ti]['in'])
    before = {name: T.conv(v) for name, v in zip(m['args'], args)}
    steps, prev, extra = [], {}, {'trunc': False}

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != T.SOL_FILE or frame.f_code.co_name.startswith('<'):   # skip lambdas / generator expressions
            return None
        if event == 'line':
            if len(steps) >= MAX:
                extra['trunc'] = True
                raise T.StepLimit()
            snap = T.snapshot(frame)
            diff = {k: v for k, v in snap.items() if k not in prev or prev[k] != v}
            for k in prev:
                if k not in snap:
                    diff[k] = {'__del': True}
            steps.append({'l': frame.f_lineno, 'd': diff})
            prev.clear(); prev.update(snap)
        return tracer

    def on_alarm(signum, frame):
        raise T.TimeLimit()
    ret = None
    signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, 5)
    sys.settrace(tracer)
    try:
        ret = fn(*args)
    except T.StepLimit:
        pass
    except T.TimeLimit:
        extra['trunc'] = True
    finally:
        sys.settrace(None)
        signal.setitimer(signal.ITIMER_REAL, 0)
    return {'method': m['fn'], 'args': before, 'ret': T.conv(ret), 'steps': steps, 'trunc': extra['trunc'], 'ti': ti}

done, trunc, fail, lens, other = 0, 0, [], [], 0
for f in sorted(glob.glob(os.path.join(HERE, SRC, '*.json'))):
    pid = os.path.basename(f)[:-5]
    m = json.load(open(f, encoding='utf-8'))
    try:
        tr = trace(m)
        if tr['trunc'] or len(tr['steps']) > LONG:
            for k in range(1, len(m['tests'])):
                try:
                    t2 = trace(m, k)
                except Exception:
                    continue
                if not t2['trunc'] and t2['steps'] and (tr['trunc'] or len(t2['steps']) < len(tr['steps'])):
                    tr = t2
        if not tr['steps']:
            fail.append(pid + ': no steps'); continue
        json.dump(tr, open(os.path.join(HERE, SRC + '_tr', pid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        done += 1; trunc += tr['trunc']; lens.append(len(tr['steps'])); other += tr['ti'] > 0
    except Exception as e:
        fail.append('%s: %s' % (pid, e))
lens.sort()
print('recorded %d | another test %d | cut short %d | failed %d | steps: median %d, max %d' % (done, other, trunc, len(fail), lens[len(lens) // 2] if lens else 0, lens[-1] if lens else 0))
for x in fail[:10]: print('  ', x)
