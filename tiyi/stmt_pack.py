"""v152: every nc / carl / ext problem's statement in both languages → tiyi/stmt_all.json {id: {cn, en}} for build.rb (p.stmt).
The source text is common.statement (leetcode.cn's Chinese, or NeetCode's English for the 7 paid ones, its markdown taken off);
the other language is the checked translation in tiyi/stmt/<id>.json (tiyi/verify_stmt.py). leetcode.cn's text lost whatever stood
between < and > (constraints, inequalities): tiyi/stmt_fix/<id>.json {cn, en} restores both (tiyi/verify_stmt_fix.py) and wins.
LeetCode's 「Create the variable named … midway in the function」 line (a marker, not part of the problem) is taken out. Problems
without a translation yet get the one language they have."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data, statement

def plain_md(t):
    t = re.sub(r'(?m)^\s*```\w*\s*$', '', t)
    t = t.replace('**', '').replace('`', '')
    t = re.sub(r'\$([^$]*)\$', lambda m: m.group(1).replace('\\times', '×'), t)
    return re.sub(r'\n{3,}', '\n\n', t).strip()

CSS = re.compile(r'(?m)^[ \t]*[.#\w][^\n{}]*\{\n[^{}]*?\n[ \t]*\}[ \t]*\n?')     # a <style> block that slipped into the text
TRAP = re.compile(r'(?mi)^.*(Create the variable named \w+|创建(一个)?名为\s*\w+\s*的变量).*\n?')

out, both = {}, 0
for p in page_data():
    if p['src'] not in ('nc', 'carl', 'ext'): continue
    q, text = statement(p)
    f = os.path.join(HERE, 'stmt', p['id'] + '.json')
    tr = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    if q.get('text_from'): s = {'en': plain_md(text), 'cn': tr.get('cn')}
    else: s = {'cn': text, 'en': tr.get('en')}
    fx = os.path.join(HERE, 'stmt_fix', p['id'] + '.json')
    if os.path.exists(fx): s = {k: json.load(open(fx, encoding='utf-8'))[k] for k in ('cn', 'en')}
    s = {k: re.sub(r'\n{3,}', '\n\n', TRAP.sub('', CSS.sub('', v))).strip() for k, v in s.items() if v}
    if s.get('en'): s['en'] = s['en'].replace('[图]', '[Figure]')
    both += len(s) == 2
    out[p['id']] = s
json.dump(out, open(os.path.join(HERE, 'stmt_all.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('statements: %d problems, %d in both languages' % (len(out), both))
