#!/usr/bin/env python3
"""Minimal local Moodle CodeRunner-style practice server for CS1302A mistakes."""

import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROBLEMS_FILE = BASE_DIR / "problems.json"
INDEX_FILE = BASE_DIR / "index.html"
PORT = int(os.environ.get("PORT", "13020"))

RUNNER_SCRIPT = r'''
import contextlib, io, json, sys, traceback

payload = json.loads(sys.stdin.read())
user_code = payload["code"]
tests = payload["tests"]

def normalize_output(s):
    lines = s.replace("\r\n", "\n").split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(line.rstrip() for line in lines)

def compare_output(got_raw, expected_raw, mode):
    got = normalize_output(got_raw)
    exp = normalize_output(expected_raw)
    if got == exp:
        return True, got, exp
    if mode == "set_lines":
        got_lines = got.split("\n") if got else []
        exp_lines = exp.split("\n") if exp else []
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
    print(json.dumps({
        "compile_error": traceback.format_exc(),
        "results": []
    }))
    sys.exit(0)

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
        got_display = (got_raw + ("\n" if got_raw and not got_raw.endswith("\n") else "") + "***Run error***\n" + err).strip()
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

print(json.dumps({"compile_error": None, "results": results}))
'''


def load_problems():
    with open(PROBLEMS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def run_submission(problem_id: str, code: str):
    problems = {p["id"]: p for p in load_problems()}
    if problem_id not in problems:
        return {"compile_error": f"Unknown problem id: {problem_id}", "results": []}

    problem = problems[problem_id]
    payload = json.dumps({"code": code, "tests": problem["tests"]})

    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"

    try:
        proc = subprocess.run(
            [sys.executable, "-c", RUNNER_SCRIPT],
            input=payload,
            text=True,
            capture_output=True,
            timeout=5,
            env=env,
        )
    except subprocess.TimeoutExpired:
        return {
            "compile_error": "TimeoutError: Execution exceeded 5 seconds (possible infinite loop).",
            "results": [],
        }

    if proc.returncode != 0 and not proc.stdout.strip():
        return {
            "compile_error": proc.stderr or f"Process exited with code {proc.returncode}",
            "results": [],
        }

    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {
            "compile_error": f"Unexpected output:\n{proc.stdout}\n{proc.stderr}",
            "results": [],
        }


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            body = INDEX_FILE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        elif path == "/cheatsheet.html":
            body = (BASE_DIR / "cheatsheet.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        elif path == "/py-worker.js":
            body = (BASE_DIR / "py-worker.js").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/javascript; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        elif path in ("/api/problems", "/problems.json"):
            self._send_json(load_problems())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/api/run":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            try:
                req = json.loads(raw.decode("utf-8"))
                result = run_submission(req["problem_id"], req["code"])
                self._send_json(result)
            except Exception as e:
                self._send_json({"compile_error": str(e), "results": []}, status=400)
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"CS1302A Mistake Practice running at http://127.0.0.1:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
