# Acquisition cost

Spec: `docs/LLM_SPEC.md`, 6631 characters. All 5 example programs in it run and print what the spec says they print.
Per-task costs come from `results/v1.json`, which covers 30 tasks.

Break-even is `ceil(D / (P - H))`. Here `D` is the spec's tokens, and `P - H` is the mean per-task saving against the baseline. Python and JavaScript are assumed to need no documentation. A negative saving means Howlang costs more per task, so the spec is never paid back.

| Tokenizer | Spec tokens | Mean Howlang task | Spec ÷ mean task | Saving vs Python per task | Break-even vs Python | Saving vs JS per task | Break-even vs JS |
|---|---:|---:|---:|---:|---:|---:|---:|
| cl100k_base | 2210 | 68.9 | 32× | -8.5 | never | -0.5 | never |
| o200k_base | 2217 | 68.9 | 32× | -8.2 | never | -0.4 | never |
| hf:deepseek-ai/deepseek-coder-6.7b-instruct | 2644 | 84.1 | 31× | -7.7 | never | +3.9 | 684 tasks |
| hf:mistralai/Mistral-7B-Instruct-v0.3 | 2552 | 84.2 | 30× | -7.8 | never | +2.8 | 923 tasks |

This only counts the tokens of finished source code. The cost of failed generations and retries is not counted, because no model has been run yet; that is the agent benchmark (Phase 5). The spec might reduce failures, or it might not be enough for a model to write correct Howlang. Both are untested.
