# Howlang: Towards the Token-Efficiency Oracle

**Status:** Proposed research and engineering roadmap  
**Scope:** Language, runtime, tooling, benchmarks, and AI-assisted development

## 1. North star

Make Howlang the reference platform for discovering, measuring, and implementing the most token-efficient way to express executable intent.

Howlang should not merely claim to be shorter than Python. It should provide reproducible evidence of how much information a program communicates per token, how reliably an AI can generate it, and how economically an AI can understand and change it.

The word *oracle* is aspirational: an empirical system that evaluates candidate representations and recommends the best known one under explicit constraints. It is not a claim to solve the uncomputable shortest-program problem or prove global optimality.

The guiding hypothesis is:

> A unified computational mental model, high-density composable primitives, and tokenizer-aware representations can reduce the total token cost of converting intent into correct executable behavior.

Preserve Howlang's existing identity. Its unified syntax and structured AST are starting points, not obstacles to remove merely to win a benchmark. All descriptions of new features below are proposals, not claims about the current implementation.

## 2. Define what we optimize

Distinguish four objectives; never substitute one for another.

| Metric | Definition | Purpose |
|---|---|---|
| Expression cost | Tokens in a correct implementation | Measure representation density |
| Acquisition cost | Tokens of language documentation and examples supplied to a model | Measure learnability and cold-start overhead |
| Generation cost | Input, output, reasoning (where reported), retries and tool-result tokens per successful task | Measure end-to-end development efficiency |
| Modification cost | Tokens consumed to make a correct change to existing software | Measure lifecycle efficiency |

For tokenizer `m`, task `p`, and valid implementation `s`:

```text
expression_cost(m, s) = len(tokenizer_m.encode(s))
relative_cost(m, p) = cost(m, howlang_p) / cost(m, baseline_p)
savings(m, p) = 1 - relative_cost(m, p)
```

A relative cost of 0.80 means 20% fewer tokens. Use the ratio of corpus totals for aggregate cost and also report the median and geometric mean of paired task ratios. Publish per-task results so that large tasks cannot conceal regressions on small ones.

For agent experiments:

```text
cost_per_success = all_tokens_consumed / number_of_successful_tasks
success_rate = successful_tasks / attempted_tasks
```

Include failed attempts in the numerator; if no tasks succeed, report cost per success as undefined/infinite. Keep cached input, uncached input, output, and reasoning tokens separate where available. Monetary cost and wall-clock time are secondary metrics, not interchangeable with token count. Do not double-count reasoning tokens included in reported output totals.

Optimize under correctness, deterministic semantics, and explicit resource constraints. A shorter incorrect program is not an improvement.

## 3. Design principles

### 3.1 Optimize semantic density, not character count

BPE and other tokenizers merge substrings in context. Short punctuation sequences can be expensive; familiar multi-character keywords can be cheap. Measure complete source programs under pinned tokenizers rather than counting characters or lexical symbols.

Retain readable identifiers and idiomatic formatting in the primary benchmark. A separate compact-format track can evaluate mechanical compression fairly across every language.

### 3.2 Preserve the unified mental model

Favor a small number of composable constructs over many unrelated special cases. Evaluate proposed syntax against Howlang's existing grammar, including its unified control-flow forms such as `(:){}()` and range iteration of the form `(i=a:b){}()` (verify precise semantics and accepted syntax against the current interpreter).

A feature should pay rent through reduced repetition, simpler reasoning, stronger correctness guarantees, or improved execution. Do not add a keyword solely because one tokenizer encodes it cheaply.

### 3.3 Express intent at the highest useful abstraction

Investigate collection processing, filtering, reductions, grouping, structural transformations, and shape-aware arithmetic. A composable operation that replaces an entire loop can save far more than shortening loop delimiters.

Illustrative possibilities, **not valid Howlang claims**:

```text
sum(xs[>0]^2)
products[stock<10].name
rows >> group(category) >> aggregate(sum(price))
```

Specify operator meanings, empty collections, evaluation order, mutation, shape mismatch, numerical behavior, and error handling before adopting any shorthand. Prefer general primitives to task-specific built-ins that artificially inflate benchmark scores.

### 3.4 Make correctness cheap

Explore inferred types and shapes, explicit effects, composable errors, precise diagnostics, and deterministic evaluation. Measure whether these features reduce failed generations and repairs rather than assuming that shorter declarations automatically improve agent performance.

### 3.5 Treat representations as interchangeable views

