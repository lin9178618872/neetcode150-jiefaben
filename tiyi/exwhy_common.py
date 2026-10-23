"""Shared by make_exwhy_batches.py and verify_exwhy.py: the cards of a problem (🍼 baby, 🧩 mini, 🔀 vary 1–2, 🏢 vary 3), the
examples the page shows on each (its first two tests), and those examples written the way the page writes them."""
import json

CARD_NAME = {'baby': '🍼 宝宝题', 'mini': '🧩 热身小题', 'v0': '🔀 变形题 1', 'v1': '🔀 变形题 2', 'v2': '🏢 大厂面试追问'}

def pyrepr(v):
    """the page's pyRepr (JS): True / False / None, "text", [..], {"k": v}; a whole float has no .0 (String(2.0) is "2")"""
    if v is None: return 'None'
    if v is True: return 'True'
    if v is False: return 'False'
    if isinstance(v, float) and v.is_integer(): return str(int(v))
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return '[' + ', '.join(pyrepr(x) for x in v) + ']'
    if isinstance(v, dict): return '{' + ', '.join(json.dumps(k, ensure_ascii=False) + ': ' + pyrepr(x) for k, x in v.items()) + '}'
    return str(v)

def call(m, t):
    """the page's miniCall"""
    if t.get('ops'): return ', '.join('%s(%s)' % (o, ', '.join(pyrepr(a) for a in ((t.get('args') or [])[k] if k < len(t.get('args') or []) else []))) for k, o in enumerate(t['ops']))
    if isinstance(t.get('in'), dict): return '%s(%s)' % (m['fn'], ', '.join('%s=%s' % (k, pyrepr(v)) for k, v in t['in'].items()))
    return '%s(%s)' % (m['fn'], ', '.join(pyrepr(a) for a in (t.get('in') or [])))

def cards(p):
    """[(lv, card)] in the page's order"""
    out = []
    if p.get('baby'): out.append(('baby', p['baby']))
    if p.get('mini'): out.append(('mini', p['mini']))
    out += [('v%d' % k, v) for k, v in enumerate(p.get('vary') or [])]
    return out

def examples(m):
    return (m.get('tests') or [])[:2]

def slot(j, lv):
    """the list of explanations for card lv in a tiyi/exwhy/<id>.json"""
    if lv in ('baby', 'mini'): return j.get(lv)
    k = int(lv[1:])
    v = j.get('vary') or []
    return v[k] if k < len(v) else None
