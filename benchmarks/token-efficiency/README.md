# Howlang token-efficiency benchmark

This benchmark measures how many LLM tokens a correct Howlang program costs
compared with Python and JavaScript programs that do the same job. It follows
[proposals/TOKEN_EFFICIENCY.md](../../proposals/TOKEN_EFFICIENCY.md). The
findings are in [reports/summary.md](reports/summary.md).

The benchmark counts the tokens of finished, passing source code, plus the
tokens of the spec a model would need to learn the language. It does not yet
measure what a model generates: no model has been run against these tasks.

## What is measured

- **Expression cost**: tokens in a solution that passes every fixture. Every
  ratio in the reports is Howlang tokens ÷ baseline tokens, so 0.80 means 20%
  fewer tokens. Each comparison reports the ratio of corpus totals, the median
  of per-task ratios, and their geometric mean.
- **Acquisition cost**: tokens in [docs/LLM_SPEC.md](../../docs/LLM_SPEC.md),
  with the proposal's break-even estimate `ceil(D / (P - H))`.

## Corpus

There are 30 tasks in six families of five: arithmetic, control flow,
collections, algorithms, structured data and composition. Each task directory
in `tasks/` holds:

| File | Contents |
|---|---|
| `task.json` | Entry point, a one-line spec, rules (such as "no library gcd"), fixture cases with expected values, family and split |
| `python.py`, `javascript.js` | Baselines |
| `howlang_v0.how` | Howlang as it was before this work. Frozen; kept to measure the language changes |
| `howlang.how` | Howlang using the current language |

Twenty tasks form the `dev` split and ten the `heldout` split: int_power,
mat_mul, evens, word_freq, merge_sort, dfs, join_orders, flatten,
validate_config and moving_average. Which language features to build was
decided by looking only at the `dev` diagnosis
([reports/diagnosis_baseline_dev.md](reports/diagnosis_baseline_dev.md)).

## Rules for solutions

- A solution is measured only if it passes every fixture case. `verify.py`
  checks this, and `measure.py` runs it first.
- Only the solution file is counted. The test driver and the printing adapter
  (`adapters/show.*`) are generated and run, but not counted.
- No comments. LF line endings, no tabs, no trailing whitespace, and exactly
  one trailing newline. `lib.style_problems` enforces all of this.
- Python is formatted with black 24.10.0 and JavaScript with prettier 3.3.3;
  both pass `--check`. Howlang has no formatter, so its solutions use 4-space
  indentation in the style of the repository's own samples.
- All languages use the same algorithm and the same restrictions, as stated in
  each task's `rules`. Solutions use normal standard-library calls, not
  minified code.

## Tokenizers

| Tokenizer | Source |
|---|---|
| `cl100k_base`, `o200k_base` | tiktoken 0.14.0 |
| `deepseek-ai/deepseek-coder-6.7b-instruct` | HF tokenizers 0.21.0, revision `e5d64addd26a6a1db0f9b863abf6ee3141936807` |
| `mistralai/Mistral-7B-Instruct-v0.3` | HF tokenizers 0.21.0, revision `c170c708c41dac9275d15a8fff4eca08d52bab71` |

Qwen2.5's tokenizer was tried and dropped, because it gave exactly the same
counts as `cl100k_base` on every file and so added no information.

## Running it

From this directory, after building the interpreter (`cmake -S howlang_c -B
howlang_c/build && cmake --build howlang_c/build` from the repository root):

```bash
python3 -m venv venv && venv/bin/pip install -r requirements.txt
# Python 3 and Node.js must be on PATH to run the baselines.

venv/bin/python verify.py                    # pass/fail for every implementation
venv/bin/python measure.py --label v1        # results/v1.json and reports/v1.md
venv/bin/python diagnose.py --tasks all      # where the tokens go, by lexical class
venv/bin/python attribute.py --label v1      # savings per language feature (feature_usage.json)
venv/bin/python search.py                    # estimated savings of candidate syntax
venv/bin/python acquisition.py               # checks the spec's examples, then its cost
```

The two HF tokenizers are downloaded on first use. Set `HF_HOME` to choose
where they are cached.

## Reports

| Report | Contents |
|---|---|
| [summary.md](reports/summary.md) | Findings and open decisions |
| [baseline.md](reports/baseline.md) | Howlang before any change (v0) vs Python and JavaScript |
| [v1.md](reports/v1.md) | Current Howlang vs Python, JavaScript and v0, per task, family and split |
| [diagnosis_baseline_dev.md](reports/diagnosis_baseline_dev.md) | Where v0 spent tokens on the dev split; used to choose features |
| [diagnosis_v1_all.md](reports/diagnosis_v1_all.md) | The same for current Howlang on all tasks |
| [attribution_v1.md](reports/attribution_v1.md) | Tokens saved per language feature |
| [search_v1.md](reports/search_v1.md) | Estimated effect of syntax changes that have **not** been made |
| [acquisition.md](reports/acquisition.md) | Spec size and break-even |

The `results/` directory holds the same data as JSON. Each file records the
commit, tool versions and tokenizer revisions.

## Limitations

- **One author.** Every implementation in every language was written by the
  same author (Claude, in one session), and there is one implementation per
  task and language. A different author or style could move the ratios. The
  proposal asks for several independent implementations per task; they do not
  exist yet.
- **The held-out split is not blind.** The held-out tasks and their fixtures
  were fixed before the language changes, and feature choices used only `dev`
  data. But the held-out Howlang solutions were written by the person who
  designed the features, after designing them. The split shows whether the
  features generalize to tasks they were not chosen for. It does not show
  whether an unfamiliar author, or a model, would use them.
- **The corpus is small.** Thirty short tasks, with a mean of about 69
  `cl100k_base` tokens for a Howlang solution.
- **No model has been run.** There are no generation, retry or maintenance
  measurements, and nothing shows that a model can write correct Howlang from
  the spec.
- **The search results are estimates.** `search.py` rewrites the source text
  for each candidate syntax and recounts. The candidates have not been
  implemented or checked by the interpreter.
