"""Runs ONE ⭐ 用法 code example (hx, from stdin) line by line and prints, as JSON, every step: the line that ran, the names it
changed (repr, short) and what it printed. Used by kuse_steps.py in a fresh python -I per example."""
import io, json, sys
code = sys.stdin.read()
lines = code.split('\n')
MAX = 40
steps, out = [], io.StringIO()
state = {'line': None, 'before': {}, 'printed': 0}
def short(v):
    r = repr(v)
    return r if len(r) <= 70 else r[:67] + '…'
def snap(f):
    return {k: short(v) for k, v in f.f_locals.items() if not k.startswith('__') and not callable(v) and type(v).__name__ != 'module'}
def flush(f):
    if state['line'] is None: return
    now, before = snap(f), state['before']
    chg = {k: v for k, v in now.items() if before.get(k) != v}
    text = out.getvalue()[state['printed']:]
    state['printed'] = len(out.getvalue())
    steps.append([state['line'], chg, text])
def tr(f, ev, arg):
    if f.f_code.co_filename != '<hx>' or f.f_code.co_name != '<module>': return None
    if ev in ('line', 'return'):
        flush(f)
        if len(steps) >= MAX: sys.settrace(None); raise SystemExit
        state['line'] = f.f_lineno if ev == 'line' else None
        state['before'] = snap(f)
    return tr
g = {'__name__': '__main__'}
real = sys.stdout
sys.stdout = out
sys.settrace(tr)
try:
    exec(compile(code, '<hx>', 'exec'), g)
except SystemExit:
    pass
finally:
    sys.settrace(None)
    sys.stdout = real
print(json.dumps({'steps': steps, 'cut': len(steps) >= MAX}, ensure_ascii=False))
