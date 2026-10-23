"""Check 🏢 大厂真题 reference solutions zt/sol/<slug>.json: the 接着刷 rules (verify_ext.py: code, 小学生 lines, brief, idea, cx,
tests that all pass) plus a category (`cat`) from the list.
usage: python3.12 zt/verify_sol.py zt/in/sol_1_3.json        (a batch)
       python3.12 zt/verify_sol.py --slug asteroid-collision"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
os.environ['SOL_DIR'], os.environ['IN_DIR'] = 'zt/sol', 'zt/in'
sys.path.insert(0, ROOT)
import verify_ext as E

CATS = ['数组与哈希', '字符串', '双指针', '滑动窗口', '栈', '二分查找', '链表', '二叉树', '字典树', '堆', '回溯', '图', '图（进阶）',
        '动态规划', '动态规划（二维）', '贪心', '区间', '数学与几何', '位运算', '其他']


def check(item):
    errs = E.check_one(item)
    f = os.path.join('zt/sol', item['slug'] + '.json')
    if os.path.exists(f):
        try:
            sj = json.load(open(f, encoding='utf-8'))
            if sj.get('cat') not in CATS:
                errs.append('cat（分类）要是这些之一：' + '、'.join(CATS))
        except Exception:
            pass
    return errs


def main():
    if sys.argv[1:2] == ['--slug']:
        items = [it for f in sorted(os.listdir('zt/in')) if f.startswith('sol_') and f.endswith('.json')
                 for it in json.load(open(os.path.join('zt/in', f), encoding='utf-8')) if it['slug'] == sys.argv[2]]
    else:
        items = json.load(open(sys.argv[1], encoding='utf-8'))
    ok = 0
    for it in items:
        errs = check(it)
        if errs:
            print('✗ %s: %s' % (it['slug'], '；'.join(errs[:8])))
        else:
            ok += 1
    print('通过 %d / %d' % (ok, len(items)))
    return 0 if ok == len(items) else 1


if __name__ == '__main__':
    sys.exit(main())
