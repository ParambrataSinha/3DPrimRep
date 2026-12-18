# Handoff

This is the current operational checkpoint. Replace stale state here when a session ends. Preserve scientific history in [results](RESULTS.md) and freeze history in [preregistration](PREREGISTRATION.md).

## Current state

| Field | Last recorded state · 2026-12-18 UTC / 19 December IST |
|---|---|
| Last operation | [E-WP01-003](RESULTS.md#d009-b) passed in the working tree and a fresh offline environment. A02 measurement at 18:48 UTC. |
| Sprint clock | Day 1 · WP01 complete for the approved synthetic scope. WP02–WP05 unstarted. No running jobs or checkpoints. |
| Checkout | Local main without commits. Source, tests, documentation and results are local only. Researcher manages commits and pushes. No verified remote copy. |
| Scientific state | [D009-B](DECISIONS.md#d009-b) implemented. D009-C, real-data settings and selector decisions remain open. No freeze, training or GPU benchmark. |
| Host | macOS arm64, CPython 3.13.5. Rebuild the ignored environment from [instructions](../README.md#run-the-day-1-cpu-checks). |

## Next action

1. Begin [WP02](SPRINT_0.md#wp02) planning by resolving D003 declaration-audit evidence and D013 permitted census and split access with the researcher. Keep the synthetic frame guard separate from D002 real-executor tolerance and repair decisions. No real programs have been run.
2. Reproduce the [D009-B checks](../README.md#replay-empirical-p2) using the three evidence manifests. The D009-B report is deterministic in the tested environment. Check the noise digest and numerical tolerances if another host differs.
3. Preserve the local work before releasing a disposable machine. Follow the [restore procedure](GUIDELINES.md#restore-on-another-machine) if a durable bundle becomes available. No off-machine export has been verified.

## Artifact inventory

| Experiment / attempt | Snapshot and stage | Logical locator | SHA-256 of record | State | Last checked boundary | Recovery |
|---|---|---|---|---|---|---|
| E-WP01-001 A01/A02 | Day 1 CPU checks | [Results JSON](../results/E-WP01-001-day1.json) | `4d7c7784917e07edccb146c8b9f61be9ba6fd5efe9cb52ab567aa9a6f85ee872` | LOCAL-ONLY | Source files and properties matched on same host | No durable export verified. Loss of the working tree would lose source and records. Recreate the environment rather than copying it. |
| E-WP01-002 A01/A02 | Batch B scalar checks | [Results JSON](../results/E-WP01-002-batch-b.json) | `2296e79f8c3c6c225bff1f58a9218f326689841ccf01e36f07eb08b0476b47fd` | LOCAL-ONLY | Source and all recorded properties matched on same host | No durable export verified. Recover from a saved working tree. |
| E-WP01-003 A01/A02 | D009-B synthetic P2 | [Report](../results/E-WP01-003-d009b.json) and [manifest](../results/E-WP01-003-manifest.json) | `b15000884da158aab5eaf28655745661f2c5c5f4b0e0eabc1836603464542c66` | LOCAL-ONLY | Report bytes identical on same host | Manifest SHA-256 `7eafb10bc079eba81180e53556c7477e897bdcb5308c0d25101a61c3fad49fe1`. Recover from a saved working tree. |

## Session close checklist

- [ ] Record UTC time, host profile, source revision, working-tree changes and confirmed remote revision separately.
- [ ] Identify the last successful operation, any running job, latest experiment IDs, failure boundary and active work package.
- [ ] Reconcile completed stages, costs, logs, missing inputs and verified exports. State what would be lost if storage vanished now.
- [ ] Update the owning records for any changed tasks, evidence, approvals or freezes.
- [ ] Leave one concrete next action, its required inputs, blocking decisions and the exact resume command if a runnable stage exists.
