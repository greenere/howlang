# Diagnosis: howlang (cl100k_base, all tasks: 30)

## Lexical classes (share of all tokens)

| class | howlang | howlang_v0 | python | javascript |
|---|---|---|---|---|
| builtin | 58 (3%) | 78 (3%) | 50 (3%) | 83 (4%) |
| comment | 0 (0%) | 0 (0%) | 8 (0%) | 0 (0%) |
| identifier | 470 (23%) | 522 (22%) | 428 (24%) | 446 (22%) |
| keyword | 110 (5%) | 127 (5%) | 192 (11%) | 214 (10%) |
| num | 68 (3%) | 94 (4%) | 56 (3%) | 50 (2%) |
| punct | 585 (28%) | 674 (28%) | 353 (19%) | 579 (28%) |
| str | 65 (3%) | 89 (4%) | 83 (5%) | 37 (2%) |
| whitespace/indent | 713 (34%) | 792 (33%) | 642 (35%) | 642 (31%) |
| **total** | 2068 | 2376 | 1812 | 2052 |

## Top lexemes in howlang

| lexeme | tokens | share |
|---|---|---|
| `whitespace/indent` | 713.0 | 34.5% |
| `identifier` | 469.6 | 22.7% |
| `punct:)` | 130.8 | 6.3% |
| `punct:(` | 107.7 | 5.2% |
| `kw:var` | 70.8 | 3.4% |
| `num` | 68.0 | 3.3% |
| `punct:,` | 65.4 | 3.2% |
| `str` | 64.7 | 3.1% |
| `builtin` | 58.1 | 2.8% |
| `punct:=` | 57.0 | 2.8% |
| `punct:::` | 42.0 | 2.0% |
| `punct::` | 41.5 | 2.0% |
| `punct:{` | 37.4 | 1.8% |
| `punct:}` | 34.1 | 1.6% |
| `kw:none` | 18.4 | 0.9% |
| `punct:==` | 17.3 | 0.8% |
| `punct:+` | 6.5 | 0.3% |
| `punct:+=` | 6.0 | 0.3% |
| `punct:>=` | 6.0 | 0.3% |
| `kw:or` | 4.7 | 0.2% |
| `kw:continue` | 4.4 | 0.2% |
| `kw:true` | 4.0 | 0.2% |
| `punct:-` | 4.0 | 0.2% |
| `punct:!=` | 4.0 | 0.2% |
| `punct:.` | 3.6 | 0.2% |

## Howlang idioms (overlapping; 2068 tokens total)

| idiom | occurrences | tokens | share |
|---|---|---|---|
| var keyword | 83 | 70.8 | 3.4% |
| return :: | 63 | 42.0 | 2.0% |
| push(x, ...) | 13 | 40.8 | 2.0% |
| lambda head (x){ :: | 11 | 40.5 | 2.0% |
| missing-key check == none / != none | 16 | 26.7 | 1.3% |
| loop invocation }() | 30 | 19.8 | 1.0% |
| empty list()/map() | 10 | 14.7 | 0.7% |
| loop-as-return :: (:){ / :: (i= | 5 | 10.3 | 0.5% |
| element fetch x(i) by loop var | 4 | 9.2 | 0.4% |
| has_key( | 3 | 6.0 | 0.3% |
| quoted map key "k": | 2 | 5.0 | 0.2% |
| floor(...) for int division | 4 | 4.7 | 0.2% |
