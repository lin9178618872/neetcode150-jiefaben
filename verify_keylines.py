"""Check keylines/<id>.json for one batch (or all).

usage: python3.12 verify_keylines.py keyline_in/batch_3.json
"""
import json, os, re, sys, glob

TRIVIAL = re.compile(r"^\s*(class\s+\w+|def\s+\w+.*:|#.*|pass|else:|try:|except.*:|finally:)\s*$")


def main():
    if len(sys.argv) > 1:
        rows = json.load(open(sys.argv[1], encoding="utf-8"))
    else:
        rows = json.load(open("keyline_all.json", encoding="utf-8"))
    ok, bad = 0, []
    for r in rows:
        pid, code = r["id"], r["code"]
        f = "keylines/%s.json" % pid
        if not os.path.exists(f):
            bad.append("%s: 缺文件" % pid); continue
        try:
            k = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            bad.append("%s: JSON 有问题 %s" % (pid, e)); continue
        lines = code.split("\n")
        errs = []
        if k.get("id") != pid:
            errs.append("id 字段应为 %s" % pid)
        s = str(k.get("summary") or "").strip()
        if not s or len(s) > 80:
            errs.append("summary 为空或超过 80 字")
        keys = k.get("key")
        if not isinstance(keys, list) or not (1 <= len(keys) <= 3):
            errs.append("key 需要 1-3 条")
            keys = []
        seen = set()
        for it in keys:
            l = it.get("l")
            if not isinstance(l, int) or not (1 <= l <= len(lines)):
                errs.append("行号 %r 不存在" % l); continue
            if not lines[l - 1].strip():
                errs.append("第 %d 行是空行" % l)
            elif TRIVIAL.match(lines[l - 1]):
                errs.append("第 %d 行太空泛（%s）" % (l, lines[l - 1].strip()[:30]))
            if l in seen:
                errs.append("第 %d 行重复" % l)
            seen.add(l)
            w = str(it.get("why") or "").strip()
            if not w or len(w) > 70:
                errs.append("第 %d 行的 why 为空或超过 70 字" % l)
            if '"' in w or '"' in s:
                errs.append("文字里有 ASCII 双引号")
        if errs:
            bad.append("%s: %s" % (pid, "; ".join(errs[:4])))
        else:
            ok += 1
    print("通过 %d / %d" % (ok, len(rows)))
    for b in bad:
        print("  失败 " + b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
