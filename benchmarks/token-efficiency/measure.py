"""Measure source-token cost of every qualified implementation.

Usage:
  python measure.py --label baseline [--langs howlang python javascript]

Writes results/<label>.json (raw rows + aggregates + provenance) and
reports/<label>.md. Only implementations that pass verify.py are measured;
everything else is listed as a coverage gap, never counted as zero.
"""
import argparse
import datetime
import json
import platform
import subprocess

import lib
import tokenizers_cfg
import verify


def git_commit():
    try:
        rev = subprocess.run(["git", "-C", str(lib.REPO), "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(lib.REPO), "status", "--porcelain"],
                               capture_output=True, text=True).stdout.strip()
        return rev + ("+dirty" if dirty else "")
    except OSError:
        return "unknown"


def tool_version(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
    except OSError:
        return "unavailable"


def paired(rows, lang, base, tok, task_filter=None):
    by = {(r["task"], r["language"]): r["tokens"] for r in rows if r["tokenizer"] == tok}
    pairs = []
    for (task, language), n in by.items():
        if language != lang or (task, base) not in by:
            continue
        if task_filter and not task_filter(task):
            continue
        pairs.append((task, n, by[(task, base)]))
    if not pairs:
        return None
    ratios = [n / b for _, n, b in pairs]
    return {
        "tasks": len(pairs),
        "tokens": sum(n for _, n, _ in pairs),
        "baseline_tokens": sum(b for _, _, b in pairs),
        "corpus_ratio": sum(n for _, n, _ in pairs) / sum(b for _, _, b in pairs),
        "median_ratio": lib.median(ratios),
        "geomean_ratio": lib.geomean(ratios),
        "wins": sum(1 for r in ratios if r < 1),
        "losses": sum(1 for r in ratios if r > 1),
        "worst": max(pairs, key=lambda p: p[1] / p[2])[0],
        "worst_ratio": max(ratios),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="latest")
    ap.add_argument("--langs", nargs="*")
    a = ap.parse_args()
    manifest = lib.load_manifest()
    langs = a.langs or list(manifest["languages"])
    toks = tokenizers_cfg.load_all(manifest["tokenizers"])
    family_of = {t: f for f, ts in manifest["families"].items() for t in ts}
    heldout = set(manifest["heldout"])

    rows, gaps = [], []
    for tid in manifest["tasks"]:
        task = lib.load_task(tid)
        for lang in langs:
            cfg = manifest["languages"][lang]
            status = verify.verify_one(task, lang, cfg)
            if status["status"] != "pass":
                gaps.append({"task": tid, "language": lang, "status": status["status"]})
                continue
            text = lib.solution_path(tid, cfg).read_text(encoding="utf-8")
            for tname, tok in toks.items():
                rows.append({
                    "task": tid, "family": family_of[tid], "split": "heldout" if tid in heldout else "dev",
                    "language": lang, "tokenizer": tname, "tokens": tok.count(text),
                    "characters": len(text), "bytes": len(text.encode("utf-8")),
                    "lines": text.count("\n"),
                })

    comparisons = {}
    baselines = [b for b in ("python", "javascript", "howlang_v0") if b in langs]
    for lang in langs:
        for base in baselines:
            if lang == base:
                continue
            for tname in toks:
                key = f"{lang}/{base}/{tname}"
                comparisons[key] = {
                    "all": paired(rows, lang, base, tname),
                    "dev": paired(rows, lang, base, tname, lambda t: t not in heldout),
                    "heldout": paired(rows, lang, base, tname, lambda t: t in heldout),
                    "families": {f: paired(rows, lang, base, tname, lambda t, f=f: family_of[t] == f)
                                 for f in manifest["families"]},
                }

    result = {
        "label": a.label,
        "date": datetime.date.today().isoformat(),
        "provenance": {
            "commit": git_commit(),
            "python": platform.python_version(),
            "node": tool_version(["node", "--version"]),
            **tokenizers_cfg.versions(),
        },
        "languages": langs, "tokenizers": manifest["tokenizers"],
        "rows": rows, "gaps": gaps, "comparisons": comparisons,
    }
    (lib.ROOT / "results" / f"{a.label}.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    report = render_report(result, manifest)
    (lib.ROOT / "reports" / f"{a.label}.md").write_text(report, encoding="utf-8")
    print(report)


def fmt(x):
    return f"{x:.3f}"


def render_report(res, manifest):
    langs, toks = res["languages"], res["tokenizers"]
    out = [f"# Token-efficiency report: `{res['label']}`", "",
           f"Date {res['date']} · commit `{res['provenance']['commit']}` · "
           + ", ".join(f"{k} {v}" for k, v in res["provenance"].items() if k not in ("commit", "hf_revisions")), "",
           "Ratios are Howlang tokens ÷ baseline tokens (lower is better; 0.80 = 20% fewer tokens). "
           "Only implementations that pass every fixture are measured.", ""]
    out += ["## Summary", "", "| comparison | tokenizer | tasks | corpus ratio | median | geomean | wins/losses | worst task |",
            "|---|---|---|---|---|---|---|---|"]
    for key, comp in res["comparisons"].items():
        lang, base, tok = key.split("/", 2)
        if lang in ("python", "javascript") or (lang == "howlang_v0" and base == "howlang_v0"):
            continue
        c = comp["all"]
        if c:
            out.append(f"| {lang} vs {base} | {tok} | {c['tasks']} | {fmt(c['corpus_ratio'])} | {fmt(c['median_ratio'])} | "
                       f"{fmt(c['geomean_ratio'])} | {c['wins']}/{c['losses']} | {c['worst']} ({fmt(c['worst_ratio'])}) |")
    primary = toks[0]
    for lang in langs:
        if lang in ("python", "javascript"):
            continue
        out += ["", f"## `{lang}` by split and family ({primary})", "",
                "| slice | vs python (corpus / median) | vs javascript (corpus / median) |", "|---|---|---|"]
        for slice_name in ["dev", "heldout"] + list(manifest["families"]):
            cells = []
            for base in ("python", "javascript"):
                comp = res["comparisons"].get(f"{lang}/{base}/{primary}")
                c = None
                if comp:
                    c = comp[slice_name] if slice_name in ("dev", "heldout") else comp["families"][slice_name]
                cells.append(f"{fmt(c['corpus_ratio'])} / {fmt(c['median_ratio'])}" if c else "n/a")
            out.append(f"| {slice_name} | " + " | ".join(cells) + " |")
    out += ["", f"## Per-task tokens ({primary})", "",
            "| task | split | " + " | ".join(langs) + " | " + " | ".join(f"{l}/py" for l in langs if l != "python") + " |",
            "|---|---|" + "---|" * (len(langs) * 2 - 1)]
    by = {(r["task"], r["language"]): r["tokens"] for r in res["rows"] if r["tokenizer"] == primary}
    split = {r["task"]: r["split"] for r in res["rows"]}
    for tid in manifest["tasks"]:
        cells = [str(by.get((tid, l), "—")) for l in langs]
        ratios = []
        for l in langs:
            if l == "python":
                continue
            n, p = by.get((tid, l)), by.get((tid, "python"))
            ratios.append(fmt(n / p) if n and p else "—")
        out.append(f"| {tid} | {split.get(tid, '?')} | " + " | ".join(cells) + " | " + " | ".join(ratios) + " |")
    if res["gaps"]:
        out += ["", "## Coverage gaps (not measured)", ""]
        out += [f"- {g['task']} / {g['language']}: {g['status']}" for g in res["gaps"]]
    else:
        out += ["", "## Coverage gaps", "", "None: every implementation passed verification."]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
