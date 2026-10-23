"""Record a step-by-step trace for each newly written solution (first test case).

Reuses the value serializer from trace_runner.py and the argument builder from verify_new.py.
Output: traces_new.json  {slug: {"args":…, "ret":…, "steps":[…], "trunc":bool}}
"""
import json, glob, os, sys, signal

import trace_runner as TR          # conv(), snapshot(), limits
import verify_new as V             # build(), NS, ListNode/TreeNode/Node

SOL_FILE = TR.SOL_FILE


def run_one(sol_json, case):
    ns = dict(V.NS)
    exec(compile(sol_json["code"], SOL_FILE, "exec"), ns)
    Solution = ns["Solution"]
    obj = Solution()
    mname = sol_json.get("method")
    if not mname or not hasattr(obj, mname):
        cands = [n for n in dir(obj) if not n.startswith("_") and callable(getattr(obj, n))]
        mname = cands[0] if cands else None
    args = {k: V.build(v) for k, v in (case.get("args") or {}).items()}
    args_before = {k: TR.conv(v) for k, v in args.items()}

    steps, prev, extra = [], {}, {"trunc": False}

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != SOL_FILE:
            return None
        if event == "line":
            if len(steps) >= TR.MAX_STEPS:
                extra["trunc"] = True
                raise TR.StepLimit()
            snap = TR.snapshot(frame)
            diff = {k: v for k, v in snap.items() if k not in prev or prev[k] != v}
            for k in prev:
                if k not in snap:
                    diff[k] = {"__del": True}
            steps.append({"l": frame.f_lineno, "d": diff})
            prev.clear()
            prev.update(snap)
        return tracer

    def on_alarm(signum, frame):
        raise TR.TimeLimit()

    ret = None
    signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, TR.MAX_SECONDS)
    sys.settrace(tracer)
    try:
        ret = getattr(obj, mname)(**args)
    except TR.StepLimit:
        pass
    except TR.TimeLimit:
        extra["trunc"] = True
    finally:
        sys.settrace(None)
        signal.setitimer(signal.ITIMER_REAL, 0)
    return {"method": mname, "args": args_before, "ret": TR.conv(ret),
            "steps": steps, "trunc": extra["trunc"]}


def main():
    out, bad = {}, []
    for f in sorted(glob.glob("newsol/*.json")):
        slug = os.path.basename(f)[:-5]
        try:
            sj = json.load(open(f, encoding="utf-8"))
            case = (sj.get("tests") or [None])[0]
            if not case:
                bad.append("%s: 没有测试用例" % slug); continue
            out[slug] = run_one(sj, case)
        except Exception as e:
            bad.append("%s: %s %s" % (slug, type(e).__name__, str(e)[:120]))
    json.dump(out, open("traces_new.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("录制 %d 题，失败 %d" % (len(out), len(bad)))
    for b in bad:
        print("  " + b)
    trunc = [k for k, v in out.items() if v["trunc"]]
    print("步数超上限被截断: %d %s" % (len(trunc), trunc[:6]))


if __name__ == "__main__":
    main()
