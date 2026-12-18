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

These synthetic checks need no dataset, GPU or external context. Run `.venv/bin/python -m pytest -q tests/test_batch_b.py` for the [ordering, distortion and consistency checks](docs/TEST_PLAN.md#batch-b-numerical-checks) alone. See the measurements for [Batch A](docs/RESULTS.md#day-1) and [Batch B](docs/RESULTS.md#batch-b). The upstream integration checks skip without `SHAPEASSEMBLY_ROOT`.

### Replay empirical P2

After setting up the Day 1 environment, run the [D009-B checks](docs/TEST_PLAN.md#d009-b-checks) and the deterministic synthetic measurement from the repository root. The measurement writes JSON to standard output. Save a replay separately from the recorded results.

```sh
.venv/bin/python -m pytest -q tests/test_d009b.py
PYTHONPATH=src .venv/bin/python -m primrep.d009b
```

On Windows set the environment variable `PYTHONPATH` to `src` before running the module. The [D009-B evidence](docs/RESULTS.md#d009-b) includes a reference report, noise checksum, source manifest and observed uncertainties. This check needs no external files or trained model.

## Replay the WP02 structural census

Use the [tested CPU profile](requirements-wp02.txt) separately from Day 1. The pinned public checkout includes programs. Keep it and all per-shape files private under an ignored or external root pending D018. The commands below use Git, uv and a POSIX shell from the repository root. Use an empty directory on first setup. Substitute your own source and output roots as needed.

```sh
S=artifacts/wp02/ShapeAssembly
P=artifacts/wp02/runtime/bin/python
O=artifacts/wp02/census-v1
pin=cc22bd84afb65e8e37c7d14bebd9a4a629b5d943
git clone --no-checkout --depth 1 --no-tags https://github.com/rkjones4/ShapeAssembly.git "$S"
git -C "$S" fetch --depth 1 origin "$pin"
git -C "$S" checkout --detach "$pin"
uv venv --python 3.13 artifacts/wp02/runtime
uv pip install --python "$P" -r requirements-wp02.txt
```

Keep the same S, P and O for the checks below. Run in a subshell to scope the thread and library settings. The Darwin setting selects a single OpenMP runtime on the tested Mac. No GPU is required.

```sh
(
  set -eu
  export SHAPEASSEMBLY_ROOT="$S" PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
  if [ "$(uname -s)" = Darwin ]; then
    export DYLD_LIBRARY_PATH="$PWD/artifacts/wp02/runtime/lib/python3.13/site-packages/torch/lib"
  fi
  "$P" -m pytest -q -p no:cacheprovider
  "$P" -m primrep.wp02 check "$S" "$O"
  "$P" -m primrep.wp02 run "$S" "$O" --workers 3
  "$P" -m primrep.census "$O"
)
```

After an interruption with successful parity, resume at `run` with the same settings and finish with `primrep.census`. A single job owns O. Preserve mismatched or damaged files for review. Use a fresh output directory for changed inputs, code, environment or an independent replay. Check the [reference aggregate](results/E-WP02-001-structural.json) and [manifest](results/E-WP02-001-manifest.json). For a relocated or different host compare inventory, counts, traces, partition membership and diagnostics explicitly. Platform metadata or compression can change file digests. [Batch D](docs/DECISIONS.md#batch-d) authorises the next geometry stage. See [the measured limits](docs/RESULTS.md#structural-census).

## Verify Batch D and the declaration audit

Use the [WP02 CPU profile](#replay-the-wp02-structural-census) and its S, P, O and scoped environment. The [handoff](docs/HANDOFF.md#artifact-inventory) lists the private bundle. A clone includes aggregate evidence only. For verification after restore, use D for the restored canonical directory and A for the restored audit directory. Read the approved hashes from the repository records.

```sh
D=artifacts/wp02/canonical-v1
A=artifacts/wp02/audit-v1
H=$("$P" -c 'import json; print(json.load(open("results/E-WP02-002-canonical.json"))["dataset_sha256"])')
L=$("$P" -c 'import json; print(json.load(open("results/E-WP02-003-audit.json"))["labels"])')
"$P" -m primrep.verify_d "$D" "$H"
"$P" -m primrep.audit "$D" "$H" "$A" "$L" "$S"
```

For an independent build use new empty destinations, preserving the original evidence. With the original census bytes in O, the commands below recreate the records and the blinded views. Run them with shell error checking enabled.

```sh
R=artifacts/wp02/new-replay
"$P" -m primrep.batch_d "$O" "$R/geometry"
"$P" -m primrep.verify_d "$R/geometry" "$H"
"$P" -m primrep.blind "$R/geometry" "$H" "$R/audit"
cp "$A/labels.json" "$R/audit/"
"$P" -m primrep.audit "$R/geometry" "$H" "$R/audit" "$L" "$S"
```

The packet contains five cases per PNG, in ascending order starting at the file number. Read each case left to right and wrap after eight targets. Each target has two views in orange. Purple marks a subtree, blue a leaf and dots give depth. Keep the private key and semantic rank table hidden during any new assessment. A rerun reuses the sealed visual answers. After viewing ranks or results, a new assessment is a separate exercise. If the private labels are lost, the original judgements cannot be regenerated from hashes.

The build verifies the E-WP02-001 census digests. A different platform, numerical library or compression stream may change exact bytes. Prefer restoring the verified bundle. If rebuilding from different bytes, preserve both runs and review source membership, canonical keys, corrections, groups and split differences before using any regenerated data. Never overwrite the registered reference to make a replay pass.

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
