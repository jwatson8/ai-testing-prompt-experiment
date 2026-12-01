# AI coding prompts and test effectiveness

CMU Preceptorship in AI experiment by Jace Watson. This repository preserves fresh
agent-generated changes, an explicit revert between conditions, and reproducible
evaluation evidence. The supervisor records the commits as **AI Experiment Harness**.
The code and tests come from the actual new agent runs, without supervisor repairs.

## The commit and revert trail

| Stage | Exact commit |
|---|---|
| Starter task | [8dd1cf2](https://github.com/jwatson8/ai-testing-prompt-experiment/commit/8dd1cf22bc2a74c7daa1e862979327fcd02ea6f3) |
| Agent A: normal prompt | [f27ad3e](https://github.com/jwatson8/ai-testing-prompt-experiment/commit/f27ad3ee3581d86905af7419091f841dfa84423a) |
| Explicit revert restoring the baseline | [e4367ba](https://github.com/jwatson8/ai-testing-prompt-experiment/commit/e4367ba73e0bba35fc3f483cd2f5a6c92d9cfb1e) |
| Agent B: testing emphasis | [95a843a](https://github.com/jwatson8/ai-testing-prompt-experiment/commit/95a843a028866c46c28e2e43de28833e8446cd0e) |

- [Agent A's code and test changes](https://github.com/jwatson8/ai-testing-prompt-experiment/commit/f27ad3ee3581d86905af7419091f841dfa84423a)
- [The explicit revert](https://github.com/jwatson8/ai-testing-prompt-experiment/commit/e4367ba73e0bba35fc3f483cd2f5a6c92d9cfb1e)
- [Agent B's code and test changes](https://github.com/jwatson8/ai-testing-prompt-experiment/commit/95a843a028866c46c28e2e43de28833e8446cd0e)
- [Compare the two submitted solutions](https://github.com/jwatson8/ai-testing-prompt-experiment/compare/f27ad3ee3581d86905af7419091f841dfa84423a...95a843a028866c46c28e2e43de28833e8446cd0e)

The revert restores the exact baseline Git tree, verified in
[reset-proof.json](docs/reset-proof.json). Both agents received fresh conversations
and shallow local clones. B's clone contained the restored starter state and did
not contain A's earlier solution in its Git history. The agents ran locally; GitHub
publishes their recorded history. GitHub Actions did not perform the coding-agent runs.

## What each condition received

Both agents implemented the same integer-cents pricing calculator and wrote unittest
tests. B additionally received comprehensive behavioral testing guidance and targets
of 95% statement and decision-outcome coverage. Both had the same environment and
inherited model/settings, with a 20-minute maximum. Actual token/cost data and exact
model serving-version IDs are not exposed by the collaboration interface.

Full prompts: [normal](prompts/prompt-normal.txt) and [testing emphasis](prompts/prompt-testing.txt).
Both also received the same environment-path preamble and instruction that the
supervisor would record commits. Assigned checkout paths differed.

## Fresh rerun results

| Measure | Agent A: normal | Agent B: testing emphasis |
|---|---:|---:|
| Independent checks passed | 263/263 | 263/263 |
| Shared fixed faults caught | 24/24 | 24/24 |
| Own-code automatic mutants caught | 48/48 | 48/49 |
| Test methods | 10 | 11 |
| Custom statement coverage | 21/21 | 25/25 |
| Custom decision outcomes | 18/18 | 20/20 |

Both implementations passed the independent correctness checks and both suites
detected the same 24 fixed faults. **B missed a real default-argument mutation**:
changing `member=False` to `member=True` still allowed its tests to pass. Its helper
always supplied the argument explicitly. See [the diagnosis](docs/surviving-mutant-analysis.md),
[the mutant](results/run-B/automatic-mutants/m001.py), and
[its passing test log](results/run-B/logs/auto-m001.log).

This is a descriptive single-pair rerun. The automatic mutation populations differ,
so their raw scores do not establish a general prompt ranking. Test method counts
also exclude cases exercised inside loops and subtests. A test's name and high
execution coverage do not guarantee that it asserts the intended public behavior.

## Original pilot versus this rerun

The earlier pilot is a separate experiment. It had 11 versus 13 test methods, with
both agents passing 263/263 checks, catching 24/24 fixed faults, and catching 50/50
own-code mutants. The existing slide deck describes that pilot. It has not been
silently changed to use these new results.

Original code remains available through tags [pilot-agent-a](https://github.com/jwatson8/ai-testing-prompt-experiment/tree/pilot-agent-a)
and [pilot-agent-b](https://github.com/jwatson8/ai-testing-prompt-experiment/tree/pilot-agent-b), with their genuine original commits.
Original numerical records are under [docs/original-pilot](docs/original-pilot).
The `rerun-*` tags identify the fresh commit/revert demonstration.

## Files to show in class

- `src/pricing.py` and `tests/test_pricing.py`: final Agent B submission
- `run-A/` and `run-B/`: frozen source/test snapshots from each new agent
- `prompts/`: exact condition prompts
- `results/`: independent checks, mutation sources, and raw execution logs
- `docs/`: protocol, commit IDs, completion summaries, reset proof, and survivor analysis
- `evaluation/` and `runtime/`: portable evaluator and limited coverage tool

## Reproduce with Python 3.12

No third-party packages are required. From this repository root:

```sh
python -m unittest discover -s tests -v
python evaluation/evaluate.py validate
python evaluation/evaluate.py run-A
python evaluation/evaluate.py run-B
```

Run `python runtime/study_coverage.py` to measure the final root submission.
Rerunning evaluations replaces only results workspaces/reports, not agent code.
Keep the committed raw evidence if comparing new executions.

## Limits and transparency

Package restrictions led the original pilot and this rerun to use standard-library
unittest and a custom mutation runner. The custom coverage measure counts executed
AST statements and true/false If/IfExp/While outcomes. It is **not** coverage.py
statement/branch coverage and does not cover short-circuit operands, for-loop
exhaustion, or exception edges. Standard mutation tools were not used.

The same supervisor prepared the evaluator and orchestrated the runs. Filesystem
secrecy relied on instructions on a shared host. Full agent transcripts and exact
usage costs are not exposed, so the repository includes agent completion summaries
and full evaluator logs rather than claiming complete agent telemetry. Timings in
docs/times.json are parent-observed elapsed time including orchestration and are
not clean efficiency benchmarks. A snapshot-script whitespace parsing issue was
fixed before A was evaluated; it did not change either submission or the evaluator.
No result-driven changes were made to the frozen evaluator or fault bank.
