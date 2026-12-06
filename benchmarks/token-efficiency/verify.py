"""Run every implementation against its task fixtures.

Usage: python verify.py [--lang L ...] [--task T ...] [--json results/verify.json]

An implementation is *qualified* (eligible for measurement) only if it passes
every fixture case and the measured-solution style policy.
"""
import argparse
import json
import sys

import lib

SUFFIX = {"howlang": ".how", "python": ".py", "javascript": ".js"}


def verify_one(task, lang, lang_cfg):
    path = lib.solution_path(task["id"], lang_cfg)
    if not path.exists():
        return {"status": "missing"}
    solution = path.read_text(encoding="utf-8")
    style = lib.style_problems(lang, solution)
    program = lib.assemble(lang, lang_cfg, task, solution)
    proc, err = lib.run_program(lang_cfg, program, SUFFIX[lang.split("_")[0]])
    if err:
        return {"status": "fail", "detail": err}
    got = proc.stdout.rstrip("\n").split("\n") if proc.stdout.strip() else []
    want = lib.expected_lines(task)
    mismatches = []
    for i, w in enumerate(want):
        g = got[i] if i < len(got) else "<no output>"
        if g != w:
            mismatches.append({"case": i, "want": w, "got": g})
    if proc.returncode != 0 or len(got) != len(want) or mismatches:
        return {"status": "fail", "returncode": proc.returncode, "mismatches": mismatches[:5],
                "stderr": proc.stderr[-800:]}
    if style:
        return {"status": "style", "problems": style}
    return {"status": "pass", "cases": len(want)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", nargs="*")
    ap.add_argument("--task", nargs="*")
    ap.add_argument("--json")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    manifest = lib.load_manifest()
    langs = a.lang or list(manifest["languages"])
    tasks = a.task or manifest["tasks"]
    results = {}
    failed = 0
    for tid in tasks:
        task = lib.load_task(tid)
        results[tid] = {}
        cells = []
        for lang in langs:
            r = verify_one(task, lang, manifest["languages"][lang])
            results[tid][lang] = r
            cells.append(f"{lang}={r['status']}")
            if r["status"] in ("fail", "style"):
                failed += 1
                if a.verbose or True:
                    detail = {k: v for k, v in r.items() if k != "status"}
                    print(f"  ! {tid}/{lang}: {json.dumps(detail)[:1200]}", file=sys.stderr)
        print(f"{tid:20s} " + "  ".join(cells))
    if a.json:
        out = lib.ROOT / a.json
        out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    total = sum(1 for t in results.values() for r in t.values() if r["status"] == "pass")
    print(f"\n{total} qualified implementations, {failed} failing")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
