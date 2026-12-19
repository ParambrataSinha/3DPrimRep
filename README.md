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

## Verify WP03 Batch E

[E-WP03-001](docs/RESULTS.md#batch-e) failed its registered confirmation gate. There is no accepted graph. Use the [Day 1 CPU profile](#run-the-day-1-cpu-checks) and the restored [private snapshot](docs/HANDOFF.md#wp03-recovery). From the repository root, recount saved evidence without any new panel selection.

```sh
set -eu
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=.venv/bin/python
D=artifacts/wp02/canonical-v1
E=artifacts/wp03/chairs-full-v1
Q=$("$P" -c 'import json; print(json.load(open("results/E-WP03-001-retrieval.json"))["pool"]["panel_sha256"])')
H=$("$P" -c 'import json; print(json.load(open("results/E-WP03-001-retrieval.json"))["prepared_sha256"])')
"$P" -m pytest -p no:cacheprovider -q tests/test_retrieval*.py tests/test_graph.py
"$P" -m primrep.retrieval.verify "$D" "$E" "$Q" "$H"
```

For a same-protocol rebuild from the locked canonical input, use an empty private replay directory. Stop on any changed digest or panel. Preserve the original A01 evidence. Recomputing the locked attempt provides no new confirmation evidence.

```sh
R=artifacts/wp03/new-replay
"$P" -m primrep.retrieval.pool "$D" "$R"
"$P" -m primrep.retrieval.prepare "$D" "$R" "$Q"
"$P" -m primrep.retrieval.gate calibrate "$D" "$R" "$Q" "$H" --workers 4
"$P" -m primrep.retrieval.gate confirm "$D" "$R" "$Q" "$H" --workers 4
"$P" -m primrep.retrieval.verify "$D" "$R" "$Q" "$H"
```

Resume a partial stage with the identical command and one writer. Distance chunks commit atomically. A changed input, package version, code digest or corrupt cache requires review. A successful command can record a failed scientific gate. Inspect the selected length and confirmation pass field before any dependent work. A revised attempt requires approval and a fresh confirmation panel.

## Verify WP03 Batch F

[E-WP03-003](docs/RESULTS.md#batch-f) stopped at S3. Restore the [private v2 snapshot](docs/HANDOFF.md#wp03-recovery) and use the [Day 1 CPU profile](#run-the-day-1-cpu-checks). Run from the repository root.

```sh
set -eu
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=.venv/bin/python
D=artifacts/wp02/canonical-v1
E=artifacts/wp03/chairs-full-v1
F=artifacts/wp03/chairs-full-v2
J=$("$P" -c 'import json; print(json.load(open("results/E-WP03-003-stability.json"))["panel_sha256"])')
B=$("$P" -c 'import json; print(json.load(open("results/E-WP03-003-stability.json"))["sampling_sha256"])')
V=$("$P" -c 'import json; print(json.load(open("results/E-WP03-003-stability.json"))["stability_sha256"])')
"$P" -m pytest -p no:cacheprovider -q tests/test_batch_f.py
"$P" -m primrep.retrieval.verify_f "$D" "$E" "$F" "$J" "$B" "$V"
```

For a full sampling replay, keep the restored Batch E evidence and write only to a new private directory. Check each printed digest against J, B and V in sequence. Stop on mismatch. If interrupted, resume the same stage with one writer and unchanged inputs.

```sh
R=artifacts/wp03/new-replay-f
"$P" -m primrep.retrieval.panel_f "$D" "$E" "$R"
"$P" -m primrep.retrieval.sample_f "$D" "$E" "$R" "$J"
"$P" -m primrep.retrieval.stability_f "$D" "$E" "$R" "$J" "$B" --workers 4
"$P" -m primrep.retrieval.verify_f "$D" "$E" "$R" "$J" "$B" "$V"
```

Successful verification reproduces a failed gate. Keep confirmation unused pending [D008-C review](docs/DECISIONS.md#sampling-review).

## Verify WP03 Batch G

[E-WP03-004](docs/RESULTS.md#batch-g) stopped at S3. Restore the [v3 private snapshot](docs/HANDOFF.md#wp03-recovery) and the [Day 1 CPU environment](#run-the-day-1-cpu-checks). From the repository root, reproduce the gate counts and check the 160 pairs at both budgets without selecting a new panel.

```sh
set -eu
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=.venv/bin/python
D=artifacts/wp02/canonical-v1
E=artifacts/wp03/chairs-full-v1
F=artifacts/wp03/chairs-full-v2
G=artifacts/wp03/chairs-full-v3
A=$("$P" -c 'import json; print(json.load(open("results/E-WP03-004-stability.json"))["sampling_sha256"])')
Z=$("$P" -c 'import json; print(json.load(open("results/E-WP03-004-stability.json"))["stability_sha256"])')
"$P" -m pytest -p no:cacheprovider -q tests/test_batch_g.py tests/test_batch_f.py tests/test_retrieval_gate.py
"$P" -m primrep.retrieval.verify_g "$D" "$E" "$F" "$G" "$A" "$Z"
```

To check restart from complete, verified caches, keep the source evidence read-only. Use a fresh replay directory. Confirm that the cloud digest and all 46 saved chunks match the [manifest](results/E-WP03-004-manifest.json) first. Stop on any mismatch. The restart should report zero newly measured distances and 47,064 resumed.

```sh
R=artifacts/wp03/new-replay-g
mkdir "$R"
"$P" -m primrep.retrieval.sample_g "$D" "$E" "$F" "$R"
cmp "$G/sampling.json" "$R/sampling.json"
mkdir "$R/stability"
cp "$G/distance-inputs.json" "$R/"
cp "$G/stability/plan.json" "$G/stability/"*.bin "$R/stability/"
"$P" -m primrep.retrieval.stability_g "$D" "$E" "$F" "$R" "$A"
cmp "$G/stability.json" "$R/stability.json"
"$P" -m primrep.retrieval.verify_g "$D" "$E" "$F" "$R" "$A" "$Z"
```

An exact replay preserves the failed S3 verdict. [Researcher review](docs/DECISIONS.md#distance-estimator-review) is required before further experiments.

## Verify WP03 Batch H

For [E-WP03-005](docs/RESULTS.md#batch-h), restore the [private v4 snapshot](docs/HANDOFF.md#wp03-recovery) in an empty directory and recreate the [minimal environment](#run-the-day-1-cpu-checks). Verify the inventory first. From the restored root run

```sh
set -eu
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=.venv/bin/python
D=artifacts/wp02/canonical-v1
E=artifacts/wp03/chairs-full-v1
F=artifacts/wp03/chairs-full-v2
G=artifacts/wp03/chairs-full-v3
W=artifacts/wp03/surface-v1
"$P" -m pytest -p no:cacheprovider -q tests/test_batch_h.py tests/test_retrieval_gate.py
"$P" -m primrep.retrieval.verify_h "$D" "$E" "$F" "$G" "$W"
```

The verifier reconstructs the rankings from cached pairs and checks both panels against six finite rectangles per cuboid. The original H2 command was `"$P" -m primrep.retrieval.batch_h "$D" "$E" "$F" "$G" "$W"` in a fresh destination. H3 appended `--search "$X" "$Y"` with the verified h2.json and timing.json SHA-256 digests from the [manifest](results/E-WP03-005-manifest.json). To replay a completed restart, copy identity.json, matched.json, h2.json, timing.json and the entire ps directory to a fresh private W, then rerun that H3 command there. Require zero new pairs and identical verdict and audit digests. Keep the originals untouched. See [subsequent adoption](docs/DECISIONS.md#batch-i).

## Verify WP03 Batch I

[E-WP03-006](docs/RESULTS.md#batch-i) failed confirmation. Restore the [private v5 snapshot](docs/HANDOFF.md#wp03-recovery), check the inventory and recreate the [minimal environment](#run-the-day-1-cpu-checks). Recount only the registered evidence from the repository root.

```sh
set -eu
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=.venv/bin/python
D=artifacts/wp02/canonical-v1
E=artifacts/wp03/chairs-full-v1
F=artifacts/wp03/chairs-full-v2
W=artifacts/wp03/surface-v1
I=artifacts/wp03/retrieval-v1
U=4122e35483252c78614e9f88e0f6d2dbd5ff91c7bf214c68fc3caf2cd981a16a
C=569fd7bbd5ff9a4ebc6b5d5a3fb9bcb0bf7b5be1e62b02913038e2683fd8ac21
K=624475d3f9c3fd6730ab3358943507989daf3fd5611834e70de4fa2838aa05b5
"$P" -m pytest -p no:cacheprovider -q tests/test_batch_i.py tests/test_retrieval_gate.py tests/test_graph.py
"$P" -m primrep.retrieval.verify_i "$D" "$E" "$F" "$W" "$I" "$U" "$C" "$K"
```

Expect calibration 384 and confirmation None. To verify restart in a fresh I directory, run `"$P" -m primrep.retrieval.batch_i "$D" "$E" "$F" "$W" "$I" prepare`, check the prepared digest against U, then restore the complete calibration and confirmation subdirectories including timing and plans from the verified archive. With the same command prefix replace prepare with `calibration "$U"` and then `confirmation "$U" "$C"`. Require zero new pairs, matching C and K and identical recount. Stop on any mismatch. Both panels are spent for confirmation. No production or alternate confirmation length.

## Verify WP03 Batch J

Restore the [private v6 snapshot](docs/HANDOFF.md#wp03-recovery) and check the archive and inventory first. Recreate the [minimal profile](#run-the-day-1-cpu-checks). Run from the restored repository root. The historical calibration prints 384 during the recount. The separate v3 confirmation must print 512.

```sh
set -eu
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=.venv/bin/python
D=artifacts/wp02/canonical-v1
E=artifacts/wp03/chairs-full-v1
F=artifacts/wp03/chairs-full-v2
W=artifacts/wp03/surface-v1
I=artifacts/wp03/retrieval-v1
T=artifacts/wp03/retrieval-v2
L=e10f94f247f1c42fa449b8acffe151dc77942e8ff54f24f0ca0d516380c710e4
N=5905fb13522bc18b8c8e6a6f249891a5100d93fb736cbe4b0151d5b2d33588af
PSEAL=e5a63c226e0362387ecb5c0976db67ca212bca32984defa0f612919a3ef481f9
"$P" -m pytest -p no:cacheprovider -q tests/test_batch_j.py tests/test_batch_i.py tests/test_retrieval_gate.py
"$P" -m primrep.batch_j "$D" "$E" "$F" "$W" "$I" "$T" audit "$L" "$N" "$PSEAL"
```

Expect 29,500 verified edges. The [Batch J record](results/E-WP03-007-retrieval.json) identifies the graph, seals and diagnostics. The private graph.npz calibration field binds the Batch J fixed.json digest, which links the original calibration evidence. Preserve members.json and all parent stages.

For cached replay only, set T to a fresh destination. Run the same module with the same six paths and stage `lock`, then compare fixed.json against L. Copy the complete verified confirmation and production chunk directories from the snapshot into T. Use stages `confirm "$L"`, `produce "$L" "$N"` and finally the audit above. Require zero newly measured pairs, identical digests and one writer. Stop on any mismatch. This reproduces the original verdict on a spent panel.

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

## Verify WP03 Batch K

Restore the [private v7 snapshot](docs/HANDOFF.md#wp03-recovery) into an empty directory after verifying its SHA-256 and inventory. Recreate the [minimal environment](#run-the-day-1-cpu-checks). Use a fresh replay path and preserve the originals.

```sh
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=.venv/bin/python
O=artifacts/wp03/chairs-k-replay
"$P" -m primrep.batch_k "$O"
"$P" -m primrep.verify_k "$O" a80163fff81e03bfaff753682c34f16159a016d2d3672cbf0efcbfe7e45ad9cf
cmp "$O/report.json" results/E-WP03-002-batch-k.json
```

Expect four verified rules with 29,500 edges each. Rerunning into the same directory checks existing bytes. Stop on drift. The [report](results/E-WP03-002-batch-k.json) binds each private array digest. Clean tensors follow graph order, permutations concatenate local zero-based positions split by graph counts, squared components follow centre, length, rotation and presence. Primary and padded arrays follow directed graph rows and ranks. See [interpretation](docs/RESULTS.md#batch-k).

## Verify WP03 Batch L

After verifying the [v8 private archive](docs/HANDOFF.md#wp03-recovery) and inventory, restore in an empty directory, recreate the [minimal environment](#run-the-day-1-cpu-checks) and run from its root.

```sh
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
P=.venv/bin/python
O=artifacts/wp03/chairs-l-replay
"$P" -m primrep.batch_l "$O"
"$P" -m primrep.verify_l "$O" c39e77bd5e7014b7e181fba627056bf66a01f685186a31a00d6a8480e941d234
cmp "$O/report.json" results/E-WP03-002-batch-l.json
```

The [report](results/E-WP03-002-batch-l.json) binds private checksums and lists observation fields. Endpoint rows and concatenated permutations use reference then query order from split.json. Split permutations by counts.npy. Observations use time, query, draw, field order. Cardinality masses use less, equal, more. Reruns check existing bytes. On another numerical backend preserve new outputs separately and investigate drift before accepting. See [Batch L findings](docs/RESULTS.md#batch-l).
