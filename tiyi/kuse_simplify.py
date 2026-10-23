"""v110: the user finds `[a[i] + b[i] for i in …]`-style one-liners hard — rewrite the ⭐ 用法 code examples (tiyi/kuse2 hx) into
plain loops: list / set / dict comprehensions → an empty one + for (+ if) + append / add / [k] = v; sum(… for …) → a running
total; any other comprehension or generator used inside a call → built first into a list; `x = a if c else b` → if / else.
lambda stays. Every rewrite is run and must print exactly the same (ho), else the example is kept as it was.
Backup of the old files: tiyi/kuse2.before-simple/.  usage: python kuse_simplify.py"""
import ast, glob, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))

class Simplify:
    def __init__(self, used): self.used, self.n = set(used), 0
    def tmp(self, base):
        for nm in [base, base + '2', base + '3', 'vals', 'items']:
            if nm not in self.used: self.used.add(nm); return nm
        raise ValueError
    def loops(self, gens, inner):
        """for v in it: [if c:] … nested, innermost holding `inner` (a list of statements)"""
        body = inner
        for g in reversed(gens):
            for cond in reversed(g.ifs): body = [ast.If(test=cond, body=body, orelse=[])]
            body = [ast.For(target=g.target, iter=g.iter, body=body, orelse=[])]
        return body
    def build(self, name, comp):
        """statements that build `name` the long way from a ListComp / SetComp / DictComp / GeneratorExp (→ list)"""
        N = lambda: ast.Name(id=name, ctx=ast.Load())
        if isinstance(comp, ast.DictComp):
            init = ast.Dict(keys=[], values=[])
            add = ast.Assign(targets=[ast.Subscript(value=N(), slice=comp.key, ctx=ast.Store())], value=comp.value)
        else:
            init = ast.Call(func=ast.Name(id='set', ctx=ast.Load()), args=[], keywords=[]) if isinstance(comp, ast.SetComp) else ast.List(elts=[], ctx=ast.Load())
            meth = 'add' if isinstance(comp, ast.SetComp) else 'append'
            add = ast.Expr(ast.Call(func=ast.Attribute(value=N(), attr=meth, ctx=ast.Load()), args=[comp.elt], keywords=[]))
        return [ast.Assign(targets=[ast.Name(id=name, ctx=ast.Store())], value=init)] + self.loops(comp.generators, [add])
    def stmts(self, body):
        out = []
        for st in body:
            for fld in ('body', 'orelse'):
                if isinstance(st, (ast.For, ast.While, ast.If)) and getattr(st, fld, None): setattr(st, fld, self.stmts(getattr(st, fld)))
            out += self.stmt(st)
        return out
    def stmt(self, st):
        C = (ast.ListComp, ast.SetComp, ast.DictComp)
        # name = [ … for … ]
        if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name) and isinstance(st.value, C):
            self.n += 1; return self.build(st.targets[0].id, st.value)
        # name = sum(x for …)  → running total
        if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name) and isinstance(st.value, ast.Call) \
                and isinstance(st.value.func, ast.Name) and st.value.func.id == 'sum' and len(st.value.args) == 1 and not st.value.keywords \
                and isinstance(st.value.args[0], (ast.GeneratorExp, ast.ListComp)):
            g, name = st.value.args[0], st.targets[0].id
            self.n += 1
            return [ast.Assign(targets=[ast.Name(id=name, ctx=ast.Store())], value=ast.Constant(0))] + \
                self.loops(g.generators, [ast.AugAssign(target=ast.Name(id=name, ctx=ast.Store()), op=ast.Add(), value=g.elt)])
        # name = a if c else b
        if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name) and isinstance(st.value, ast.IfExp):
            t = st.targets[0].id; v = st.value
            self.n += 1
            return [ast.If(test=v.test, body=[ast.Assign(targets=[ast.Name(id=t, ctx=ast.Store())], value=v.body)],
                           orelse=[ast.Assign(targets=[ast.Name(id=t, ctx=ast.Store())], value=v.orelse)])]
        # any other comprehension / generator inside this statement (not inside a lambda): build it first into a list
        pre = []
        class Lift(ast.NodeTransformer):
            def visit_Lambda(s, node): return node
            def visit_ListComp(s, node): return s.lift(node, 'result')
            def visit_SetComp(s, node): return s.lift(node, 'result')
            def visit_DictComp(s, node): return s.lift(node, 'table')
            def visit_GeneratorExp(s, node): return s.lift(node, 'values')
            def lift(s, node, base):
                if any(isinstance(x, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)) for x in ast.walk(node) if x is not node): return node
                if any(isinstance(x, ast.Name) and x.id in {g2.target.id for g2 in node.generators if isinstance(g2.target, ast.Name)} and False for x in []): pass
                nm = self.tmp(base); pre.extend(self.build(nm, node)); return ast.Name(id=nm, ctx=ast.Load())
        if isinstance(st, (ast.Assign, ast.Expr, ast.AugAssign)):
            st = Lift().visit(st)
            if pre: self.n += 1
        return pre + [st]

def run(code):
    r = subprocess.run([sys.executable, '-I', '-c', code], capture_output=True, text=True, timeout=3, cwd='/tmp')
    return r.stdout.rstrip('\n') if r.returncode == 0 else None

changed = kept = 0
for f in sorted(glob.glob(os.path.join(HERE, 'kuse2', '*.json'))):
    j = json.load(open(f, encoding='utf-8')); dirty = False
    for e in j['ex']:
        try:
            t = ast.parse(e['hx'])
            S = Simplify({n.id for n in ast.walk(t) if isinstance(n, ast.Name)})
            t.body = S.stmts(t.body)
            if not S.n: continue
            new = ast.unparse(ast.fix_missing_locations(t))
        except Exception:
            kept += 1; continue
        if run(new) == e['ho'].rstrip('\n'):
            e['hx'] = new; dirty = True; changed += 1
        else:
            kept += 1
    if dirty: json.dump(j, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('rewritten', changed, '| left as they were (rewrite did not print the same)', kept)
