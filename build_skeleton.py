"""Derive a memorisable skeleton from each solution's real code, using the syntax tree.

Structural lines (class / def / for / while / if / elif / else / try / with / return / break / continue)
stay verbatim; the lines that do the actual computing are masked down to their left-hand side, so the
shape of the solution is visible and the details are for you to recall.

Output: skeletons.json  {key: [{"l": line, "t": display text, "h": true when masked}]}
  key is "<problem id>" for the newest Python solution of that problem.
"""
import ast, json, sys


STRUCT = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef, ast.For, ast.AsyncFor, ast.While,
          ast.If, ast.With, ast.AsyncWith, ast.Try, ast.ExceptHandler, ast.Match)


def head_text(node, lines):
    """The first physical line of a compound statement, e.g. 'for i, n in enumerate(nums):'."""
    return lines[node.lineno - 1].rstrip()


def mask_simple(node, lines):
    """One display line for a simple statement, with the right-hand side hidden."""
    indent = " " * (len(lines[node.lineno - 1]) - len(lines[node.lineno - 1].lstrip()))
    try:
        if isinstance(node, ast.Assign):
            targets = ", ".join(ast.unparse(t) for t in node.targets)
            return indent + targets + " = …"
        if isinstance(node, ast.AugAssign):
            op = {ast.Add: "+=", ast.Sub: "-=", ast.Mult: "*=", ast.Div: "/=", ast.FloorDiv: "//=",
                  ast.Mod: "%=", ast.BitOr: "|=", ast.BitAnd: "&=", ast.BitXor: "^=",
                  ast.LShift: "<<=", ast.RShift: ">>=", ast.Pow: "**="}.get(type(node.op), "=")
            return indent + ast.unparse(node.target) + " " + op + " …"
        if isinstance(node, ast.AnnAssign):
            return indent + ast.unparse(node.target) + " = …"
        if isinstance(node, ast.Return):
            if node.value is None:
                return indent + "return"
            if isinstance(node.value, (ast.Name, ast.Constant)):
                return indent + "return " + ast.unparse(node.value)
            return indent + "return …"
        if isinstance(node, ast.Expr):
            v = node.value
            if isinstance(v, ast.Call):
                f = v.func
                if isinstance(f, ast.Attribute):
                    return indent + ast.unparse(f) + "(…)"
                if isinstance(f, ast.Name):
                    return indent + f.id + "(…)"
            return indent + "…"
        if isinstance(node, (ast.Break, ast.Continue, ast.Pass)):
            return lines[node.lineno - 1].rstrip()
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal, ast.Delete, ast.Raise, ast.Assert)):
            return lines[node.lineno - 1].rstrip()
    except Exception:
        pass
    return indent + "…"


def walk(body, lines, out, elses=None):
    for node in body:
        if isinstance(node, STRUCT):
            out.append({"l": node.lineno, "t": head_text(node, lines), "h": False})
            walk(node.body, lines, out)
            if isinstance(node, ast.If) and node.orelse:
                first = node.orelse[0]
                # `elif` keeps its own header line; a plain `else:` needs one synthesised
                if isinstance(first, ast.If) and lines[first.lineno - 1].lstrip().startswith("elif"):
                    walk(node.orelse, lines, out)
                else:
                    indent = " " * (len(lines[node.lineno - 1]) - len(lines[node.lineno - 1].lstrip()))
                    out.append({"l": first.lineno - 1, "t": indent + "else:", "h": False})
                    walk(node.orelse, lines, out)
            elif getattr(node, "orelse", None):
                walk(node.orelse, lines, out)
            for h in getattr(node, "handlers", []):
                out.append({"l": h.lineno, "t": head_text(h, lines), "h": False})
                walk(h.body, lines, out)
            if getattr(node, "finalbody", None):
                walk(node.finalbody, lines, out)
        else:
            out.append({"l": node.lineno, "t": mask_simple(node, lines), "h": True})


def skeleton(code):
    lines = code.split("\n")
    tree = ast.parse(code)
    out = []
    walk(tree.body, lines, out)
    out.sort(key=lambda x: x["l"])
    return out


def main():
    data = json.load(open("data_sorted.json", encoding="utf-8"))
    extra = json.load(open("newprobs.json", encoding="utf-8"))
    out, bad = {}, []

    def add(pid, code):
        try:
            sk = skeleton(code)
            if sk:
                out[pid] = sk
        except Exception as e:
            bad.append("%s: %s" % (pid, str(e)[:80]))

    for p in data:
        pys = [s for s in p["sols"] if s["l"] == "py"]
        if not pys:
            continue
        newest = max(pys, key=lambda s: (s["d2"], s["d"]))
        add(p["id"], newest["c"])
    for p in extra:
        add(p["id"], p["sols"][0]["c"])

    json.dump(out, open("skeletons.json", "w", encoding="utf-8"), ensure_ascii=False)
    hidden = sum(1 for v in out.values() for x in v if x["h"])
    kept = sum(1 for v in out.values() for x in v if not x["h"])
    print("骨架 %d 题；骨干行 %d，遮住的细节行 %d，失败 %d" % (len(out), kept, hidden, len(bad)))
    for b in bad[:10]:
        print("  " + b)


if __name__ == "__main__":
    main()
