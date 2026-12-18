# Handoff

This is the current operational checkpoint. Replace stale state here when a session ends. Preserve scientific history in [results](RESULTS.md) and freeze history in [preregistration](PREREGISTRATION.md).

## Current state

| Field | Last recorded state · 2026-12-18 UTC / 19 December IST |
|---|---|
| Last operation | [E-WP02-002](RESULTS.md#batch-d) and [E-WP02-003](RESULTS.md#declaration-audit) passed same-host replay and provenance verification on 18 December UTC. |
| Sprint clock | Day 1 · WP01 and WP02 complete for approved scope. WP03–WP05 unstarted. No active job or model checkpoint. |
| Checkout | Main and cached origin/main both `1dbe6ae62229e537af78408ddab9ac6681015c48` with WP01 committed. Remote unverified. All WP02 changes local and uncommitted. Researcher manages Git. |
| Scientific state | [D002-D and D004-A](DECISIONS.md#batch-d) implemented. Dataset and partitions locked. W15 passed narrowly, with weak flattened agreement. D001 pilot roster pending. No F01/F02 or GPU work. |
| Host | macOS arm64 M4, Python 3.13.5. See [WP02 profile](../README.md#replay-the-wp02-structural-census). |

## Next action

1. Discuss D011 shortlist settings and the remaining D008/D013 graph and evaluation conventions before [WP03](SPRINT_0.md#wp03). Retain the full eligible population and frozen splits. No predictor definition, pilot allocation or transfer decision follows from W15.
2. For verification, after setting the [replay variables](../README.md#verify-batch-d-and-the-declaration-audit), run `"$P" -m primrep.verify_d "$D" "$H"`. Keep the sealed labels for audit replay. Do not reannotate after exposure to results.
3. No private off-machine destination is verified. Losing this disk risks all WP02 work, including the unique assessment record. Follow [recovery guidance](GUIDELINES.md#restore-on-another-machine) before moving hosts.

## Artifact inventory

| Experiment / attempt | Snapshot and stage | Logical locator | SHA-256 of record | State | Last checked boundary | Recovery |
|---|---|---|---|---|---|---|
| E-WP01-001 A01/A02 | Day 1 CPU checks | [Results JSON](../results/E-WP01-001-day1.json) | `4d7c7784917e07edccb146c8b9f61be9ba6fd5efe9cb52ab567aa9a6f85ee872` | LOCAL-ONLY | Source files and properties matched on same host | Recover from the WP01 commit above. Recreate the environment. |
| E-WP01-002 A01/A02 | Batch B scalar checks | [Results JSON](../results/E-WP01-002-batch-b.json) | `2296e79f8c3c6c225bff1f58a9218f326689841ccf01e36f07eb08b0476b47fd` | LOCAL-ONLY | Source and all recorded properties matched on same host | Recover from the WP01 commit above. |
| E-WP01-003 A01/A02 | D009-B synthetic P2 | [Report](../results/E-WP01-003-d009b.json) and [manifest](../results/E-WP01-003-manifest.json) | `b15000884da158aab5eaf28655745661f2c5c5f4b0e0eabc1836603464542c66` | LOCAL-ONLY | Report bytes identical on same host | Manifest SHA-256 `7eafb10bc079eba81180e53556c7477e897bdcb5308c0d25101a61c3fad49fe1`. Recover from the WP01 commit above. |
| E-WP02-001 A03 | Aggregate and replay metadata | [Report](../results/E-WP02-001-structural.json) and [manifest](../results/E-WP02-001-manifest.json) | `0ad185088966a88a1195bb4e31437122f5ea38222dee474bc308d04bd1b62010` | LOCAL-ONLY | Recomputed from all raw files on this host | Manifest SHA-256 `74cf91bda0f3fb9191bfb82833cfe224a625c37dcbd1349ea9f71bd64efb2afa`. Preserve source and tests with the records. |
| E-WP02-001 A03 | Private provisional manifest and 11,922 compressed records | `artifacts/wp02/census-v1/provisional.json` | `9561428ffc70d0fd9f734f6a362db274a92042ff1f23d1125e1c57c9777dffeb` | LOCAL-ONLY | Every source reused, checksums matched. 23,104,907 compressed record bytes | Regenerate with pinned inputs if lost. Earlier `artifacts/wp02/census` is incomplete and cannot be resumed with A03 code. |

| E-WP02-002 A01 | Batch D canonical build and checks | [Aggregate](../results/E-WP02-002-canonical.json) | `d50613745cb6163e9bbd034819e251226be0b5537deca03f59a3689a6d3e8d7a` | LOCAL-ONLY | Rebuilt from census and byte-compared on same host | [Shared run manifest](../results/E-WP02-batch-d-manifest.json) SHA-256 `f9fb2f6121fbd7e85050e485dff426eb4dc8225af7d462fd124d1fc6a005bc4f` |
| E-WP02-002 A01 | Canonical files, partitions and development exclusions | `artifacts/wp02/canonical-v1/dataset.json` | `274a5716916ead649adc2fee021f9af77cc6603394af165becc96c8570c463b8` | LOCAL-ONLY | 11,922 records checked | Restore archive or rebuild from registered census bytes. |
| E-WP02-003 A01 | W15 | [Audit aggregate](../results/E-WP02-003-audit.json) | `0f332e3a1be167a591b98649c4147ddf5a23d32d28f2963e0671066726e9bb26` | LOCAL-ONLY | Replay and independent recount on this host | Preserve `artifacts/wp02/audit-v1/` including labels.json. Original visual answers cannot be recovered from the aggregate alone. |

### Private recovery

`artifacts/wp02/WP02-private-v1.zip` is a local snapshot of source, documentation, small reports, tests, requirements, census-v1, canonical-v1 and audit-v1. Its companion .sha256 file identifies the archive. It excludes environments, redundant replays and the upstream checkout. Keep private under D018. Verify the archive digest against a separately saved copy, then extract into an empty directory and verify every file against the enclosed inventory. Use the [pinned setup](../README.md#replay-the-wp02-structural-census) for the runtime and upstream source. From that root verify the registered records and score the sealed answers. Avoid re-executing raw programs on a routine restore. A new extraction is necessary only when the census cannot be restored or an independent run is intended.

## Session close checklist

- [ ] Record UTC time, host profile, source revision, working-tree changes and confirmed remote revision separately.
- [ ] Identify the last successful operation, any running job, latest experiment IDs, failure boundary and active work package.
- [ ] Reconcile completed stages, costs, logs, missing inputs and verified exports. State what would be lost if storage vanished now.
- [ ] Update the owning records for any changed tasks, evidence, approvals or freezes.
- [ ] Leave one concrete next action, its required inputs, blocking decisions and the exact resume command if a runnable stage exists.
