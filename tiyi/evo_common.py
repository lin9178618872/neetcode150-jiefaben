"""Shared by make_evo_batches.py and verify_evo.py: which solution the 热身小题 was made from, and which of its lines count."""
import re

def main_sol(p):
    """the solution the mini problem was written against: the one with a recording (运行动画), else the first Python one"""
    pys = [s for s in p['sols'] if s['l'] == 'py']
    return next((s for s in p['sols'] if s.get('tr')), None) or (pys[0] if pys else p['sols'][0])

def need_lines(code):
    """line numbers (1-based) that must be given to the start or to a step: not blank, not only a comment, not only brackets,
    not inside a Python docstring"""
    out, doc = [], None
    for i, ln in enumerate(code.split('\n')):
        t = ln.strip()
        if doc:
            if doc in t: doc = None
            continue
        if t[:3] in ('"""', "'''"):
            q = t[:3]
            if t.count(q) == 1: doc = q
            continue
        if not t or t.startswith('#') or t.startswith('//') or t.startswith('/*') or t.startswith('*') or re.fullmatch(r'[{}()\[\];,]+', t):
            continue
        out.append(i + 1)
    return out

def shown_sol(p):
    """the solution 「我的解法」 opens on: the page sorts p.sols by (d2 + d), newest first (a stable sort)"""
    return sorted(p['sols'], key=lambda s: (s.get('d2') or '') + (s.get('d') or ''), reverse=True)[0]
