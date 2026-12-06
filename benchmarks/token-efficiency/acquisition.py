"""Acquisition cost: what the Howlang spec costs a model before it writes code.

Usage: python acquisition.py [--results results/v1.json] [--label acquisition]

1. Runs every ```how block in docs/LLM_SPEC.md and checks each `# → expected`
   comment against the program's output, line by line, in order. A spec whose
   examples do not run is not counted.
2. Counts the spec's tokens with each pinned tokenizer.
3. Using the per-task costs in --results, applies the proposal's break-even
   formula ceil(D / (P - H)). This assumes the spec is supplied once, per-task
   costs stay constant, and baselines need no documentation (models already
   know Python and JavaScript). When Howlang costs more per task (H > P), it
   never breaks even.
"""
import argparse
import json
import math
import re
import subprocess
import tempfile
from pathlib import Path

import lib
import tokenizers_cfg

SPEC = lib.REPO / "docs" / "LLM_SPEC.md"
BLOCK_RE = re.compile(r"```how\n(.*?)```", re.S)
EXPECT_RE = re.compile(r"#\s*→\s?(.*)$")


def check_examples(binary):
    text = SPEC.read_text(encoding="utf-8")
    blocks = BLOCK_RE.findall(text)
    report = []
    for i, code in enumerate(blocks):
        want = [m.group(1).rstrip() for line in code.splitlines()
                if (m := EXPECT_RE.search(line))]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "example.how"
            path.write_text(code, encoding="utf-8")
            proc = subprocess.run([binary, str(path)], capture_output=True, text=True, timeout=20)
        got = proc.stdout.rstrip("\n").split("\n") if proc.stdout.strip() else []
        ok = proc.returncode == 0 and got == want
        report.append({"block": i, "ok": ok, "want": want, "got": got,
                       "stderr": proc.stderr[-400:] if not ok else ""})
    return report


def totals(rows, lang, tok):
    per_task = {r["task"]: r["tokens"] for r in rows
                if r["language"] == lang and r["tokenizer"] == tok}
    return per_task


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/v1.json")
    ap.add_argument("--label", default="acquisition")
    args = ap.parse_args()

    manifest = lib.load_manifest()
    run = manifest["languages"]["howlang"]["run"]
    binary = next(p.replace("{repo}", str(lib.REPO)) for p in run if "howlang_c" in p)

    examples = check_examples(binary)
    failed = [e for e in examples if not e["ok"]]
    for e in failed:
        print(f"spec example {e['block']} FAILED\n  want {e['want']}\n  got  {e['got']}\n  {e['stderr']}")
    if failed:
        raise SystemExit(1)
    print(f"{len(examples)} spec examples pass")

    results = json.loads((lib.ROOT / args.results).read_text(encoding="utf-8"))
    rows = results["rows"]
    spec_text = SPEC.read_text(encoding="utf-8")

    out = {"spec": str(SPEC.relative_to(lib.REPO)), "spec_characters": len(spec_text),
           "spec_bytes": len(spec_text.encode("utf-8")), "examples": len(examples),
           "results": args.results, "tokenizers": {}}
    for tok_name in results["tokenizers"]:
        tok = tokenizers_cfg.Tok(tok_name)
        d = tok.count(spec_text)
        how = totals(rows, "howlang", tok_name)
        entry = {"spec_tokens": d, "mean_howlang_task": None, "baselines": {}}
        entry["mean_howlang_task"] = sum(how.values()) / len(how)
        for base in ("python", "javascript"):
            ref = totals(rows, base, tok_name)
            tasks = sorted(set(how) & set(ref))
            h = sum(how[t] for t in tasks)
            p = sum(ref[t] for t in tasks)
            saving = (p - h) / len(tasks)
            entry["baselines"][base] = {
                "tasks": len(tasks), "howlang_tokens": h, "baseline_tokens": p,
                "mean_saving_per_task": saving,
                "break_even_tasks": math.ceil(d / saving) if saving > 0 else None,
            }
        out["tokenizers"][tok_name] = entry
        del tok

    (lib.ROOT / "results" / f"{args.label}.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    (lib.ROOT / "reports" / f"{args.label}.md").write_text(render(out), encoding="utf-8")
    print(render(out))


def render(out):
    lines = [
        "# Acquisition cost",
        "",
        f"Spec: `{out['spec']}`, {out['spec_characters']} characters. All {out['examples']} "
        "example programs in it run and print what the spec says they print.",
        f"Per-task costs come from `{out['results']}`, which covers 30 tasks.",
        "",
        "Break-even is `ceil(D / (P - H))`. Here `D` is the spec's tokens, and `P - H` is the mean "
        "per-task saving against the baseline. Python and JavaScript are assumed to need no "
        "documentation. A negative saving means Howlang costs more per task, so the spec is never "
        "paid back.",
        "",
        "| Tokenizer | Spec tokens | Mean Howlang task | Spec ÷ mean task | Saving vs Python per task "
        "| Break-even vs Python | Saving vs JS per task | Break-even vs JS |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, e in out["tokenizers"].items():
        py, js = e["baselines"]["python"], e["baselines"]["javascript"]
        be = lambda b: f"{b['break_even_tasks']} tasks" if b["break_even_tasks"] else "never"
        lines.append(
            f"| {name} | {e['spec_tokens']} | {e['mean_howlang_task']:.1f} "
            f"| {e['spec_tokens'] / e['mean_howlang_task']:.0f}× "
            f"| {py['mean_saving_per_task']:+.1f} | {be(py)} "
            f"| {js['mean_saving_per_task']:+.1f} | {be(js)} |")
    lines += [
        "",
        "This only counts the tokens of finished source code. The cost of failed generations "
        "and retries is not counted, because no model has been run yet; that is the agent "
        "benchmark (Phase 5). The spec might reduce failures, or it might not be enough for a "
        "model to write correct Howlang. Both are untested.",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    main()
