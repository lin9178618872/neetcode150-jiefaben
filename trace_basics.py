"""Record a step-by-step trace for every runnable snippet in the 入门基础 modules.

Output: basics_traces.json  {module_id: {section_index: {"steps":[{"l":line,"d":{var:val},"o":printed_len}], "out": "...", "trunc":bool}}}
"""
import json, glob, io, os, sys, signal, contextlib, types

import trace_runner as TR      # conv() and the limits

MAX_STEPS = 200
MAX_SECONDS = 5
SNIP = "<snippet>"


class TimeLimit(Exception):
    pass


class StepLimit(Exception):
    pass


SKIP_TYPES = (types.ModuleType, types.FunctionType, types.BuiltinFunctionType, type)


def snap(frame):
    out = {}
    for name, val in frame.f_locals.items():
        if name.startswith("__") or isinstance(val, SKIP_TYPES):
            continue
        try:
            out[name] = TR.conv(val)
        except Exception:
            pass
    return out


def run(code):
    buf = io.StringIO()
    steps, prev, extra = [], {}, {"trunc": False}

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != SNIP:
            return None
        if event == "line":
            if len(steps) >= MAX_STEPS:
                extra["trunc"] = True
                raise StepLimit()
            s = snap(frame)
            diff = {k: v for k, v in s.items() if k not in prev or prev[k] != v}
            for k in prev:
                if k not in s:
                    diff[k] = {"__del": True}
            steps.append({"l": frame.f_lineno, "d": diff, "o": len(buf.getvalue())})
            prev.clear()
            prev.update(s)
        return tracer

    def on_alarm(signum, frame):
        raise TimeLimit()

    signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, MAX_SECONDS)
    ns = {"__name__": "__main__"}
    try:
        with contextlib.redirect_stdout(buf):
            sys.settrace(tracer)
            exec(compile(code, SNIP, "exec"), ns)
    except (StepLimit, TimeLimit):
        extra["trunc"] = True
    finally:
        sys.settrace(None)
        signal.setitimer(signal.ITIMER_REAL, 0)
    # one final step so the last line's effect is visible
    steps.append({"l": -1, "d": {}, "o": len(buf.getvalue())})
    return {"steps": steps, "out": buf.getvalue(), "trunc": extra["trunc"]}


def main():
    out, bad, n = {}, [], 0
    for f in sorted(glob.glob("basics/*.json")):
        mid = os.path.basename(f)[:-5]
        m = json.load(open(f, encoding="utf-8"))
        mod = {}
        for i, sec in enumerate(m.get("sections") or []):
            code = sec.get("code")
            if not code:
                continue
            try:
                tr = run(code)
                if len(tr["steps"]) > 1:
                    mod[str(i)] = tr
                    n += 1
            except Exception as e:
                bad.append("%s#%d: %s %s" % (mid, i + 1, type(e).__name__, str(e)[:100]))
        if mod:
            out[mid] = mod
    json.dump(out, open("basics_traces.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("录制 %d 段例子，失败 %d" % (n, len(bad)))
    for b in bad:
        print("  " + b)


if __name__ == "__main__":
    main()
