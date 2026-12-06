# Token-efficiency report: `baseline`

Date 2026-12-06 · commit `45e22e0+dirty` · python 3.14.3, node v20.19.1, tiktoken 0.14.0, tokenizers 0.21.0

Ratios are Howlang tokens ÷ baseline tokens (lower is better; 0.80 = 20% fewer tokens). Only implementations that pass every fixture are measured.

## Summary

| comparison | tokenizer | tasks | corpus ratio | median | geomean | wins/losses | worst task |
|---|---|---|---|---|---|---|---|
| howlang vs python | cl100k_base | 30 | 1.311 | 1.277 | 1.320 | 3/26 | word_freq (2.694) |
| howlang vs python | o200k_base | 30 | 1.316 | 1.275 | 1.328 | 3/26 | word_freq (2.722) |
| howlang vs python | hf:deepseek-ai/deepseek-coder-6.7b-instruct | 30 | 1.286 | 1.227 | 1.306 | 5/25 | word_freq (2.533) |
| howlang vs python | hf:mistralai/Mistral-7B-Instruct-v0.3 | 30 | 1.288 | 1.260 | 1.310 | 5/25 | word_freq (2.556) |
| howlang vs javascript | cl100k_base | 30 | 1.158 | 1.165 | 1.126 | 12/18 | word_freq (2.109) |
| howlang vs javascript | o200k_base | 30 | 1.165 | 1.164 | 1.132 | 11/18 | word_freq (2.130) |
| howlang vs javascript | hf:deepseek-ai/deepseek-coder-6.7b-instruct | 30 | 1.116 | 1.118 | 1.083 | 12/17 | word_freq (2.000) |
| howlang vs javascript | hf:mistralai/Mistral-7B-Instruct-v0.3 | 30 | 1.132 | 1.127 | 1.101 | 12/16 | word_freq (1.983) |

## `howlang` by split and family (cl100k_base)

| slice | vs python (corpus / median) | vs javascript (corpus / median) |
|---|---|---|
| dev | 1.295 / 1.277 | 1.084 / 1.000 |
| heldout | 1.339 / 1.283 | 1.311 / 1.308 |
| arithmetic | 1.163 / 1.160 | 0.900 / 0.889 |
| control_flow | 1.274 / 1.229 | 1.074 / 0.977 |
| collections | 1.831 / 1.935 | 1.619 / 1.622 |
| algorithms | 1.390 / 1.446 | 1.201 / 1.194 |
| structured_data | 1.419 / 1.386 | 1.326 / 1.317 |
| composition | 1.149 / 1.137 | 1.085 / 0.972 |

## Per-task tokens (cl100k_base)

| task | split | howlang | python | javascript | howlang/py | javascript/py |
|---|---|---|---|---|---|---|
| factorial | dev | 32 | 32 | 36 | 1.000 | 1.125 |
| fibonacci | dev | 47 | 37 | 52 | 1.270 | 1.405 |
| gcd | dev | 26 | 25 | 30 | 1.040 | 1.200 |
| is_prime | dev | 44 | 34 | 51 | 1.294 | 1.500 |
| int_power | heldout | 58 | 50 | 61 | 1.160 | 1.220 |
| range_squares | dev | 27 | 22 | 39 | 1.227 | 1.773 |
| fizzbuzz | dev | 67 | 84 | 92 | 0.798 | 1.095 |
| mat_mul | heldout | 65 | 36 | 52 | 1.806 | 1.444 |
| first_duplicate | dev | 43 | 35 | 44 | 1.229 | 1.257 |
| tokenize | dev | 189 | 130 | 137 | 1.454 | 1.054 |
| word_lengths | dev | 14 | 16 | 18 | 0.875 | 1.125 |
| evens | heldout | 43 | 22 | 23 | 1.955 | 1.045 |
| product | dev | 24 | 25 | 23 | 0.960 | 0.920 |
| word_freq | heldout | 97 | 36 | 46 | 2.694 | 1.278 |
| group_by_initial | dev | 60 | 31 | 37 | 1.935 | 1.194 |
| binary_search | dev | 93 | 84 | 91 | 1.107 | 1.083 |
| merge_sort | heldout | 137 | 116 | 116 | 1.181 | 1.000 |
| bfs | dev | 103 | 52 | 70 | 1.981 | 1.346 |
| dfs | heldout | 81 | 56 | 67 | 1.446 | 1.196 |
| dijkstra | dev | 160 | 105 | 134 | 1.524 | 1.276 |
| project_fields | dev | 54 | 29 | 45 | 1.862 | 1.552 |
| set_path | dev | 70 | 43 | 55 | 1.628 | 1.279 |
| join_orders | heldout | 97 | 70 | 71 | 1.386 | 1.014 |
| flatten | heldout | 42 | 40 | 27 | 1.050 | 0.675 |
| category_summary | dev | 79 | 59 | 60 | 1.339 | 1.017 |
| safe_ratios | dev | 62 | 44 | 72 | 1.409 | 1.636 |
| lru_cache | dev | 179 | 172 | 187 | 1.041 | 1.087 |
| validate_config | heldout | 182 | 160 | 130 | 1.137 | 0.812 |
| build_order | dev | 131 | 102 | 114 | 1.284 | 1.118 |
| moving_average | heldout | 70 | 65 | 72 | 1.077 | 1.108 |

## Coverage gaps

None: every implementation passed verification.
