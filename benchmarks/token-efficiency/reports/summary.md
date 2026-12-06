# Summary: making Howlang cheaper for LLMs to write

December 2026. This covers Phases 0–4 of
[proposals/TOKEN_EFFICIENCY.md](../../../proposals/TOKEN_EFFICIENCY.md), on the
30-task corpus described in the [README](../README.md). Numbers are
`cl100k_base` unless a tokenizer is named; all four tokenizers are in
[v1.md](v1.md).

## Results

The language changes cut Howlang's tokens by 13%. Howlang is now level with
JavaScript, but it still costs 10–14% more than Python, and the spec costs
more than it saves.

| Ratio (lower is better) | cl100k | o200k | DeepSeek | Mistral |
|---|---:|---:|---:|---:|
| Howlang before (v0) ÷ Python | 1.311 | 1.316 | 1.286 | 1.288 |
| Howlang now ÷ Python | **1.141** | 1.136 | 1.101 | 1.102 |
| Howlang now ÷ JavaScript | **1.008** | 1.006 | 0.956 | 0.968 |
| Howlang now ÷ Howlang before | **0.870** | 0.863 | 0.856 | 0.855 |

- **Against v0**, 18 tasks got shorter, none got longer and 12 were unchanged.
  The pattern holds on all four tokenizers.
- **The savings generalize.** On the ten held-out tasks, which played no part in
  choosing features, Howlang ÷ Python fell from 1.339 to 1.127 (dev: 1.295 to
  1.149). Against JavaScript it fell from 1.311 to 1.104.
- **The gains are largest where loops were.** Collections went from 1.831 to
  1.246 against Python, and structured data from 1.419 to 1.241.
- **The proposal's target is not met.** It aims for 20% fewer tokens than
  Python; Howlang is at 14% more.

## What changed in the language

Savings are tokens saved in the tasks that use each feature, from
[attribution_v1.md](attribution_v1.md). Tasks that use several features count
toward each, so the rows overlap and do not add up.

| Feature | Example | Tasks | Tokens saved |
|---|---|---:|---:|
| For-each loops, optional index or key, optional `^` for parallel | `(k, v in m){ ... }()` | 15 | 255 |
| Computed map keys | `{(start): true}` | 2 | 65 |
| Bare map keys are strings | `{name: "a"}` | 3 | 63 |
| `split`, `join` | `split(text)` | 1 | 49 |
| Runtime errors can be caught | `a / b catch (e){ :: none }` | 1 | 26 |
| `filter` | `filter(xs, (x){ :: x > 0 })` | 1 | 19 |
| String indexing | `w(0)` | 2 | 16 |
| `{}` and other expressions as class fields | `[]{ items: {} }` | 1 | 11 |
| Negative indexes and slice bounds | `xs(-1)`, `s(-3:)` | 1 | 10 |

`sort` and `bool` were also added. `bool` was documented but did not exist,
and `sort` is needed by any spec that claims a usable standard library. No
corpus task uses them, so they save nothing here.

All 30 v0 programs still pass unchanged, so existing code keeps working.

## Where the remaining gap is

Howlang's 2,068 tokens against Python's 1,812 break down by lexical class
([diagnosis_v1_all.md](diagnosis_v1_all.md)):

| Class | Howlang − Python |
|---|---:|
| Punctuation | +232 |
| Whitespace and indentation | +71 |
| Identifiers | +42 |
| Numbers, builtins | +20 |
| Keywords | −82 |
| Strings, comments | −26 |

The gap is punctuation. The extra tokens are mostly the parentheses of
call-style indexing and of loop calls, `,` separators, `=` from `var x =`,
and `:`/`::` branch markers. Howlang already uses fewer keyword tokens than
Python.

## Acquisition cost

The compact spec, [docs/LLM_SPEC.md](../../../docs/LLM_SPEC.md), is 2,210
tokens (2,217 to 2,644 across tokenizers), about 32 average Howlang programs.
Its five example programs run, and a checker confirms their output.

