"""Attribute Howlang v0 -> v1 token savings to the language features each
rewritten task uses (feature_usage.json). Tasks using several features count
toward each, so per-feature totals overlap; the 'sole' column counts only tasks
where that feature was the single change.

Usage: python attribute.py [--label v1]
"""
import argparse
import collections
import json

import lib


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="v1")
    a = ap.parse_args()
    res = json.loads((lib.ROOT / "results" / f"{a.label}.json").read_text())
    usage = json.loads((lib.ROOT / "feature_usage.json").read_text())
    lines = [f"# Savings attribution ({a.label})", ""]
    for tok in res["tokenizers"]:
        by = {(x["task"], x["language"]): x["tokens"] for x in res["rows"] if x["tokenizer"] == tok}
        v0 = sum(v for (t, l), v in by.items() if l == "howlang_v0")
        saved = {t: by[(t, "howlang_v0")] - by[(t, "howlang")] for t in usage}
        agg = collections.defaultdict(lambda: [0, 0])
        sole = collections.Counter()
        for t, feats in usage.items():
            for f in feats:
                agg[f][0] += 1
                agg[f][1] += saved[t]
            if len(feats) == 1:
                sole[feats[0]] += saved[t]
        lines += [f"## {tok}", "", f"v0 corpus {v0} tokens; v1 saves {sum(saved.values())} "
                  f"({100 * sum(saved.values()) / v0:.1f}%).", "",
                  "| feature | tasks | tokens saved in those tasks | saved where sole change |", "|---|---|---|---|"]
        for f, (n, d) in sorted(agg.items(), key=lambda kv: -kv[1][1]):
            lines.append(f"| {f} | {n} | {d} | {sole.get(f, '—')} |")
        lines.append("")
    out = "\n".join(lines)
    (lib.ROOT / "reports" / f"attribution_{a.label}.md").write_text(out + "\n")
    print(out)


if __name__ == "__main__":
    main()
