# Handoff

This is the current operational checkpoint. Replace stale state here when a session ends. Preserve scientific history in [results](RESULTS.md) and freeze history in [preregistration](PREREGISTRATION.md).

## Current state

| Field | Last recorded state · 19 December 2026 UTC |
|---|---|
| Last operation | [Batch L](RESULTS.md#batch-l) CPU scoring completed 13:08:56 UTC and passed independent recount. No active jobs. |
| Sprint clock | [Day 2 of 14](SPRINT_0.md#progress). WP01–WP03 measurements complete. F01 open. Target 20 December. WP04–WP05 unstarted. |
| Checkout | Main and cached origin/main both `e1a828efb81f50b350c00abcd5fc60e7f2b0d167` with WP02 committed. Remote unverified. WP03 changes remain uncommitted. Researcher manages Git. |
| Scientific state | Batch J graph unchanged. Batch K and L results available. All four empirical warnings at t=0.7. No selector, prediction freezes or training. |
| Host | macOS arm64 M4, Python 3.13.5. |

## Next action

Review D012 and remaining D013–D016 for F01 and the timed benchmark. Ask the researcher before any GPU use. Keep D017 and D018 pending. No confirmed off-machine copy. Preserve WP02 and WP03 privately before moving hosts. Git alone cannot restore model inputs.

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
| E-WP03-001 A01 | Retrieval, ties, stability and failure | [Aggregate](../results/E-WP03-001-retrieval.json) | `ce0e17397dbfbe8670997d4b996c9ab1e8fa8e9b1c9fe4c3bf0aae743c0b187c` | LOCAL-ONLY | Locked panel and distance recount | [Manifest](../results/E-WP03-001-manifest.json) SHA-256 `1f8734ab7c98622902c148a2ed1222db2b0f1cf0fb64a321d9e020e531c9b3d9` |
| E-WP03-001 A01 | Frozen panels, features and distance chunks | `artifacts/wp03/chairs-full-v1/prepared.json` | `f8e4cbc2ba8af9608b52e048c6f8b9f2995bd5f49e8c175ee858eebf92cf62ee` | LOCAL-ONLY | Preparation reproduced byte for byte | Preserve the full staged directory. No graph. |
| E-WP03-003 A01 | Sampling and stability | [Aggregate](../results/E-WP03-003-stability.json) | `79ec1946708c65a42f703763d4049ffbb11c472af4b6cfe2fd80d73495dbf76d` | LOCAL-ONLY | Dense recomputation of 160 paired edges | [Manifest](../results/E-WP03-003-manifest.json) SHA-256 `de4eb679566326c308f5f8d5d8c925a011a883a6247ab70da1e60a912435f1ec` |
| E-WP03-003 A01 | Panel, point cloud, chunks and verdict | `artifacts/wp03/chairs-full-v2/stability.json` | `f0dc88718c1395315a6541a55893c72f07690b8bc97ac1b447861bd6f84e25a5` | LOCAL-ONLY | Same-host cached restart matched | Restore both WP03 stage directories from v2. |
| E-WP03-004 A01 | Sampling and stability | [Aggregate](../results/E-WP03-004-stability.json) | `f10e0206a172ce2e390e26d879f3568101c629b68458bdf05f7547cc988d687e` | LOCAL-ONLY | Dense recomputation of all original pairs | [Manifest](../results/E-WP03-004-manifest.json) SHA-256 `acb621c36d59d94e182bba3dff20bfbd75ba076790974bda090632a749b4bbbe` |
| E-WP03-004 A01 | Cloud, face usage, chunks and verdict | `artifacts/wp03/chairs-full-v3/stability.json` | `016ce0e6d4ae3debfce5cc6f448dc53a7832eee3d2da104ca1f0f8ff8d758100` | LOCAL-ONLY | All chunks reused and verdict matched | Restore all three WP03 stage directories from v3. |
| E-WP03-005 A01 | H2 and H3 | [Aggregate](../results/E-WP03-005-surface.json) | `c4e11713eac43a3afc5f3f8d421d7a12328950962ae27098515a9d54c29f9549` | LOCAL-ONLY | Six-face recount | [Manifest](../results/E-WP03-005-manifest.json) SHA-256 `477a0453e62ab79caafd0407c8c9603106c49d96c8256462a5ffbc6f01a3facc` |
| E-WP03-005 A01 | Matched evidence and dual-budget cache | `artifacts/wp03/surface-v1/h3.json` | `0de23f37d1a5254f372b7e75b06af8f7541b2c78de63bde8fb7852418c2191f8` | LOCAL-ONLY | Replayed all chunks | Restore v4. |
| E-WP03-006 A01 | Calibration and confirmation | [Aggregate](../results/E-WP03-006-retrieval.json) | `782bdc4cb8f6a151d2f76cf4b5853426704413978340d249e4cf4b87e6416f1f` | LOCAL-ONLY | Independent recount | [Manifest](../results/E-WP03-006-manifest.json) SHA-256 `90c72f653a5216483d6d446e43afa0ada2ceeca0cd43b3cf7468144806d3ea48` |
| E-WP03-006 A01 | PS retrieval evidence | `artifacts/wp03/retrieval-v1/confirmation.json` | `624475d3f9c3fd6730ab3358943507989daf3fd5611834e70de4fa2838aa05b5` | LOCAL-ONLY | Isolated replay matched | Restore v5. No graph. |
| E-WP03-007 A01 | Fixed-512 validation | [Aggregate](../results/E-WP03-007-retrieval.json) | `4fb65d3d129dacff5532c1709c89bbb26168cf4ee6bf80daad93ea453c4f18c3` | LOCAL-ONLY | Independent recount | [Manifest](../results/E-WP03-007-manifest.json) SHA-256 `a9aef259488dde9e489d69630935b17337b07d0ea9ebd182b0461b256266dd24` |
| E-WP03-007 A01 | Chair graph and PS chunks | `artifacts/wp03/retrieval-v2/graph.npz` | `c50b930180aa488944d1de980220f363148f5a474a362bc81368a9e6b7eb4561` | LOCAL-ONLY | All rows checked and graph rebuilt byte for byte | Restore v6 including parent stages. |
| E-WP03-002 K A01 | CPU P1 and P3 | [Report](../results/E-WP03-002-batch-k.json) | `a80163fff81e03bfaff753682c34f16159a016d2d3672cbf0efcbfe7e45ad9cf` | LOCAL-ONLY | Independent recount and tests | [Manifest](../results/E-WP03-002-batch-k-manifest.json) SHA-256 `17147e60ba984888ed621d2a4a3734b4444a31ec6d36a1036302d99c8d20cc36` |
| E-WP03-002 L A01 | Real P2 | [Report](../results/E-WP03-002-batch-l.json) | `c39e77bd5e7014b7e181fba627056bf66a01f685186a31a00d6a8480e941d234` | LOCAL-ONLY | Direct and paired checks | [Manifest](../results/E-WP03-002-batch-l-manifest.json) SHA-256 `8135e52d60c5b71fd9181dad711b0e653fd4dc0b4fa85845adf192b91cac8c10` |

### WP03 recovery

Use `artifacts/wp03/WP03-private-v8.zip` and its .sha256 companion for [Batch L](../README.md#verify-wp03-batch-l). Includes v7 inputs plus chairs-l-v1. SHA-256 `64f15b6a5c2c171b3b67ae4c7f4c19b0e71ede1ac985bdd9283794f47a506f69`. All 6,694 inventory entries verified on isolated same-host restore. Replay, restart and independent audit passed. This audit entry postdates the enclosed handoff. Verify archive and inventory before replay. Preserve private arrays and split outside Git. WP02 is still required for the full validation corpus.

Use `artifacts/wp03/WP03-private-v7.zip` and its .sha256 companion for [Batch K](../README.md#verify-wp03-batch-k). Includes v6 inputs plus chairs-k-v1. Archive SHA-256 `ea0a57ed64d96f30f4140d34575031239bead2f19da035637bcadaf7459e48f1`. All 6,670 inventory entries checked on isolated same-host restore. Replay, restart and recount passed. No off-host copy verified. This post-export audit entry supersedes the enclosed handoff. Verify inventory before replay. The private arrays use Batch J group order. Keep WP02 separately for validation records.

Use `artifacts/wp03/WP03-private-v6.zip` with its .sha256 companion for [Batch J](../README.md#verify-wp03-batch-j). Includes v5 inputs plus retrieval-v2. Verify digest and enclosed inventory before use. Retain privately under D018.

Use `artifacts/wp03/WP03-private-v5.zip` with its .sha256 companion for [Batch I](../README.md#verify-wp03-batch-i). Includes v4 inputs and retrieval-v1. Verify the digest and inventory as below. Keep private under D018.

Use `artifacts/wp03/WP03-private-v4.zip` and its .sha256 companion for [Batch H](../README.md#verify-wp03-batch-h). Includes v3 inputs plus surface-v1. Check the archive and enclosed inventory as below. Keep private under D018.

Use `artifacts/wp03/WP03-private-v3.zip` and its .sha256 companion for [Batch G](../README.md#verify-wp03-batch-g). This snapshot includes the three WP03 attempts and the same restricted WP02 inputs as v1. Follow the verification procedure below. Keep the digest separately and check the inventory before running the verifier. A same-host snapshot is vulnerable to disk loss.

Use `artifacts/wp03/WP03-private-v2.zip` and its .sha256 companion for [Batch F](../README.md#verify-wp03-batch-f). It includes both attempts and the same restricted WP02 inputs as v1. Apply the checks below before use. A local read-back does not establish off-machine recovery.

`artifacts/wp03/WP03-private-v1.zip` and its .sha256 companion are local. Verify the digest separately, extract into an empty directory and check the enclosed WP03-inventory.json. The snapshot contains the working source, docs, tests, reports, WP03 inputs and cached evidence. Its WP02 directory contains the locked metadata and internal training chair records only. Use the WP02 snapshot for a full corpus restore. Recreate the minimal environment and follow the [recount](../README.md#verify-wp03-batch-e). Keep all private material outside Git under D018.

### Private recovery

`artifacts/wp02/WP02-private-v1.zip` is a local snapshot of source, documentation, small reports, tests, requirements, census-v1, canonical-v1 and audit-v1. Its companion .sha256 file identifies the archive. It excludes environments, redundant replays and the upstream checkout. Keep private under D018. Verify the archive digest against a separately saved copy, then extract into an empty directory and verify every file against the enclosed inventory. Use the [pinned setup](../README.md#replay-the-wp02-structural-census) for the runtime and upstream source. From that root verify the registered records and score the sealed answers. Avoid re-executing raw programs on a routine restore. A new extraction is necessary only when the census cannot be restored or an independent run is intended.

## Session close checklist

- [ ] Record UTC time, host profile, source revision, working-tree changes and confirmed remote revision separately.
- [ ] Identify the last successful operation, any running job, latest experiment IDs, failure boundary and active work package.
- [ ] Reconcile completed stages, costs, logs, missing inputs and verified exports. State what would be lost if storage vanished now.
- [ ] Update the owning records for any changed tasks, evidence, approvals or freezes.
- [ ] Leave one concrete next action, its required inputs, blocking decisions and the exact resume command if a runnable stage exists.
