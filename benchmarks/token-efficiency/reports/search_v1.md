# Representation search (estimates, not implemented)

Corpus: current `howlang` solutions, all 30 tasks. Each cell: tokens saved (% of corpus) → resulting corpus ratio vs Python.

| candidate | cl100k_base | o200k_base | hf:deepseek-ai/deepseek-coder-6.7b-instruct | hf:mistralai/Mistral-7B-Instruct-v0.3 |
|---|---|---|---|---|
| var x = e  ->  x := e | 79 (3.8%) → 1.098 | 77 (3.7%) → 1.093 | -3 (-0.1%) → 1.103 | 83 (3.3%) → 1.066 |
| loops in statement position run without () | 0 (0.0%) → 1.141 | 0 (0.0%) → 1.136 | 22 (0.9%) → 1.092 | 22 (0.9%) → 1.092 |
| (x){ :: e }  ->  (x) => e | 4 (0.2%) → 1.139 | 4 (0.2%) → 1.133 | 5 (0.2%) → 1.099 | 5 (0.2%) → 1.100 |
| list()  ->  [] | 10 (0.5%) → 1.136 | 10 (0.5%) → 1.130 | 10 (0.4%) → 1.097 | 10 (0.4%) → 1.098 |
| 2-space indentation | 0 (0.0%) → 1.141 | 0 (0.0%) → 1.136 | 0 (0.0%) → 1.101 | 0 (0.0%) → 1.102 |
| all of the above except indentation | 93 (4.5%) → 1.090 | 91 (4.4%) → 1.086 | 34 (1.3%) → 1.086 | 120 (4.8%) → 1.050 |