Keep semantics independent of surface syntax. Where possible, define a canonical AST and lossless parsing/serialization contracts. Explore compact textual IR, AST patches, and alternate source renderings without requiring a rewrite of the human-facing language.

```text
intent -> source or compact IR -> validated AST -> execution
                                  ^
                                  |-- structured edits
```

AST editing should use validated node references, preconditions, and revision identifiers. Compare the cost of sending node IDs, paths, schema context, and patches against ordinary source diffs. JSON ASTs are not automatically compact.

### 3.6 Account for hidden complexity

A primitive such as `solve_everything()` is not meaningful evidence of a better general-purpose language. Distinguish language expressiveness from library leverage. Record dependency versions and the semantic contracts assumed by each solution. Measure both steady-state use and cold-start context overhead; report runtime/library size separately rather than pretending binary bytes and LLM tokens are the same unit.

## 4. Build the benchmark before changing the grammar

### 4.1 Initial corpus: 30 tasks

| Family | Tasks |
|---|---|
| Arithmetic and functions | Factorial, Fibonacci, GCD, prime test, integer power |
| Control flow | Range iteration, conditional branch, nested loops, early termination, state machine |
| Collections | Map, filter, reduce, frequency count, group by |
| Algorithms | Binary search, merge sort, BFS, DFS, Dijkstra |
| Structured data | JSON projection, nested update, join records, flatten tree, aggregate records |
| Program composition | Error recovery, reusable module, configuration validation, dependency pipeline, streaming aggregation |

Freeze task specifications and fixtures before choosing a syntax winner. Define input/output contracts, constraints, failure behavior, and edge cases. For example, the range task must specify whether its upper bound is exclusive; the graph tasks must define disconnected vertices and edge weights.

Start with Python and JavaScript. Expand to TypeScript, Go, Rust, C, Haskell, and an array-oriented reference such as J or K. Add tasks drawn from Rosetta Code where licensing and semantic equivalence permit. Keep separate results for tasks that require features Howlang does not yet support; do not silently discard them or count unavailable implementations as zero tokens.

### 4.2 Benchmark tracks

| Track | Rules |
|---|---|
| Core algorithms | Comparable algorithms and constraints; no solution-specific library shortcuts |
| Idiomatic programs | Normal standard-library use, readable code, real language strengths |
| Ecosystem | External libraries permitted; dependencies and setup documented |
| Compact representation | Equivalent minification or alternate IR policies for all competitors |
| Agent generation | Identical task prompts, tests, budgets and tools; language-specific documentation recorded |
| Agent maintenance | Identical change requests and behavior tests on existing programs |

Run canonical implementations first. Add multiple independently written implementations to test sensitivity to coding style and algorithm choice. Never compare a minified Howlang solution with a deliberately verbose baseline and call it a language advantage.

### 4.3 Tokenizers and reproducibility

Start with OpenAI's `cl100k_base` and `o200k_base` via `tiktoken`. Add publicly available tokenizers for other model families as appropriate. Use provider-reported usage for agent experiments when exact tokenizers are unavailable. Never substitute estimated counts and label them as measured model tokens.

Pin interpreter/compiler, dependency, tokenizer and benchmark revisions. Normalize encoding to UTF-8 and line endings to LF; document whitespace, trailing-newline, comment, import and boilerplate policies. Preserve whitespace with semantic significance. Report source-only counts separately from complete executable submissions.

### 4.4 Repository structure (proposed)

```text
benchmarks/token-efficiency/
  README.md
  manifest.json
  requirements.txt
  tasks/
    gcd/
      spec.md
      fixtures.json
      howlang.how
      python.py
      javascript.js
  adapters/
  verify.py
  measure.py
  search_grammar.py
  results/
  reports/
```

File extensions and interpreter commands must match the actual repository. Adapt the layout to existing project conventions instead of duplicating its test harness.

Each task should have a stable ID, feature category, fixtures, source paths, execution adapter, allowed dependencies, timeout, and expected output. Verify implementations before accepting measurements. Use deterministic fixtures plus randomized/property-based tests where practical; passing finite tests is evidence, not a proof of equivalence.

### 4.5 Minimal measurement runner

The following starter assumes `manifest.json` contains `{"tasks":[{"id":"gcd","implementations":{"python":"tasks/gcd/python.py","howlang":"tasks/gcd/howlang.how"}}]}`. It measures source files only. A separate verification step must qualify the implementations before publication.

