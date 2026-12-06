"""Token-boundary diagnosis: where do a language's tokens go?

Usage: python diagnose.py [--lang howlang] [--tokenizer cl100k_base] [--tasks dev|heldout|all]

Each token is attributed to source constructs by character overlap, so a
token that straddles two constructs is split fractionally. Two views:

  lexical  every character belongs to exactly one lexical class
  idioms   recognisable multi-token Howlang idioms (overlapping spans allowed,
           so idiom totals are not additive)
"""
import argparse
import collections
import re

import lib
import tokenizers_cfg

HOW_KEYWORDS = {"var", "none", "true", "false", "and", "or", "not", "break", "continue", "catch", "how", "where", "as"}
PY_KEYWORDS = {"def", "return", "for", "in", "if", "elif", "else", "while", "not", "and", "or", "None", "True", "False",
               "import", "from", "class", "try", "except", "raise", "lambda", "is", "continue", "break", "self"}
JS_KEYWORDS = {"function", "return", "for", "of", "in", "if", "else", "while", "const", "let", "new", "null", "true",
               "false", "class", "try", "catch", "throw", "this", "constructor", "undefined", "typeof", "continue", "break"}
BUILTINS = {"list", "map", "push", "pop", "len", "keys", "values", "has_key", "del_key", "reduce", "range", "floor",
            "str", "num", "type", "sqrt", "abs", "max", "min", "print",
            # Python / JS standard names that play the same role
            "append", "set", "dict", "isinstance", "enumerate", "zip", "sum", "all", "get", "setdefault", "split",
            "length", "Set", "Map", "Math", "Object", "Array", "String", "filter", "forEach", "slice", "has", "add",
            "entries", "fromEntries", "isArray", "concat", "test", "flatMap", "delete", "extend", "items"}

LEX = re.compile(r"""
  (?P<ws>\s+)
| (?P<comment>\#[^\n]*|//[^\n]*)
| (?P<str>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)
| (?P<num>\d+(?:\.\d+)?)
| (?P<word>[A-Za-z_][A-Za-z0-9_]*)
| (?P<punct>::|!!|===|!==|==|!=|<=|>=|\+=|-=|\*=|/=|%=|//=|=>|\?\?=|\?\?|&&|\|\||\*\*|>>|[(){}\[\],.:;=<>+\-*/%!?@^&|])
""", re.X)


def lexical_classes(lang, text):
    kws = {"howlang": HOW_KEYWORDS, "python": PY_KEYWORDS, "javascript": JS_KEYWORDS}[lang]
    spans = []
    for m in LEX.finditer(text):
        kind = m.lastgroup
        val = m.group()
        if kind == "ws":
            label = "whitespace/indent"
        elif kind == "word":
            label = f"kw:{val}" if val in kws else ("builtin" if val in BUILTINS else "identifier")
        elif kind == "punct":
            label = f"punct:{val}"
        else:
            label = kind
        spans.append((m.start(), m.end(), label))
    return spans


HOW_IDIOMS = {
    "index-loop header (i=0:len(x)){": r"\(\w+=0:len\([^)]*\)\)\{",
    "element fetch x(i) by loop var": r"\b\w+\((?:i|qi)\)",
    "loop invocation }()": r"\}\(\)",
    "var keyword": r"\bvar\b",
    "empty list()/map()": r"\b(?:list|map)\(\)",
    "push(x, ...)": r"\bpush\(\w+(?:\([^)]*\))?, ",
    "lambda head (x){ ::": r"\((?:\w+(?:, )?)*\)\{ ::",
    "return ::": r"::",
    "missing-key check == none / != none": r"[!=]= none",
    "quoted map key \"k\":": r"\"\w+\":",
    "has_key(": r"\bhas_key\(",
    "floor(...) for int division": r"\bfloor\(",
    "char slice s(i:i + 1)": r"\(\w+:\w+ \+ 1\)",
    "loop-as-return :: (:){ / :: (i=": r":: \((?::|\w+=)",
}


def attribute(tok, text, spans):
    """Fractional token counts per label (by character overlap)."""
    out = collections.Counter()
    tok_spans = tok.spans(text)
    for ts, te in tok_spans:
        if te <= ts:
            continue
        for s, e, label in spans:
            ov = min(te, e) - max(ts, s)
            if ov > 0:
                out[label] += ov / (te - ts)
    return out, len(tok_spans)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="howlang")
    ap.add_argument("--tokenizer", default="cl100k_base")
    ap.add_argument("--tasks", default="dev", choices=["dev", "heldout", "all"])
    ap.add_argument("--compare", nargs="*", default=["python", "javascript"])
    a = ap.parse_args()
    m = lib.load_manifest()
    heldout = set(m["heldout"])
    tasks = [t for t in m["tasks"] if a.tasks == "all" or (t in heldout) == (a.tasks == "heldout")]
    tok = tokenizers_cfg.Tok(a.tokenizer)

    print(f"# Diagnosis: {a.lang} ({a.tokenizer}, {a.tasks} tasks: {len(tasks)})\n")
    totals = {}
    for lang in [a.lang] + a.compare:
        cfg = m["languages"][lang]
        agg, n = collections.Counter(), 0
        for t in tasks:
            text = lib.solution_path(t, cfg).read_text(encoding="utf-8")
            c, k = attribute(tok, text, lexical_classes(lang.split("_")[0], text))
            agg += c
            n += k
        totals[lang] = (agg, n)

    print("## Lexical classes (share of all tokens)\n")
    groups = lambda lbl: ("punct" if lbl.startswith("punct") else "keyword" if lbl.startswith("kw:") else lbl)
    print("| class | " + " | ".join(totals) + " |")
    print("|---|" + "---|" * len(totals))
    classes = sorted({groups(l) for agg, _ in totals.values() for l in agg})
    for cls in classes:
        cells = []
        for lang, (agg, n) in totals.items():
            v = sum(x for l, x in agg.items() if groups(l) == cls)
            cells.append(f"{v:.0f} ({100 * v / n:.0f}%)")
        print(f"| {cls} | " + " | ".join(cells) + " |")
    print("| **total** | " + " | ".join(str(n) for _, n in totals.values()) + " |")

    agg, n = totals[a.lang]
    print(f"\n## Top lexemes in {a.lang}\n")
    print("| lexeme | tokens | share |\n|---|---|---|")
    for label, v in agg.most_common(25):
        print(f"| `{label}` | {v:.1f} | {100 * v / n:.1f}% |")

    if a.lang.startswith("howlang"):
        cfg = m["languages"][a.lang]
        idiom = collections.Counter()
        occurrences = collections.Counter()
        for t in tasks:
            text = lib.solution_path(t, cfg).read_text(encoding="utf-8")
            for name, pat in HOW_IDIOMS.items():
                spans = [(mm.start(), mm.end(), name) for mm in re.finditer(pat, text)]
                occurrences[name] += len(spans)
                if spans:
                    c, _ = attribute(tok, text, spans)
                    idiom += c
        print(f"\n## Howlang idioms (overlapping; {n} tokens total)\n")
        print("| idiom | occurrences | tokens | share |\n|---|---|---|---|")
        for name, v in idiom.most_common():
            print(f"| {name} | {occurrences[name]} | {v:.1f} | {100 * v / n:.1f}% |")


if __name__ == "__main__":
    main()
