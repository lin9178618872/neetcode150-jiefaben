"""v187 「新手写法」 tab in 我的解法 (the user: 「neetcode 150，代码随想录跟接着刷原题有没有这些复杂的代码啊，帮我改成运用跟宝宝题、过渡题
用到的代码」 → chose 多加一个「新手写法」标签, the first solution stays as it is so no line number on the site moves). For every nc / carl /
ext problem whose shown solution (我的解法's first tab) uses a one-line trick (make_simp_batches.BAD), the same solution with those
lines split into plain if / for / append / a small helper def. python make_nbsol_batches.py → tiyi/in_nbsol/n_K.txt + n_K.json"""
import ast, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import shown_sol
from make_simp_batches import BAD, bad_kinds, bad_lines

def todo():
    return [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext') and bad_kinds(shown_sol(p)['c'])]

if __name__ == '__main__':
    ps = todo(); per = int(os.environ.get('PER', 7))
    od = os.path.join(HERE, 'in_nbsol'); os.makedirs(od, exist_ok=True)
    k = 0
    for k, i in enumerate(range(0, len(ps), per), 1):
        txt, meta = [], []
        for p in ps[i:i + per]:
            s = shown_sol(p); code = s['c'].rstrip('\n')
            num = '\n'.join('%2d | %s' % (j, l) for j, l in enumerate(code.split('\n'), 1))
            txt.append('=== %s（%s. %s %s）\n要拆开的写法：%s（在第 %s 行）\n「我的解法」第一个解法（行号）：\n```\n%s\n```\n它的逐行讲解 ex（一行一句，空行是 \"\"）：\n```json\n%s\n```\n\n' % (
                p['id'], p.get('n') or '', p['name'], p.get('cn', ''), '、'.join(bad_kinds(code)), '、'.join(map(str, bad_lines(code))), num,
                json.dumps(s.get('ex'), ensure_ascii=False, indent=0)))
            meta.append({'id': p['id'], 'src': p['src'], 'old_code': code, 'old_ex': s.get('ex')})
        open(os.path.join(od, 'n_%d.txt' % k), 'w', encoding='utf-8').write(''.join(txt))
        json.dump(meta, open(os.path.join(od, 'n_%d.json' % k), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', k, '| problems', len(ps), {s: sum(1 for p in ps if p['src'] == s) for s in ('nc', 'carl', 'ext')})
