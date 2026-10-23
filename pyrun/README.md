# ▶ 运行我的代码 — Python in the page

- Python is **Pyodide 0.27.8** (CPython 3.12.7 compiled to WebAssembly), from the official npm package
  (`pyodide-0.27.8.tgz`, sha512 checked against registry.npmjs.org).
- The published artifact may only fetch its **own published files** (not CDN files at run time), and `.zip` is not a served
  type. So `py/` holds `pyodide.js`, `pyodide.asm.js`, `pyodide.asm.wasm`, `pyodide-lock.json` and **`python_stdlib.js`**
  (= `python_stdlib.zip` as base64: `self.PY_STDLIB_B64="…"`). The worker (vivid_pyrun.js `PY_WORKER_SRC`) imports it,
  decodes it and answers Pyodide's fetch of `…/__stdlib__.zip` from memory (a `blob:` URL cannot be fetched there).
- Publish them once with the page: `files: {"py/pyodide.js": "pyrun/py/pyodide.js", …}`; later publishes keep them.
- The offline copy (file://) loads Pyodide from `https://cdn.jsdelivr.net/npm/pyodide@0.27.8/` (needs internet).
- `harness.py` is the checker (embedded as `PY_HARNESS` by patch_pyrun.py): the same rules as tiyi/verify_mini.py and
  tiyi/vary_run.py. Every card's reference answer passes all of its tests through it (3325 cards, 14702 tests).
- Tests: `testkit/rt.py pyruntest` (REAL time — dump.sh's virtual time never lets a worker download Python).
