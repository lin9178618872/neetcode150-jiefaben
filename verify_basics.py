"""Check the 入门基础 modules: valid JSON, every snippet runs, and printed output matches `out`.

usage: python3.12 verify_basics.py [module-id ...]
"""
import json, glob, io, os, sys, signal, contextlib

MAX_SECONDS = 5


class TimeLimit(Exception):
    pass


def run_snippet(code):
    buf = io.StringIO()

    def on_alarm(signum, frame):
        raise TimeLimit()

    signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, MAX_SECONDS)
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, "<snippet>", "exec"), {"__name__": "__main__"})
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    return buf.getvalue().strip()


def main():
    ids = sys.argv[1:]
    files = [f"basics/{i}.json" for i in ids] if ids else sorted(glob.glob("basics/*.json"))
    ok, problems = 0, []
    for f in files:
        mid = os.path.basename(f)[:-5]
        if not os.path.exists(f):
            problems.append(f"{mid}: 文件不存在"); continue
        try:
            m = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            problems.append(f"{mid}: JSON 有问题 {e}"); continue
        bad = []
        for key in ("title", "why", "sections"):
            if not m.get(key):
                bad.append(f"缺 {key}")
        for i, sec in enumerate(m.get("sections") or []):
            if not sec.get("h") or not sec.get("body"):
                bad.append(f"第{i+1}节缺标题或正文"); continue
            code = sec.get("code")
            if not code:
                continue
            try:
                out = run_snippet(code)
            except TimeLimit:
                bad.append(f"第{i+1}节代码超时"); continue
            except Exception as e:
                bad.append(f"第{i+1}节代码报错 {type(e).__name__}: {str(e)[:120]}"); continue
            want = (sec.get("out") or "").strip()
            if want and out != want:
                bad.append(f"第{i+1}节输出不符 got={out[:80]!r} want={want[:80]!r}")
        if bad:
            problems.append(f"{mid}: " + "; ".join(bad[:4]))
        else:
            ok += 1
    print(f"通过 {ok} / {len(files)}")
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
