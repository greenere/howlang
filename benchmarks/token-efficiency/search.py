"""Phase 3 representation search: estimate what candidate surface-syntax
changes would save, by mechanically re-rendering the current Howlang corpus.

These candidates are NOT implemented in the interpreter. The rewritten
sources are measured only; they are not executed or round-tripped, so the
numbers are upper-bound estimates of source-token savings, not evidence that
a change is safe. Adopting any of them needs a parser change, a round-trip
check and the full verify run.

Usage: python search.py [--lang howlang]
"""
import argparse
import re

import lib
import tokenizers_cfg


def t_var_walrus(src):
    """var x = e   ->   x := e"""
    return re.sub(r"\bvar (\w+) = ", r"\1 := ", src)


def _matching_open(src, close_idx):
    depth = 0
    for i in range(close_idx, -1, -1):
        if src[i] == "}":
            depth += 1
        elif src[i] == "{":
            depth -= 1
            if depth == 0:
                return i
    return -1


def t_loop_autorun(src):
    """A loop literal in statement position runs without the trailing ()."""
    out, i = [], 0
    for m in re.finditer(r"\}\(\)", src):
        open_idx = _matching_open(src, m.start())
        header = re.search(r"\((?::|\w+=[^()]*:[^()]*|\w+(?:, \w+)? in [^{}]*)\)\^?$", src[:open_idx])
        if not header:
            continue
        line_start = src.rfind("\n", 0, header.start()) + 1
        before = src[line_start:header.start()]
        if before.strip() == "" or before.rstrip().endswith(","):
            out.append(src[i:m.start() + 1])
            i = m.end()
    out.append(src[i:])
    return "".join(out)


def t_arrow_lambda(src):
    """(x){ :: e }   ->   (x) => e   (single-line, single-return lambdas only)"""
    return re.sub(r"\((\w*(?:, \w+)*)\)\{ :: ([^{}\n]+?) \}", r"(\1) => \2", src)


def t_indent2(src):
    """4-space indentation -> 2-space."""
    return re.sub(r"(?m)^((?:    )+)", lambda m: "  " * (len(m.group(1)) // 4), src)


def t_list_brackets(src):
    """list() -> []  (empty list literal)"""
    return src.replace("list()", "[]")


CANDIDATES = {
    "var x = e  ->  x := e": t_var_walrus,
    "loops in statement position run without ()": t_loop_autorun,
    "(x){ :: e }  ->  (x) => e": t_arrow_lambda,
    "list()  ->  []": t_list_brackets,
    "2-space indentation": t_indent2,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="howlang")
    a = ap.parse_args()
    m = lib.load_manifest()
    cfg = m["languages"][a.lang]
    srcs = {t: lib.solution_path(t, cfg).read_text(encoding="utf-8") for t in m["tasks"]}
    py = {t: lib.solution_path(t, m["languages"]["python"]).read_text(encoding="utf-8") for t in m["tasks"]}
    toks = tokenizers_cfg.load_all(m["tokenizers"])
    combined = lambda s: t_list_brackets(t_arrow_lambda(t_loop_autorun(t_var_walrus(s))))
    rows = []
    for name, fn in list(CANDIDATES.items()) + [("all of the above except indentation", combined)]:
        cells = []
        for tname, tok in toks.items():
            base = sum(tok.count(s) for s in srcs.values())
            new = sum(tok.count(fn(s)) for s in srcs.values())
            pyt = sum(tok.count(s) for s in py.values())
            cells.append((base - new, 100 * (base - new) / base, new / pyt))
        rows.append((name, cells))
    names = list(toks)
    out = ["# Representation search (estimates, not implemented)", "",
           f"Corpus: current `{a.lang}` solutions, all {len(srcs)} tasks. Each cell: tokens saved "
           "(% of corpus) → resulting corpus ratio vs Python.", "",
           "| candidate | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for name, cells in rows:
        out.append(f"| {name} | " + " | ".join(f"{d} ({p:.1f}%) → {r:.3f}" for d, p, r in cells) + " |")
    text = "\n".join(out) + "\n"
    (lib.ROOT / "reports" / "search_v1.md").write_text(text)
    print(text)
    sample = srcs["bfs"]
    print("Example (bfs, all candidates):\n" + combined(sample))


if __name__ == "__main__":
    main()