Break-even never arrives against Python, because Howlang is more expensive per
task. Against JavaScript there is no break-even on the OpenAI tokenizers. On
DeepSeek it comes after 684 tasks and on Mistral after 923
([acquisition.md](acquisition.md)). This counts finished code only. The spec
could still pay for itself if it reduced failed attempts, but that needs the
agent benchmark.

## Open decisions

**1. Further syntax changes.** These are estimated by rewriting the source
text, not implemented ([search_v1.md](search_v1.md)):

| Candidate | cl100k | DeepSeek | Mistral |
|---|---:|---:|---:|
| `var x = e` → `x := e` | 3.8% | −0.1% | 3.3% |
| `list()` → `[]` | 0.5% | 0.4% | 0.4% |
| Loops in statement position run without `()` | 0% | 0.9% | 0.9% |
| `(x){ :: e }` → `(x) => e` | 0.2% | 0.2% | 0.2% |
| All four together | 4.5% → 1.090 vs Python | 1.3% | 4.8% → 1.050 |

Even all four together leave Howlang above Python, and `:=` gains nothing on
DeepSeek. By the proposal's rule, a change that helps only some tokenizer
families must be labelled tokenizer-specific.

My recommendation is to hold off on these syntax changes. Each one also adds
spec tokens and another form for a model to learn. Two kinds of work look more
promising:

- **Phase 4 primitives** that replace whole loops rather than shortening their
  punctuation.
- **The Phase 5 agent benchmark**, which would show whether a model can write
  Howlang from the spec at all.

`list()` → `[]` is the exception worth considering for correctness, not tokens.
`{}` meaning an empty map is the spec's first listed mistake.

**2. Running the agent benchmark.** This needs model API access and spend. The
spec and the frozen held-out tasks are ready for it.

**3. The meta-interpreter.** `samples/how_interpreter/how_meta.how` does not
finish even a 7-line program and grows to several GB. This was already the case
before this work, at commit `45e22e0`, and it was not fixed here. It also does
not understand the new syntax. The options are to repair it or to retire it.

## Bugs found and fixed along the way

| Bug in the original interpreter | Now |
|---|---|
| A slice with a negative start, `xs(-2:)`, crashed the interpreter (segfault) | Python-style bounds: negatives count from the end, then clamp |
| A range loop `(i = 0:n)` overwrote an outer `i` | The loop variable is local to the loop |
| A class field initialized as `{}` became `none` | Any expression works as a field value |
| Numbers printed with 6 significant digits: `1234567.5` → `1.23457e+06`, `0.1 + 0.2` → `0.3` | Whole numbers print in full, and others print in the shortest form that reads back exactly |
| Runtime errors (division by zero, bad index, builtin misuse) ignored `catch` and ended the program, including from parallel worker threads | Catchable; the handler gets the message |
| `x % 0` returned `nan`, while `/`, `/=` and `%=` raised an error | Raises `modulo by zero` |
| The readme documented `bool()`, which did not exist, and said out-of-range list reads return `none`, when they raise | `bool` added; readme corrected |

## Verification

- All 17 test suites pass. Three of them are new, adding 104 tests:
  `test_foreach` (21), `test_collections` (59) and `test_catch_runtime` (24).
- A build with AddressSanitizer and UndefinedBehaviorSanitizer reports nothing
  on all 17 suites, nor on all 60 Howlang benchmark programs (current and v0).
- All 120 benchmark implementations pass their fixtures.

## Known limitations

- When a builtin raises an error that is then caught, a small temporary C
  buffer can leak (for example, `sort`'s index arrays). Howlang values are
  reclaimed by the garbage collector. Fixing this would mean a cleanup hook for
  every builtin.
- For-each, `len` and indexing treat strings as bytes, but `map()` walks
  strings by code point.
- A non-string value thrown inside a parallel loop reaches `catch` as its
  string form.
- The README's own [limitations](../README.md#limitations) apply: one author,
  a held-out split that is not blind, a small corpus, and no model runs.
