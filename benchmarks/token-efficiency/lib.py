"""Shared helpers for the token-efficiency benchmark (verify.py, measure.py)."""
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent


def load_manifest():
    return json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))


def load_task(task_id):
    task = json.loads((ROOT / "tasks" / task_id / "task.json").read_text(encoding="utf-8"))
    assert task["id"] == task_id, f"{task_id}: id mismatch"
    return task


def solution_path(task_id, lang_cfg):
    return ROOT / "tasks" / task_id / lang_cfg["file"]


# ── Fixture literals ────────────────────────────────────────────────────────

def _check_str(s):
    bad = set("\"'\\\n{}") & set(s)
    assert not bad, f"fixture string {s!r} contains unsupported characters {bad}"


def how_literal(v):
    """Render a JSON value as a Howlang literal expression."""
    if v is None:
        return "none"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, (int, float)):
        text = repr(v)
        assert "e" not in text and "inf" not in text and "nan" not in text, text
        return text
    if isinstance(v, str):
        _check_str(v)
        return "'" + v + "'"
    if isinstance(v, list):
        if not v:
            return "list()"
        return "{" + ", ".join(how_literal(x) for x in v) + "}"
    if isinstance(v, dict):
        if not v:
            return "{}"
        return "{" + ", ".join(how_literal(k) + ": " + how_literal(x) for k, x in v.items()) + "}"
    raise TypeError(type(v))


def _walk_strings(v):
    if isinstance(v, str):
        _check_str(v)
    elif isinstance(v, list):
        for x in v:
            _walk_strings(x)
    elif isinstance(v, dict):
        for k, x in v.items():
            _walk_strings(k)
            _walk_strings(x)


# ── Program assembly ────────────────────────────────────────────────────────

def driver(lang, task):
    entry = task["entry"]
    cases = [c["args"] for c in task["cases"]]
    for args in cases:
        _walk_strings(args)
    if lang.startswith("howlang"):
        lines = [f"print(__show({entry}({', '.join(how_literal(a) for a in args)})))" for args in cases]
        return "\n".join(lines) + "\n"
    if lang == "python":
        payload = json.dumps(cases)
        return (f"__cases = json.loads({payload!r})\n"
                f"for __a in __cases:\n    print(__show({entry}(*__a)))\n")
    if lang == "javascript":
        return (f"const __cases = {json.dumps(cases)};\n"
                f"for (const __a of __cases) console.log(__show({entry}(...__a)));\n")
    raise ValueError(lang)


def assemble(lang, lang_cfg, task, solution):
    adapter = (ROOT / lang_cfg["adapter"]).read_text(encoding="utf-8")
    return adapter + "\n" + solution + "\n" + driver(lang, task)


def expected_lines(task):
    import importlib.util
    spec = importlib.util.spec_from_file_location("show", ROOT / "adapters" / "show.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return [mod.show(c["expected"]) for c in task["cases"]]


def run_program(lang_cfg, program, suffix, timeout=20):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / ("prog" + suffix)
        path.write_text(program, encoding="utf-8")
        cmd = [part.replace("{file}", str(path)).replace("{repo}", str(REPO)) for part in lang_cfg["run"]]
        env = dict(os.environ, PYTHONHASHSEED="0")
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
        except subprocess.TimeoutExpired:
            return None, "timeout"
        return proc, None


# ── Style policy for measured solutions ────────────────────────────────────

COMMENT_PREFIX = {"howlang": "#", "python": "#", "javascript": "//"}


def style_problems(lang, text):
    problems = []
    if "\r" in text:
        problems.append("CR line endings")
    if not text.endswith("\n") or text.endswith("\n\n"):
        problems.append("must end with exactly one newline")
    if "\t" in text:
        problems.append("tab characters")
    prefix = COMMENT_PREFIX[lang.split("_")[0]]
    for i, line in enumerate(text.split("\n"), 1):
        if line != line.rstrip():
            problems.append(f"line {i}: trailing whitespace")
        if line.lstrip().startswith(prefix):
            problems.append(f"line {i}: comment lines are not allowed in measured solutions")
    return problems


def geomean(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else float("nan")


def median(xs):
    s = sorted(xs)
    n = len(s)
    if not n:
        return float("nan")
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