```python
import json
from pathlib import Path
import tiktoken

root = Path(__file__).resolve().parent
manifest = json.loads((root / "manifest.json").read_text())
rows = []
for name in ("cl100k_base", "o200k_base"):
    enc = tiktoken.get_encoding(name)
    for task in manifest["tasks"]:
        for lang, path in task["implementations"].items():
            source = (root / path).read_text(encoding="utf-8")
            ids = enc.encode_ordinary(source)
            rows.append({
                "task": task["id"], "language": lang,
                "tokenizer": name, "tokens": len(ids),
                "characters": len(source),
                "bytes": len(source.encode("utf-8")),
            })
print(json.dumps(rows, indent=2))
```

Install a pinned release of `tiktoken`, run the verifier, then execute the runner. Store raw rows alongside aggregate reports. This sample has not been executed against the current Howlang repository.

## 5. Turn the benchmark into an oracle

The first deliverable is a measurement tool. The next is a constrained optimizer that explores alternative representations of the same validated program.

### 5.1 Representation search

1. Parse existing valid Howlang programs into canonical ASTs.
2. Define a finite, versioned set of alternative syntax or serialization rules.
3. Render each AST under each compatible candidate grammar.
4. Require successful parsing, canonical AST round-trip equivalence, and execution tests.
5. Measure complete programs across tokenizers and benchmark tracks.
6. Reject candidates that introduce ambiguity, semantic drift, unsupported features, or unacceptable readability/complexity costs.
7. Rank surviving candidates; publish the best known choices and their trade-offs.

Use exhaustive search for small spaces, then beam search or evolutionary search when combinations become large. Keep the original grammar as a baseline and use held-out tasks to detect overfitting.

The mathematical objective can be written as:

```text
minimize over candidate grammar G:
    sum(task_weight[p] * tokenizer_weight[m]
        * tokens_m(render_G(AST_p)) / baseline_tokens[m,p])

subject to:
    parse_G(render_G(AST_p)) == canonical(AST_p)
    behavioral_tests_pass
    grammar_complexity <= chosen_budget
    compatibility_constraints_hold
```

Choose weights before evaluating candidates. Also report worst-case regressions and a Pareto frontier rather than hiding trade-offs behind one weighted score. Separate tokenizer-aware re-rendering (same AST) from semantic optimization (different AST with equivalent behavior). The latter needs stronger validation and cannot generally be decided for arbitrary programs.

### 5.2 Candidate optimization domains

| Domain | Example experiment | Guardrail |
|---|---|---|
| Delimiters | Alternative block and loop encodings | Unambiguous round trips |
| Whitespace | Canonical layout versus compact layout | Preserve grammar semantics |
| Expression forms | Implicit results, composition, destructuring | Preserve evaluation order and effects |
| Collections | Composable map/filter/reduce and broadcasting | Generality; shape and error semantics |
| IR | Positional arrays, tagged nodes, compact textual forms | Stable schemas and lossless decoding |
| Edits | AST patches versus source diffs | Revision safety and correct final behavior |
| Libraries | Common composable operations | No benchmark-specific shortcuts |

Avoid a proliferation of dialects. An alternate AI-facing representation should be optional and justified by measured lifecycle benefits after accounting for its documentation cost.

### 5.3 Proposed interface

```text
howlang tokens program.how --tokenizer o200k_base
howlang optimize program.how --objective tokens --verify
howlang explain-cost program.how
howlang bench --suite core --compare python,javascript
```

These are proposed commands, not existing CLI capabilities. The optimizer should emit the original and candidate costs, tokenizer/version, semantic checks, selected representation, and limitations. If no safe improvement is found, return the original program. Never promise a globally minimal program.

## 6. Test actual LLM performance

Source density is only a proxy for what ultimately matters. Run controlled experiments in which agents receive the same task, tests, model settings, tool access, and per-attempt budget. Pin model versions where possible; repeat runs and report variability and failures.

Use three context conditions:

- **Cold start:** supply the minimal Howlang specification; include its tokens in cost.
- **Warm context:** reuse the same specification across a sequence of tasks; report repeated and cached tokens explicitly.
- **Constrained generation:** use grammar-aware decoding or structured AST output where supported, applying comparable constraints to baselines where feasible.

For cold-start overhead `D` and per-task costs `P` (baseline) and `H` (Howlang), the simple break-even estimate is `ceil(D / (P-H))` when `P > H`. This assumes documentation is supplied once and per-task costs remain constant; actual APIs may count repeated context even when cached.

Construct a minimal executable language specification with normative semantics, syntax examples, standard primitives, and common diagnostics. Measure its size. Test whether an agent unfamiliar with Howlang can solve held-out problems from that specification without access to benchmark answers.

