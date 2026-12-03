/* Web Worker running CPython 3 via Pyodide for CodeRunner-style test execution */

const PYODIDE_BASE = "https://cdn.jsdelivr.net/pyodide/v0.27.5/full/";
importScripts(PYODIDE_BASE + "pyodide.js");

let pyodideReady = null;

const RUNNER_PY = `
import contextlib, io, json, traceback

def _run_tests(payload_json):
    payload = json.loads(payload_json)
    user_code = payload["code"]
    tests = payload["tests"]

    def normalize_output(s):
        lines = s.replace("\\r\\n", "\\n").split("\\n")
        while lines and lines[-1] == "":
            lines.pop()
        return "\\n".join(line.rstrip() for line in lines)

    def compare_output(got_raw, expected_raw, mode):
        got = normalize_output(got_raw)
        exp = normalize_output(expected_raw)
        if got == exp:
            return True, got, exp
        if mode == "set_lines":
            got_lines = got.split("\\n") if got else []
            exp_lines = exp.split("\\n") if exp else []
            if len(got_lines) == len(exp_lines):
                try:
                    safe_globals = {"__builtins__": {"frozenset": frozenset, "set": set}}
                    if all(eval(g, safe_globals) == eval(e, safe_globals) for g, e in zip(got_lines, exp_lines)):
                        return True, got, exp
                except Exception:
                    pass
        return False, got, exp

    base_ns = {}
    try:
        exec(compile(user_code, "<submission>", "exec"), base_ns)
    except Exception:
        return json.dumps({
            "compile_error": traceback.format_exc(),
            "results": []
        })

    results = []
    for t in tests:
        test_ns = dict(base_ns)
        buf = io.StringIO()
        err = None
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(t["code"], "<test>", "exec"), test_ns)
        except Exception:
            err = traceback.format_exc()

        got_raw = buf.getvalue()
        if err is not None:
            got_display = (got_raw + ("\\n" if got_raw and not got_raw.endswith("\\n") else "") + "***Run error***\\n" + err).strip()
            results.append({
                "code": t["code"],
                "expected": normalize_output(t.get("expected", "")),
                "got": got_display,
                "passed": False,
            })
        else:
            passed, got_norm, exp_norm = compare_output(
                got_raw,
                t.get("expected", ""),
                t.get("compare_mode", "exact"),
            )
            results.append({
                "code": t["code"],
                "expected": exp_norm,
                "got": got_norm,
                "passed": passed,
            })

    return json.dumps({"compile_error": None, "results": results})
`;

async function initPyodide() {
  if (!pyodideReady) {
    pyodideReady = (async () => {
      const py = await loadPyodide({ indexURL: PYODIDE_BASE });
      await py.runPythonAsync(RUNNER_PY);
      self.postMessage({ type: "ready" });
      return py;
    })().catch((err) => {
      pyodideReady = null;
      self.postMessage({ type: "init_error", error: String(err) });
      throw err;
    });
  }
  return pyodideReady;
}

initPyodide();

self.onmessage = async (e) => {
  const msg = e.data;
  if (msg.type !== "run") return;
  try {
    const py = await initPyodide();
    py.globals.set("_payload_json", JSON.stringify({ code: msg.code, tests: msg.tests }));
    const outJson = py.runPython("_run_tests(_payload_json)");
    self.postMessage({ type: "result", id: msg.id, data: JSON.parse(outJson) });
  } catch (err) {
    self.postMessage({
      type: "result",
      id: msg.id,
      data: { compile_error: String(err), results: [] },
    });
  }
};
