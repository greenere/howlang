# Diagnosis: howlang (cl100k_base, dev tasks: 20)

## Lexical classes (share of all tokens)

| class | howlang | python | javascript |
|---|---|---|---|
| builtin | 42 (3%) | 27 (2%) | 47 (3%) |
| comment | 0 (0%) | 3 (0%) | 0 (0%) |
| identifier | 333 (22%) | 280 (24%) | 293 (21%) |
| keyword | 82 (5%) | 128 (11%) | 157 (11%) |
| num | 64 (4%) | 42 (4%) | 32 (2%) |
| punct | 431 (29%) | 229 (20%) | 387 (28%) |
| str | 44 (3%) | 31 (3%) | 21 (1%) |
| whitespace/indent | 508 (34%) | 421 (36%) | 449 (32%) |
| **total** | 1504 | 1161 | 1387 |

## Top lexemes in howlang

| lexeme | tokens | share |
|---|---|---|
| `whitespace/indent` | 508.3 | 33.8% |
| `identifier` | 332.6 | 22.1% |
| `punct:)` | 99.9 | 6.6% |
| `punct:(` | 87.2 | 5.8% |
| `num` | 64.0 | 4.3% |
| `punct:=` | 57.0 | 3.8% |
| `kw:var` | 53.2 | 3.5% |
| `str` | 44.2 | 2.9% |
| `builtin` | 42.0 | 2.8% |
| `punct:,` | 36.5 | 2.4% |
| `punct:::` | 31.3 | 2.1% |
| `punct::` | 24.6 | 1.6% |
| `punct:{` | 23.7 | 1.6% |
| `punct:}` | 22.6 | 1.5% |
| `kw:none` | 14.4 | 1.0% |
| `punct:==` | 14.0 | 0.9% |
| `punct:+` | 5.0 | 0.3% |
| `kw:or` | 4.0 | 0.3% |
| `punct:>=` | 4.0 | 0.3% |
| `punct:+=` | 3.3 | 0.2% |
| `kw:true` | 3.2 | 0.2% |
| `punct:%` | 2.5 | 0.2% |
| `punct:-` | 2.5 | 0.2% |
| `kw:and` | 2.2 | 0.1% |
| `punct:.` | 2.1 | 0.1% |

## Howlang idioms (overlapping; 1504 tokens total)

| idiom | occurrences | tokens | share |
|---|---|---|---|
| index-loop header (i=0:len(x)){ | 10 | 67.2 | 4.5% |
| element fetch x(i) by loop var | 25 | 60.1 | 4.0% |
| var keyword | 63 | 53.2 | 3.5% |
| lambda head (x){ :: | 9 | 33.5 | 2.2% |
| return :: | 47 | 31.3 | 2.1% |
| missing-key check == none / != none | 12 | 20.0 | 1.3% |
| push(x, ...) | 5 | 16.5 | 1.1% |
| loop-as-return :: (:){ / :: (i= | 6 | 14.0 | 0.9% |
| loop invocation }() | 20 | 13.8 | 0.9% |
| char slice s(i:i + 1) | 2 | 11.0 | 0.7% |
| quoted map key "k": | 4 | 9.8 | 0.7% |
| empty list()/map() | 5 | 7.3 | 0.5% |
| floor(...) for int division | 2 | 2.5 | 0.2% |
| has_key( | 1 | 2.2 | 0.1% |