Maintenance experiments should include adding a feature, fixing a bug, changing a data schema, refactoring an operation, and recovering from a compiler diagnostic. Measure context, patch, repair, and verification cost. Compare source edits and structured AST edits on the same tasks.

## 7. Engineering roadmap and decision gates

| Phase | Deliverable | Exit criterion |
|---|---|---|
| 0 — Audit | Current grammar, AST, runtime, tests, feature inventory | Document actual capabilities and identify unsupported benchmark tasks |
| 1 — Baseline | Verified corpus, tokenizer runner, published report | At least 30 specified tasks; supported and unsupported tasks explicitly reported; reproducible counts |
| 2 — Diagnosis | Token-boundary analysis and category-level comparisons | Identify high-cost constructs and quantify their contribution |
| 3 — Search | Candidate renderers and round-trip validation | Demonstrate measured gains on held-out tasks without semantic regressions |
| 4 — Semantic density | Selected general-purpose primitives and inference improvements | Demonstrate correctness and net token savings under comparable library policies |
| 5 — Agent benchmark | Generation, acquisition, and maintenance experiments | Publish success rates, cost per success, variability, and context overhead |
| 6 — Oracle tooling | Reproducible measure/optimize/explain interface | Safe recommendations with auditable evidence and CI regression tests |

Suggested research targets, not measured results or guaranteed outcomes:

- Reach 100% test pass rate for all implementations included in published source-cost comparisons.
- Achieve at least 20% aggregate source-token savings versus idiomatic Python on a frozen supported-task corpus, without hiding coverage gaps.
- Preserve or improve generation success rates while targeting lower total tokens per successful task.
- Require improvements across at least two tokenizer families or label them tokenizer-specific.
- Reject grammar changes that merely shift token cost into additional documentation or cause substantial held-out regressions.

If Howlang fails to outperform Python, publish that result. Negative evidence is useful: it identifies where the unified mental model helps and where higher-level primitives or tooling are necessary.

## 8. Continuous evaluation

Add CI checks for semantic fixtures, parser round trips, and pinned-tokenizer counts. Keep an approved baseline snapshot; report changes by task, language, tokenizer, and track. Treat token regression budgets as review signals, not reasons to weaken correctness. Separate benchmark changes from language changes so that improvements cannot be manufactured by altering the workload.

Publish machine-readable raw results, exact commands, source implementations, commit IDs, known limitations, and a concise dashboard. Document licenses and attribution for borrowed programs. For model experiments, record dates, model identifiers, sampling settings, tool budgets, and provider usage fields.

## 9. What not to do

- Do not confuse bytes, characters, lexer units, and LLM tokens.
- Do not claim universal rankings from a single tokenizer, task family, or implementation.
- Do not optimize for obfuscated code unless evaluating a separately labeled compact track.
- Do not change semantics to win an ostensibly equivalent benchmark.
- Do not hide library complexity, unsupported tasks, failed generations, or documentation overhead.
- Do not introduce a custom tokenizer prematurely; existing models must remain usable. A semantic tokenizer is a later research track requiring model/tokenizer co-design and appropriate training.
- Do not claim to compute the globally shortest equivalent program. General program equivalence and Kolmogorov complexity impose fundamental computability limits.

## 10. First implementation issue

**Title:** Establish Howlang token-efficiency baseline

- [ ] Inspect the current grammar, interpreter invocation and test harness.
- [ ] Select ten initial tasks from the frozen 30-task specification.
- [ ] Implement and verify equivalent Howlang, Python and JavaScript programs.
- [ ] Pin two tokenizers; record source tokens and token boundaries.
- [ ] Publish paired ratios, coverage and raw results.
- [ ] Expand to 30 tasks before optimizing syntax.
- [ ] Identify the three largest measured opportunities and propose isolated experiments.

Do not redesign the language in this issue. Establish evidence first.

## 11. References and starting resources

- Howlang repository: https://github.com/Greenere/howlang
- OpenAI tiktoken: https://github.com/openai/tiktoken
- Rosetta Code: https://rosettacode.org/

These are starting resources, not sources of verified Howlang performance results. This roadmap does not assert any measured savings or claim that proposed features are already implemented.

---

**Long-term vision:** Howlang becomes more than a programming language optimized for AI. It becomes an experimental platform for discovering how efficiently computational intent can be represented, validated, and evolved — with every claimed improvement backed by reproducible evidence.
