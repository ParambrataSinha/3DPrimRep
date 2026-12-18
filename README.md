# 3DPrimRep

Can measurements made before training identify which ordering of the same 3D furniture parts will reach a quality target fastest? Sprint 0 tests the idea on chairs and asks how much the answer depends on data and training time.

## Start or resume

1. Open the [handoff](docs/HANDOFF.md). Check the last durable state, available artifacts and next action against the checkout in front of you.
2. Read the [research proposal](docs/RESEARCH_PROPOSAL.md) and find the next work package in the [roadmap](docs/SPRINT_0.md).
3. Check its [decisions](docs/DECISIONS.md) and [preregistration](docs/PREREGISTRATION.md) before acting. A suggested setting has no experimental authority.
4. On a new host, follow the [recovery procedure](docs/GUIDELINES.md#restore-on-another-machine). The documents stand alone. A clone carries only files pushed to GitHub.

## Run the Day 1 CPU checks

From the repository root with Python 3.13, use an isolated environment. The commands below use a POSIX shell. On Windows use the environment's Python under `.venv/Scripts/`.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements-day1.txt
.venv/bin/python -m pytest -q
```

Alternatively, use `uv venv --python 3.13 .venv` followed by `uv pip install --python .venv/bin/python -r requirements-day1.txt` and the same pytest command. Add `--offline` to the uv commands when the interpreter and packages are cached.

These synthetic checks need no dataset, GPU or external context. Run `.venv/bin/python -m pytest -q tests/test_batch_b.py` for the [ordering, distortion and consistency checks](docs/TEST_PLAN.md#batch-b-numerical-checks) alone. See the measurements for [Batch A](docs/RESULTS.md#day-1) and [Batch B](docs/RESULTS.md#batch-b). Extraction and training remain future work.

### Replay empirical P2

After setting up the Day 1 environment, run the [D009-B checks](docs/TEST_PLAN.md#d009-b-checks) and the deterministic synthetic measurement from the repository root. The measurement writes JSON to standard output. Save a replay separately from the recorded results.

```sh
.venv/bin/python -m pytest -q tests/test_d009b.py
PYTHONPATH=src .venv/bin/python -m primrep.d009b
```

On Windows set the environment variable `PYTHONPATH` to `src` before running the module. The [D009-B evidence](docs/RESULTS.md#d009-b) includes a reference report, noise checksum, source manifest and observed uncertainties. This check needs no external files or trained model.

## Where each record lives

| For this question | Consult and maintain |
|---|---|
| What may an AI agent do? | [Agent instructions](AGENTS.md) |
| What are we testing and why? | [Research proposal](docs/RESEARCH_PROPOSAL.md) |
| What comes next and what determines the verdict? | [Sprint 0](docs/SPRINT_0.md) |
| How do we preserve evidence across machines? | [Guidelines](docs/GUIDELINES.md) |
| What do the representations, interfaces and equations mean? | [Technical specification](docs/TECHNICAL_SPEC.md) |
| How do we know an implementation behaves correctly? | [Test plan](docs/TEST_PLAN.md) |
| What was specified before seeing outcomes? | [Preregistration](docs/PREREGISTRATION.md) |
| What happened, including failures? | [Results](docs/RESULTS.md) |
| Which decisions has the researcher approved? | [Decision register](docs/DECISIONS.md) |
| What survived the last session? | [Handoff](docs/HANDOFF.md) |

Keep changes in the owning document. Link to its section or stable ID from other records. Historical freezes and observations preserve the versions they relied on.
