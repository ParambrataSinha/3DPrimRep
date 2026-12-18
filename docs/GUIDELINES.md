# Research and operations guidelines

## Evidence and review

Use four evidence labels in [results](RESULTS.md) and decision memos.

| Label | Required support |
|---|---|
| Published | Source link and section, table or figure. Identify the original setting. |
| Derived | Assumptions and calculation that another person can check. |
| Measured | Experiment ID, input and environment identity, raw evidence and uncertainty where applicable. |
| Speculative | Explicit hypothesis or interpretation and what evidence would test it. |

Report negative findings and failures with the same care as successes. Keep comparisons paired where designed and tuning budgets comparable. Write down exclusions and deviations. Use the [preregistration](PREREGISTRATION.md) for freeze history and the [decision register](DECISIONS.md) for approval. Never overwrite a result to correct it. Append a linked correction.

During the solo sprint, check derivations against independent toy calculations and reproduce key numbers from an isolated checkout. Mark these as self-checks. When the three-person team begins, record a separate reviewer and whether they reproduced the finding. Do not imply independent review until it occurs.

## Git and storage

1. Start each session by comparing the current revision and local changes with the [handoff](HANDOFF.md). Check whether a remote revision was actually confirmed. Preserve unsynchronised work before changing machines.
2. Keep documentation, small machine-readable summaries, non-secret configuration and manifests in Git. Use relative paths for tracked inputs and logical names for configurable data, scratch and export roots. Keep credentials, host paths, datasets, caches, checkpoints and bulk outputs out of Git. Review staged contents when preparing a future commit. The [ignore rules](../.gitignore) cover common local paths. Check for additional untracked files before staging.
3. Assign one stable experiment ID before launching any future run. Record source revision and uncommitted changes, input hashes, configuration, seed and environment. If a source tree is dirty, preserve the exact changes privately with the bundle. A commit hash alone cannot reproduce local edits.
4. Keep writes isolated per run and stage. Save completed units and restart boundaries. On retry, verify identity and checksums before reusing an output. Preserve failed attempts and avoid counting a resumed segment twice.
5. The researcher commits and pushes. Distinguish working-tree edits, local commits and verified remote commits by revision. If a host can disappear before a push, export unsynced documents and code changes privately along with the run state.

## Portable export

Use a provider-neutral directory or archive per experiment and save point. A second folder on the same disposable disk does not provide durability. Choose a destination known to survive the session. Record its private logical locator without exposing credentials.

| Bundle item | Minimum contents |
|---|---|
| Identity and inputs | Experiment and attempt IDs, source revision and local changes, freeze reference, resolved configuration, dataset revision, split and transform hashes, upstream patch information |
| Runtime | OS, architecture, Python and exact packages, GPU and driver/runtime when used, dtype, determinism settings and launch command |
| Restart state | Last complete step, model, optimiser, scheduler and mixed-precision scaler if used, random states for all libraries/devices, sampler position and pending work |
| Evidence | Partial and complete metrics, stage timings, memory, logs, predictions, failures and figure inputs |
| Recovery | Relative file inventory, byte sizes, SHA-256 digests, required external inputs, regeneration procedure, restore order and last checked boundary |

Write a complete new snapshot before retiring a prior verified one. Copy to durable storage during long work and before leaving. Verify the destination copy by reading it back, checking sizes and SHA-256 against the source manifest and testing that required state can be loaded. Keep the manifest digest separately in the handoff. Record the verified step, not simply the most recent attempted step.

| Artifact state | Meaning |
|---|---|
| LOCAL-ONLY | Exists only on the current host. Treat as at risk. |
| DURABLY EXPORTED | Copied off the disposable host. Verification remains outstanding. |
| VERIFIED | Destination contents and required state passed the recorded checks. |
| LOST | No recoverable copy is known. Record affected IDs and the last usable earlier snapshot. |

## Restore on another machine

1. Compare checkout, handoff and any privately exported unsynced changes. Restore the matching source state without discarding unrelated local work. If the checkout has no recorded implementation, stop before looking for launch commands.
2. Set local roots and resolve the bundle by experiment and snapshot ID. Verify manifest digest, then each file before use. Obtain missing external data only under the approved procedure. Confirm revision, population, split, graph and transform identity.
3. Recreate the recorded profile and run the applicable [portability checks](TEST_PLAN.md#retrieval-protocol-and-recovery). Record runtime differences. A different GPU can change numerical behaviour and timing.
4. Resume at the last verified boundary only if state matches. Otherwise restore an earlier snapshot or regenerate the missing stage from recorded inputs. Link a restarted attempt to the original and disclose lost computation. If no durable destination exists, state the loss risk and the exact recomputation needed.
5. Reconcile counters, append new evidence and refresh the handoff. Do not claim bitwise replay without checking it.

## Compute accounting

RTX PRO 6000 Blackwell is the provisional planning reference. Estimate a budget from a measured end-to-end run on the stated configuration. Record actual model, device count, VRAM and peak use, precision, start and end times, stage durations and relevant CPU time on every host.

Track extraction, feature computation, graph construction, short trials, training, generation and evaluation separately. Sum GPU device-seconds divided by 3,600 for GPU-hours. Report CPU-only work and wall time separately. Charge shared work once in the actual ledger. Disclose reuse and allocation in each simulated strategy cost. Keep interrupted, failed and tuning costs visible.

Keep different GPU types in separate totals until D017 is resolved. Never scale by advertised throughput or copy a paper's runtime. If comparable timings are unavailable, mark the cost comparison unresolved.

## End of session

Update changed records according to the [ownership map](../README.md#where-each-record-lives). Preserve the latest observations, failures, artifact states, local versus remote revision and next reproducible step. On disposable hosts, verify that this updated handoff itself survives the session or disclose that it remains local.
