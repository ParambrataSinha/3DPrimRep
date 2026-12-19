# Sprint 0 results

**WP03 graph verified · fixed 512 passed confirmation. P1, P2 and P3 measured.** No pilot ranking, model timing, generative quality or model uncertainty has been measured. Fixture expectations and published numbers are kept outside this ledger.

## Experiment index

Use `E-WPnn-xxx` with a permanent three-digit sequence per [work package](SPRINT_0.md). Reserve the IDs below. Append new IDs for additional experiments, including controls that need separate configurations. Distinguish attempts within the same experiment with a suffix such as `-A01`. A resumed checkpoint retains the experiment ID. A materially changed configuration receives a new linked ID.

| Reserved ID | Intended evidence | Status |
|---|---|---|
| [E-WP01-001](#day-1) | Analytic reference and synthetic geometry | Batch A passed |
| [E-WP01-002](#batch-b) | Scalar order, ties, distortion and slot consistency | Batch B passed · empirical P2 remains outside this batch |
| [E-WP01-003](#d009-b) | Held-out empirical P2 and sign-group support | D009-B passed · T03 complete for synthetic scope |
| [E-WP02-001](#structural-census) | Census and lineage | Complete · follow-up E-WP02-002 and E-WP02-003 |
| [E-WP02-002](#batch-d) | Batch D geometry, partitions and capacity | Complete · verified on same host |
| [E-WP02-003](#declaration-audit) | W15 blinded chair declaration audit | Primary gate passed · flattened proxy weak |
| [E-WP03-001](#batch-e) | Batch E retrieval validation and scalar gaps | FAILED CONFIRMATION · graph blocked |
| [E-WP03-002](#batch-k) | Training chair predictors | K · P1 and P3 verified, [L · P2 verified](#batch-l) |
| E-WP03-003 | Batch F sampling stability and conditional retrieval | FAILED S3 · confirmation unused |
| [E-WP03-004](#batch-g) | Batch G bounded sampling diagnostic | FAILED S3 · stopped for review |
| [E-WP03-005](#batch-h) | Batch H surface validation | PASSED PANEL · adoption pending |
| [E-WP03-006](#batch-i) | Batch I retrieval | FAILED CONFIRMATION · graph blocked |
| [E-WP03-007](#batch-j) | Batch J fixed 512 | PASSED · graph verified |
| E-WP04-001 | End-to-end timing and memory | UNSTARTED |
| E-WP04-002 | Padding control | UNSTARTED |
| E-WP04-003 | Sorted versus fixed random | UNSTARTED |
| E-WP04-004 | No-index-embedding control | UNSTARTED |

### Chairs pilot

A, B and C are placeholders for candidate rules. Columns denote paired seed positions. Bind rows and columns in [F01](PREREGISTRATION.md#f01) before training. No ordering, seed value or dataset size is assigned here.

| Rule | Paired seed 1 | Paired seed 2 | Paired seed 3 |
|---|---|---|---|
| A | E-WP05-001 · UNSTARTED | E-WP05-002 · UNSTARTED | E-WP05-003 · UNSTARTED |
| B | E-WP05-004 · UNSTARTED | E-WP05-005 · UNSTARTED | E-WP05-006 · UNSTARTED |
| C | E-WP05-007 · UNSTARTED | E-WP05-008 · UNSTARTED | E-WP05-009 · UNSTARTED |

The index is a navigation aid. Update statuses and link to the dated entries below. Preserve the append-only history of observations, corrections and unsuccessful attempts. Use “unavailable” with a reason for missing values. Zero is a measurement.

## Entry template

Copy this block into the chronological log for each attempt or linked analysis. Use [evidence labels](GUIDELINES.md#evidence-and-review) and record which fields do not apply.

> **Experiment ID / attempt / UTC date / state**
>
> - **Question** — objective, hypothesis, expected direction, work package, decision revisions, freeze ID and digest or exploratory status.
> - **Reproduction** — source revision and dirty-state reference, configuration digest, command, dependency manifest, hardware and precision.
> - **Inputs** — dataset revision, category, split and pool hashes, shape counts and exclusions, representation, K, rule, transform, graph, training and evaluation seeds.
> - **Progress** — step, epoch, samples seen, checkpoint, elapsed wall time, peak memory, stage-level CPU time and GPU-hours by device, shared work and failed attempts.
> - **Measurements** — metric protocol, raw values, test IDs and residuals, target reached or unachieved, cost to target, table or figure inputs.
> - **Training uncertainty** — per-seed values, paired differences, spread and any missing pairs.
> - **Evaluation uncertainty** — resampling unit, pairing, repetitions, seed, interval method and bounds conditional on the checkpoint.
> - **Artifacts** — snapshot ID, private logical locator, manifest digest, verified boundary at recording and [current inventory](HANDOFF.md#artifact-inventory).
> - **Interpretation** — observations, derived quantities, limitations, contradictory evidence, failure cause or competing explanations.
> - **Follow-up** — deviations, reproduction status, reviewer or self-check, next action and linked entry for any correction.

## Chronological log

### Day 1

**E-WP01-001 · 2026-12-18 UTC · A01 and A02 · measured, synthetic only**

**Question.** Do the controlled analytic quantities match independent numerical calculations, and do equivalent encodings preserve geometry? These are correctness checks under [Batch A](DECISIONS.md#batch-a) and the [declared tolerances](TEST_PLAN.md#batch-a-numerical-checks). Neither F01 nor F02 applies. No comparative training outcomes exist.

**Reproduction.** Local main without commits, macOS 27.3 arm64, CPython 3.13.5, uv 0.8.13. Two offline environments from [pinned CPU dependencies](../requirements-day1.txt). The [machine-readable record](../results/E-WP01-001-day1.json) includes package versions, per-file digests, full residual sequences and both attempts. The source manifest SHA-256 is `74a67027663821bb1aae100f85162ba8e1130cfd54394ec8bd766c53f43b4a15`. To reconstruct it, sort the listed relative paths, concatenate each lowercase SHA-256, two spaces, path and LF, then hash the UTF-8 bytes.

Run from the root using the [setup instructions](../README.md#run-the-day-1-cpu-checks). To capture measurements in a private temporary directory, run the command below with an existing output directory substituted for `$TMPDIR`. The JUnit output includes machine identity. Retain only the portable measurements in Git.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -o junit_family=legacy --junitxml="$TMPDIR/day1.xml"
```

**Derived checks.** At the origin the two posterior weights are equal, giving mean zero and mean squared velocity (4 + 4)/2 = 4. Substituting t = 0.98 into the wall derivative yields 30,625 J² − 50. The numerical derivative separately uses posterior velocities from both sides of zero.

| Fixture | Measurements from both attempts | Verdict |
|---|---|---|
| T01 | Conditional velocity variance 4.0, absolute error 0 | Pass |
| T02, J = 1 | Final slope 30,574.994016 versus 30,575. Relative error 1.96e-7 | Pass |
| T02, J = 2 | Final slope 122,449.904257 versus 122,450. Relative error 7.82e-7 | Pass |
| T03 | At δ = −1/1024, 0 and +1/1024, fixed centres and seat, correct volumes and leg contact | Geometry only. Ordering and predictor claims untested |
| T04 | 24 representations each of scalene, equal-pair and cubic boxes. Worst error after decoding was 1.58e-16 or less relative to longest side. Exact orientation tie and invalid-frame tests passed. | Pass for synthetic frames |
| T16 | Numerical integrals agreed with closed forms to within 3e-16 relative error for nonzero spectra. All-zero spectrum gave zero. Doubling input scale doubled the integral. Shared statistics, permutation reuse, constant channels, group weights, masks and float32 storage passed. | Pass for synthetic scope |

| Attempt | Start UTC | Checks | Wall seconds | CPU seconds, user + system | Peak resident memory |
|---|---|---|---:|---:|---|
| A01 · worktree | 18:28:14 | 17 passed | 8.97 | 1.24 + 0.18 | Unavailable. The sandbox denied a timing utility's system query. |
| A02 · isolated copy | 18:28:45 | 17 passed | 8.10 | 1.38 + 0.19 | 110,084,096 bytes via child-process resource accounting |

**Interpretation.** All recorded numerical properties matched in a separate directory with a fresh environment on the same host. This is a self-check. It does not establish T15, real-executor frame quality or predictive validity. Both runs used deterministic inputs, float64 reference calculations and float32 storage. No data split, training or evaluation seeds, resampling, GPU-hours or target crossing apply. No failed tests or protocol deviations. Continue T03 after dependent approvals. The [handoff](HANDOFF.md#artifact-inventory) tracks the only portable evidence record.

### Batch B

**E-WP01-002 · 2026-12-18 UTC (19 December IST) · A01 and A02 · measured, synthetic only**

**Question.** Does distortion increase as the two legs trade volume rank, while a consistent spatial assignment stays bounded? Does geometric slot consistency detect the positional swap? This is a correctness test under [Batch B](DECISIONS.md#batch-b), independent of F01 and F02. No pilot ranking is inferred.

**Inputs and reproduction.** The [test specification](TEST_PLAN.md#batch-b-numerical-checks) defines the ten-chair sweep, separate equality case, controls and tolerances. The [fixture tests](../tests/test_batch_b.py) used a single Batch A fit over 30 real rows, three real slots per chair and 24 corners per shape. Width standard deviation was 0.8250630262. No split, stochastic seed, graph, training or held-out evaluation applies. CPU only, float64 reference. The [portable record](../results/E-WP01-002-batch-b.json) includes all per-rule ratios, primary tie fractions, component dispersions, checksums and timings. Source manifest SHA-256 is `undefined` using the Day 1 convention above. All Batch A inputs retained their original hashes.

| Absolute δ | Common corner CD | P1 volume | P1 x, y and z individually |
|---:|---:|---:|---:|
| 1/128 | 0.02083333 | 96 | 2.968852 |
| 1/256 | 0.01041667 | 192 | 2.968852 |
| 1/512 | 0.00520833 | 384 | 2.968852 |
| 1/1024 | 0.00260417 | 768 | 2.968852 |
| 1/2048 | 0.00130208 | 1,536 | 2.968852 |

Each rule had five defined pairs, zero zero-distance cases and ten observations per slot. Median and 95th percentile P1 were 384 and 1,382.4 for volume, and 2.968852 for both statistics for each spatial rule. These are summaries of the chosen perturbation grid. Separate duplicate checks distinguished agreement and disagreement at zero distance and kept both out of ratio summaries.

| Rule | Exact primary gaps | Near gaps | Overall P3 | Centre P3 | Length P3 |
|---|---:|---:|---:|---:|---:|
| Volume | 0% | 0% | 0.799978 | 0.500000 | 0.999963 |
| X | 0% | 0% | 0.999949 | 1.000000 | 0.999915 |
| Y | 50% | 0% | 0.999949 | 1.000000 | 0.999915 |
| Z | 100% | 0% | 0.999949 | 1.000000 | 0.999915 |

Primary fractions above cover the ten nonzero chairs, two adjacent gaps each. Rotation P3 is undefined because the frames are constant. Global dispersion was 50 within tolerance for every rule. The isolated one-coordinate oracle gave 1 for stable slots and 0 for a swap. Empty and singleton slots were flagged and adding masked slots left the score unchanged.

**Interpretation.** For volume, the representation distance stayed at 2 as the shape distance halved. The centre component exposed the swap even though the length component slightly favoured volume. Every z primary key tied, yet the x fallback kept slots stable. Conversely, the smallest nonzero leg gap in this sweep is 2/129 (about 1.55%), so the 1% flag missed all five crossings. The separate 1/4096 and exact-equality fixtures verified near and exact detection. A single-shape gap and a change of rank across shapes answer different questions. Keep the approved threshold for the synthetic check only. The three spatial views here differ at most by fixed slot permutations. They are not three independent validations.

**Self-check.** Ran the full Day 1 pytest command on macOS arm64 with the same pinned dependencies and a fresh offline environment for the second run. All 36 tests passed in both attempts (17 existing, 19 new). Every recorded numerical property matched, including earlier Batch A values. No test failed. No GPU-hours, training-seed spread or evaluation intervals apply. Cross-host verification and independent review remain outstanding.

| Attempt | Start UTC | Wall seconds | CPU seconds, user + system | Peak resident bytes |
|---|---|---:|---:|---:|
| A01 · local main, no commits | 18:37:17 | 1.08 | 0.769 + 0.077 | 110,379,008 |
| A02 · separate source copy, same host | 18:37:36 | 8.74 | 1.354 + 0.172 | 109,674,496 |

See the [handoff](HANDOFF.md#artifact-inventory) for local recovery status. Next open WP01 check is the empirical P2 toy under D009.

**Record correction · 2026-12-18 UTC.** The Batch B Markdown entry above printed an undefined source digest. The original JSON field was intact. Recomputed all listed hashes before D009-B and verified the source manifest SHA-256 as `71d2697d46907461b2e059d75f5a7eb140a703e6b415355b7ba3a4d568a6352c`. Measurements are unchanged.

### D009-B

**E-WP01-003 · 2026-12-18 UTC (19 December IST) · A01 and A02 · measured, synthetic only**

**Question.** Does the finite posterior match analytical and direct covariance calculations? Can reference concentration conceal loss of support across the ordering boundary? No ordering rank was required. This is a WP01 validation outside F01 and F02. See the [approved protocol](TECHNICAL_SPEC.md#empirical-p2) and [E1–E20](TEST_PLAN.md#d009-b-checks).

**Reproduction.** Follow the [replay commands](../README.md#replay-empirical-p2). The [raw report](../results/E-WP01-003-d009b.json) contains all per-query estimates, fitted statistics, paired differences for all six pairs, Gaussian comparisons, support summaries and checksums. The [manifest](../results/E-WP01-003-manifest.json) records the environment, source, tests, timings and report digest. Input manifest SHA-256 is `25dc3c37095484c28e4f8d6a6fb54c4d59717e5e8cfaead455f6331c2e903e46` under the Day 1 convention. No commits existed. The full suite and the standalone measurement were run in the working tree and in an isolated copy with fresh offline dependencies on the same Mac.

Ten reference and eight disjoint query chairs, 36 geometry coordinates, 256 paired draws per query, five times and four rules resulted in 40,960 observations per measurement run. Seed 20261219. All observations were retained. The 0 and 0.95 checks were isolated fixtures. No data downloads or GPU use.

**Measured total conditional velocity variance.** Each displayed spatial value represents each of X, Y and Z separately. They agree within tolerance under paired noise. The ± values are one Monte Carlo standard error conditional on the eight fixed query shapes. The standard errors for the paired differences also appear in the report.

| Time | Empirical volume ± SE | Gaussian volume | Empirical spatial | Gaussian spatial | Paired volume minus X ± SE |
|---:|---:|---:|---:|---:|---:|
| 0.3 | 1.72006 ± 0.00779 | 1.72436 | 0.000520 | 0.000520 | 1.71954 ± 0.00779 |
| 0.4 | 1.89560 ± 0.01715 | 1.92339 | 0.000708 | 0.000708 | 1.89490 ± 0.01715 |
| 0.5 | 1.83078 ± 0.03016 | 2.00044 | 0.001019 | 0.001019 | 1.82977 ± 0.03016 |
| 0.6 | 1.25064 ± 0.03992 | 1.92377 | 0.001592 | 0.001592 | 1.24904 ± 0.03992 |
| 0.7 | 0.37536 ± 0.03463 | 1.72537 | 0.002827 | 0.002827 | 0.37253 ± 0.03463 |

Spatial empirical SE was below 4e-10 at every time. Spatial Gaussian and empirical columns agree at the precision shown. The separate full-time Gaussian integral was 1.587359 for volume and 0.025073 for each spatial rule. The empirical grid was not integrated.

**Reference support.** Minority mass is the average of the smaller sign-group probability per observation. Taking the minimum after averaging across balanced query signs would hide the effect.

| Time | Volume mean ESS | Volume mean maximum weight | Volume minority mass | X minority mass |
|---:|---:|---:|---:|---:|
| 0.3 | 8.809 | 0.134 | 33.53% | 49.79% |
| 0.4 | 7.914 | 0.150 | 25.52% | 49.67% |
| 0.5 | 6.846 | 0.170 | 16.22% | 49.51% |
| 0.6 | 5.758 | 0.190 | 6.72% | 49.26% |
| 0.7 | 5.126 | 0.203 | 1.14% | 48.85% |

**Interpretation.** Neither single-reference flag fired anywhere in the main grid. At 0.7 the volume posterior still spread over roughly five references, yet most mass lay on one side of the leg swap for a typical draw. This is consistent with resolving the ordering group while retaining uncertainty within it. The Gaussian estimate and the held-out finite-prior estimate separate most strongly here. They use different assumptions and averaging distributions. This fixture alone cannot establish population bias, real-chair support or generative performance. Sign labels appeared only in the diagnostic. There is no approved real-data analogue.

| Attempt | UTC start | Full suite wall s | Measurement wall s | Measurement CPU s, user + system | Measurement peak bytes |
|---|---|---:|---:|---:|---:|
| A01 · working tree | 18:47:52 | 1.284 | 0.593 | 0.550 + 0.040 | 105,594,880 |
| A02 · isolated replay | 18:48:08 | 8.370 | 0.592 | 0.546 + 0.043 | 105,627,648 |

**Self-check.** All 57 tests passed in both environments, including E1–E20 and the conditional error check. No failures or deviations. The measurement JSON was byte-identical. WP01 synthetic acceptance is complete. Cross-host reproduction, independent review, training variation and held-out generative quality remain untested. See [handoff](HANDOFF.md#artifact-inventory). D009-C and D012 remain pending.

### Structural census

**E-WP02-001 · 2026-12-18 UTC / 19 December IST · structural stage complete.** [Batch C](DECISIONS.md#batch-c) tests whether the pinned hierarchy can be traced without changing emitted cuboids. No F01 or F02. Canonicalisation, final eligibility, scoring the declaration audit and key comparisons remain unstarted.

**Reproduction.** Uncommitted WP02 files over `1dbe6ae62229e537af78408ddab9ac6681015c48`. The [run manifest](../results/E-WP02-001-manifest.json) records source and output hashes, settings and packages. The [aggregate](../results/E-WP02-001-structural.json) includes full histograms, partition maxima, depth and symmetry counts, pool and input hashes. [CPU commands](../README.md#replay-the-wp02-structural-census) use ShapeAssembly `cc22bd84afb65e8e37c7d14bebd9a4a629b5d943`, macOS 27.3 arm64, Apple M4 (10 CPUs, 16 GiB), Python 3.13.5, torch 2.15.0, faiss-cpu 1.16.1 and NumPy 2.5.5. Native float32 geometry, float64 diagnostics.

**Attempts.** A01 stopped at import with conflicting OpenMP runtimes. Selected the torch library directory for this process. A02 stopped in preflight on the upstream removed NumPy float alias. Restored its original Python float meaning only in the loaded executor for both traces and controls. Kept the partial header and inventory separate. No upstream file edits. A03 passed preflight in a new root. With three single-thread workers the run command reached its final record in 25.90 s including inventory, excluding separate parity and aggregation. Peak RSS, CPU-seconds, failed-attempt and separate stage timings unavailable because they were not instrumented. Zero GPU-hours. No training, evaluation or model-based uncertainty applies to an exhaustive count.

**Measured · W01–W12, W17.** The upstream lists and files agreed ID by ID. No missing or unlisted inputs, parse, execution or diagnostic failures, invalid or negative frames, or exclusions. Every source was measured. No automatic frame correction, truncation, deduplication or final acceptance.

| Category | Programs | Leaves | Median | p95 | p99 | Maximum | Programs above 12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Chairs | 3,835 | 36,991 | 9 | 16 | 23 | 51 | 783 |
| Tables | 6,536 | 55,278 | 8 | 16 | 21 | 47 | 887 |
| Storage | 1,551 | 16,565 | 10 | 17 | 24 | 33 | 478 |

All 33 controls matched the native cuboids exactly in traversal order. Production reproduced all trace hashes. Chair 173 emitted six leaves, with executor indices [2,4,3,5,0,1] in declaration order. All 108,834 instance IDs were unique and every declaration view was a permutation. This checks mechanics only. No semantic conclusion follows.

**Measured · W13–W14.** [Provisional exact groups](TECHNICAL_SPEC.md#raw-census-interface) remained intact. No boundary quarantine. The last column is the original upstream validation split. Controls use upstream training only. Of the 33 development examples, 32 map to internal training and one to internal validation. Their only parity use was fixed structural checking. Exclude development groups from W15.

| Category | Groups | Groups with repeats | Internal training | Internal validation | Final held-out |
|---|---:|---:|---:|---:|---:|
| Chairs | 3,747 | 10 | 3,038 | 301 | 496 |
| Tables | 6,380 | 26 | 5,151 | 611 | 774 |
| Storage | 1,517 | 11 | 1,288 | 147 | 116 |

**Measured · internal training chairs only.** Of 29,355 leaves in 3,038 programs, 24,324 had Gram Frobenius error at most 1e-8. The other 5,031 came from 1,267 programs and fell in (1e-8, 1e-6]. Larger bands were empty. The maximum was 6.65344e-7. Maximum absolute determinant error was 3.94623e-7 and maximum axis norm error 3.23044e-7. A hypothetical nearest rotation moved a frame by at most 3.32672e-7 in Frobenius norm and a corresponding corner by at most 1.27295e-7 of the longest side. These measurements inform [D002 review](DECISIONS.md#census-review) only.

**Derived · D004.** 2,148 of 11,922 programs exceed 12 leaves. Across chairs the empty fraction at 51 slots is 1 − 36,991 / (3,835 × 51) = 81.09%. A hypothetical 32-slot limit with whole-shape exclusion would omit two training chairs and leave 69.91% empty slots. At 24 the corresponding counts are 13 training and one internal validation omission with 60.11% empty slots. These are arithmetic scenarios from the histogram, with no model timing or masking assumptions.

**Recovery · W16.** Restart reached the last record in 3.70 s, reused 11,922 and wrote zero. Rebuilding the provisional manifest and summary matched saved bytes. The expanded suite passed 66 tests here and in an isolated source copy on the same host using the same environment and records. Day 1 alone passed 62 with four upstream checks skipped. This was a self-check. A second machine and a second independent full extraction remain untested. See [inventory](HANDOFF.md#artifact-inventory). Await D002/D004 review before final grouping, freeze and W15.

### Batch D

**E-WP02-002 · A01 · 2026-12-18 UTC.** [Batch D](DECISIONS.md#batch-d) applied to E-WP02-001 A03 without re-execution. All 11,922 shapes and 108,834 instances passed. 97,745 frames stayed intact and 11,089 received bounded projection. No quarantine, dropped leaves, exclusions or membership changes across 11,644 groups. [Partition and dataset lock](PREREGISTRATION.md#wp02-dataset-lock-and-w15-execution). Capacities are 51 chairs, 47 tables and 33 storage. Same CPU profile, one process, 22.90 s wall, 21.03 s user, 1.80 s system, 156,499,968 bytes maximum RSS. No GPU or statistical sampling.

**Verification.** [Canonical report](../results/E-WP02-002-canonical.json) and [source, package and timing manifest](../results/E-WP02-batch-d-manifest.json) over uncommitted files at base `1dbe6ae62229e537af78408ddab9ac6681015c48`. Internal training chair maximum relative correction was 1.272952e-7 at the corners. Maximum independent two-column reconstruction error was 3.265362e-15 relative to longest side. The projection and encoding budgets were tested separately. Original raw fields and provenance agreed on all 11,922 rereads. Per-category occupancy, all 24 axis choices and idempotence passed. No fitted transforms or predictor comparisons.

| Category | K | Real slots | Empty slots | Empty fraction |
|---|---:|---:|---:|---:|
| Chairs | 51 | 36,991 | 158,594 | 81.09% |
| Tables | 47 | 55,278 | 251,914 | 82.01% |
| Storage | 33 | 16,565 | 34,618 | 67.64% |

**Measured · T08–T10 within approved scope.** The four approved scalar permutations were independent of enumeration. The inverse recovered all features for each rule and declaration order. Exactly 26,317 adjacent primary gaps were available in the same 3,038 training chairs (29,355 leaves). Count equality before fallback, so an equal run of length m contributes m−1. No real-data near-tie rule is inferred.

| Primary key | Chairs with ≥1 exact tie | Equal adjacent gaps |
|---|---:|---:|
| Volume | 2,696 | 10,074 |
| x | 1,500 | 3,602 |
| y | 2,598 | 8,703 |
| z | 2,589 | 7,424 |

The scalar and occupancy check took 3.32 s, 123,863,040 bytes peak RSS. Tests passed 84/84 in the WP02 environment, 80 with four expected upstream skips in Day 1. A separate source copy on this machine passed all 84 tests. A clean rebuild from the same raw census took 23.55 s and reproduced the dataset, partitions and check report byte for byte. No cross-machine claim. No training-seed or sample uncertainty applies to these census counts.

### Declaration audit

**E-WP02-003 · A01 · 2026-12-18 UTC · W15.** [Protocol and packet lock](PREREGISTRATION.md#wp02-dataset-lock-and-w15-execution), [aggregate and per-relation counts](../results/E-WP02-003-audit.json), [replay](../README.md#verify-batch-d-and-the-declaration-audit). Same uncommitted source and CPU profile as E-WP02-002. Codex visually assessed two anonymised views per target before rank lookup. One chair per group, 50 of 50 cases retained, all from internal training outside the 33 development groups. The chairs had 3–16 leaves. At depths 1/2/3 there were 172/230/15 original targets. Of 417 judgements, 49 were marked ambiguous. Generated copies were visible in context and omitted from scoring. The pinned table repeats central_support. The last entry governs as in the parser.

| Comparison | Evaluable programs | Correct | Violations | Ambiguous pairs | Equal ranks | Programs with violations | Mean by program |
|---|---:|---:|---:|---:|---:|---:|---:|
| Siblings, primary | 49 | 218 | 29 | 71 | 110 | 13 | 90.4967% |
| Flattened original leaves, descriptive | 49 | 399 | 199 | 221 | 113 | 44 | 56.0909% |

**Gate passed narrowly.** The prescribed equal-program mean exceeds 90% by 0.50 percentage points with 49 evaluable and no unresolved reconstruction errors. The pooled sibling fraction is 218/247 = 88.26%, a different statistic. Base before back held in 42/42 comparisons and seat before back in 42/43. Back surface vertical bars before back frame horizontal bars held in 18/23. Errors include possible confusion over part granularity. The flattened result limits any interpretation of the final leaf sequence as a global semantic ordering. Declaration is eligible for consideration under D003. D001 pilot membership remains pending.

**Limitations and verification.** This is a single blinded AI visual assessment of simplified cuboids, without human adjudication or ground-truth part labels. The margin is small and one case had no scorable pairs. No uncertainty interval for semantic label accuracy was prescribed. Training-seed and held-out evaluation uncertainty do not apply. An independent calculation using rank sequences reproduced both means and per-case counts. Replay reproduced the packet and scoring bytes using the same sealed answers. Neither constitutes an independent rater. Preparing the packet took 1.09 s and scoring took 0.59 s on CPU, excluding visual assessment. No GPU use. Keep original labels and key private per [handoff](HANDOFF.md#artifact-inventory).

### Batch E

**E-WP03-001 · A01 · 2026-12-19 UTC · confirmation failed.** [Batch E](DECISIONS.md#batch-e) tested whether the common spatial descriptor could recover geometric neighbours at the [registered gates](PREREGISTRATION.md#batch-e-retrieval). No accepted graph, P1 ratios, selector or model outcomes. Uncommitted changes over `e1a828efb81f50b350c00abcd5fc60e7f2b0d167`. See [aggregate](../results/E-WP03-001-retrieval.json), [run manifest](../results/E-WP03-001-manifest.json), [recount commands](../README.md#verify-wp03-batch-e) and [inventory](HANDOFF.md#wp03-recovery).

**Measured · T11.** Only internal training chair geometry was loaded. The locked 3,038 programs gave 2,950 groups. Each panel had 16 queries per stratum and ten reference neighbours per query. Recovery columns give hits out of 160 by executed leaf count. Coverage counts queries recovering at least eight. Only the prespecified 256-candidate selection was assessed on confirmation. Neither panel had a tied shortlist or final distance boundary.

| Panel | L | 3–6 | 7–10 | 11–16 | ≥17 | Total / 640 | Coverage / 64 | Mean | Population weighted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Calibration | 64 | 150 | 115 | 141 | 116 | 522 | 47 | 81.56% | 83.52% |
| Calibration | 128 | 155 | 135 | 149 | 133 | 572 | 55 | 89.38% | 90.79% |
| Calibration | 256 | 159 | 149 | 155 | 147 | 610 | 59 | 95.31% | 96.11% |
| Confirmation | 256 | 159 | 146 | 158 | 138 | 601 | 60 | 93.91% | 95.77% |

Confirmation met coverage and every stratum floor but missed the equal-stratum requirement by seven neighbours. Of 39 misses, 22 came from chairs with ≥17 leaves. Two queries recovered only three neighbours. One query missed its closest neighbour. The population-weighted estimate cannot replace the registered mean. These results describe retrieval error for sampled geometry. No inference about ordering quality follows.

**Measured · sampling diagnostic.** Exhaustive 512 versus 1,024 point retrieval retained 138/160 neighbours (86.25%). Stratum counts were 35, 31, 34 and 38 of 40. Only 73 retained their original rank. Two previous top-ten neighbours moved beyond rank 20, with the worst at 31. On the original 160 pairs mean distance changed by −0.006957 native units, median absolute change 0.006988 and maximum absolute change 0.017343. Area allocation left 23,596 of 169,974 faces unsampled at 512 and 11,740 at 1,024. The higher resolution is a sensitivity check, with no ground-truth claim. Changing shortlist length alone cannot eliminate resolution dependence.

**Measured · scalar gaps.** Equal-group mean fractions give each geometry one vote. Pooled columns count individual adjacent gaps across 25,379 group gaps. Original program counts reproduce all four WP02 exact totals on 26,317 gaps. The measured near ties have no effect on sorting.

| Rule | Exact mean | Near mean | Pooled exact | Pooled near | Program near |
|---|---:|---:|---:|---:|---:|
| Volume | 33.83% | 3.26% | 9,484 | 928 | 929 |
| X | 13.61% | 36.35% | 3,426 | 9,541 | 9,670 |
| Y | 29.98% | 17.56% | 8,115 | 4,676 | 4,723 |
| Z | 25.85% | 20.65% | 7,015 | 5,685 | 5,855 |

**Cost and verification.** Apple M4, macOS arm64, Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1. Float64, four single-thread distance workers, zero GPU-hours. Preparation took 6.63 s wall including 3.62 s for input checks, sampling and gaps, 0.69 s for descriptors and 1.19 s for search. Calibration plus sampling diagnostic took 35.15 s and confirmation 21.56 s including cache restart. The three commands total 63.34 s, excluding setup, the query lock and verification. Reported maximum RSS was 637,091,840, 284,786,688 and 305,823,744 bytes respectively. Individual command readings do not measure simultaneous aggregate worker RAM. The two 512 panels required 369,344 unique unordered pairs with 4,096 reused across panels. The 1,024 diagnostic added 47,064 pairs. Per-stage timings and CPU times are in the manifest.

A relocated source copy on this host reproduced preparation bytes and recounted the saved distance evidence. Separate code reconstructed each registered ranking and checked the closest reference distances by dense point comparisons. All 98 tests passed under the WP02 profile. The minimal profile passed 94 with four expected upstream skips. No second host or independent reviewer. No training-seed or model evaluation uncertainty applies here. The 64 confirmation queries and 16 diagnostic queries are finite samples. No alternative confirmation lengths tested. [Amendment review](DECISIONS.md#retrieval-review) required before proceeding.

### Batch F

**E-WP03-003 · A01 · 2026-12-19 UTC · sampling stopped at S3.** The [registered amendment](PREREGISTRATION.md#batch-f-amendment) retained 147/160 neighbours and all 48 local neighbours. The median relative distance change was 12.76%, above the 10% ceiling. The candidate resolution was not accepted. No revised shortlist was evaluated.

**Question and inputs.** Would doubling the point count preserve neighbours and stabilise the P1 denominator? The [aggregate](../results/E-WP03-003-stability.json) and [manifest](../results/E-WP03-003-manifest.json) identify the locked WP02 input, seeds, working source over `e1a828e`, environment and private checksums. The same 16 diagnostic queries, four per stratum, each searched 2,949 other internal training groups. The 64 fresh confirmation queries exclude all 128 previous query groups. They were never scored as confirmation queries.

| Gate | Required | Observed | Verdict |
|---|---:|---:|---|
| S1 · Original top ten still in top ten | ≥144/160 | 147/160 (91.875%) | Pass |
| S2 · Original top three still in top ten | ≥46/48 | 48/48 | Pass |
| S3 · Median absolute relative distance change | ≤10% | 12.76% | Fail |

| Executed leaves | Top-ten hits | Median relative change | p95 | Maximum |
|---|---:|---:|---:|---:|
| 3–6 | 34/40 | 12.78% | 19.52% | 23.63% |
| 7–10 | 37/40 | 13.11% | 16.51% | 25.05% |
| 11–16 | 38/40 | 13.43% | 21.94% | 22.32% |
| 17+ | 38/40 | 11.15% | 18.56% | 19.47% |
| All | 147/160 | 12.76% | 21.19% | 25.05% |

**Observations.** All 16 closest matches stayed first. Of the original 160 pairs, 86 retained their exact rank and two moved beyond rank 20, worst rank 22. No boundary ties or zero transitions. Distances decreased for 159 pairs. Median signed change was −0.005356 in native units. Absolute relative changes exceeded 10% for 130 pairs and the median exceeded 10% for 13 of 16 queries. The 2,048-point clouds left 5,058 of 169,974 faces unsampled. The largest allocation was 615. All 2,950 groups reproduced the earlier point bytes and passed the reversal check.

**Interpretation and limits.** Neighbour identities were more stable than the distance magnitudes. With a fixed positive numerator on each original edge, the median multiplier for the P1 ratio would be 1.1463. This algebraic sensitivity does not establish an ordering change or the true surface distance. Batch E used a different set of reference edges. The queries are few and edges share endpoints. No model, training-seed or held-out uncertainty applies. The revised descriptor, shortlist ladder, confirmation and graph are unstarted. See [sampling review](DECISIONS.md#sampling-review).

**Cost and recovery.** Apple M4, macOS arm64, Python 3.13.5, NumPy 2.5.5 and SciPy 1.18.1. Four single-thread CPU distance workers, zero GPU-hours. Reused the 1,024 evidence and computed 47,064 unique new distances for 47,184 directed comparisons. Sampling and distance commands took 5.63 s and 30.48 s wall with peak RSS of 839,483,392 and 421,019,648 bytes respectively. The 36.11 s excludes locking and verification. RSS is per command, without summing concurrent workers.

A [separate check](../src/primrep/retrieval/verify_f.py) reproduced the verdict and validated all 160 pairs at both budgets by dense distances. An isolated same-host replay regenerated the panel and clouds, reused every new distance chunk and matched the verdict bytes. Full and isolated suites each passed 102 tests. The minimal profile passed 98 with four upstream skips. No second host tested. See [handoff](HANDOFF.md#wp03-recovery) for local recovery.

### Batch G

**E-WP03-004 · A01 · 2026-12-19 UTC.** [Registered comparison](PREREGISTRATION.md#batch-g-amendment) of the same 16 diagnostic queries on 2,950 internal training groups. At 4,096 points, 1,888 of 169,974 faces were unsampled. The largest allocation was 1,229. Only two faces of one group used the extension, taking 410 additional points. All earlier cloud bytes and all reversal checks matched.

**Measured · failed S3.** Could 2,048 serve as the candidate resolution against 4,096? The [aggregate](../results/E-WP03-004-stability.json) contains per-query and stratum statistics. The [manifest](../results/E-WP03-004-manifest.json) records the uncommitted source over `e1a828e`, locked inputs, packages, timings and private file digests. Used seed 31003 for the two banks. The 2,048 reference came from the verified Batch F distance cache.

| Gate | Required | Measured | Verdict |
|---|---:|---:|---|
| S1 · Top-ten retention | ≥144/160 | 145/160 (90.625%) | Pass |
| S2 · Original top three still in top ten | ≥46/48 | 48/48 | Pass |
| S3 · Median absolute relative distance change | ≤10% | 10.6001947% | Fail |

| Executed leaves | Top-ten hits | Median relative change | p95 | Maximum |
|---|---:|---:|---:|---:|
| 3–6 | 37/40 | 11.56% | 21.73% | 24.74% |
| 7–10 | 36/40 | 10.31% | 14.08% | 23.23% |
| 11–16 | 33/40 | 11.05% | 22.43% | 22.88% |
| 17+ | 39/40 | 8.54% | 17.38% | 20.18% |
| All | 145/160 | 10.60% | 21.70% | 24.74% |

All 160 distances decreased, with median signed change −0.0038063 in native units. Median distances were 0.034731 and 0.030719. A total of 96 pairs exceeded 10% relative change, as did the median for 12 of 16 queries. Neither endpoint of any of the 160 reference pairs used the extension. The extended subset has zero observations and its distance statistics are undefined. All 16 first neighbours stayed first and 102 edges kept their rank. Worst new rank was 20. One query in the 11–16 stratum retained only four neighbours. Neither search had zero distances or boundary ties.

**Derived and interpreted.** The median 2,048-to-4,096 distance ratio was 1.11857. This is the multiplier on distortion for a fixed positive numerator per edge. Extension samples cannot account for the S3 failure on these pairs. The relative change is smaller than in Batch F, but the reference edges changed. The same 16 development queries informed this amendment and edges share endpoints. The result establishes neither convergence to a continuous surface distance nor a change in ordering rankings. Training-seed and evaluation-sample uncertainty do not apply.

**Cost and verification.** Apple M4, macOS arm64, 16 GiB, Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1. Four single-thread CPU workers, zero GPU-hours. Measured 47,064 unique 4,096-point distances for 47,184 directed comparisons. Sampling took 6.58 s wall and the search took 75.02 s, totalling 81.60 s excluding verification and packaging. Peak RSS was 1,582,333,952 and 710,803,456 bytes respectively per command. Concurrent worker memory was not summed.

The dense check took 4.86 s and reproduced all 160 paired distances at both budgets within 1e-12. An isolated same-host replay regenerated identical clouds and reused all 47,064 distances with zero new measurements. Audit and verdict bytes matched. The full and isolated suites each passed 108 tests. Minimal profile passed 104 with four upstream skips. This is a self-check on one machine. See [recovery](HANDOFF.md#wp03-recovery).

**Stopped for [D008-C review](DECISIONS.md#distance-estimator-review).** No higher resolution, revised descriptor, calibration, confirmation, graph or predictor computation. The fresh Batch F panel remains unused for confirmation.

### Batch H

**E-WP03-005 A01 · 19 December 2026 UTC** · [Staged diagnostic](PREREGISTRATION.md#batch-h-amendment). H2 retained the 160 historical edges. Median absolute relative change fell from 10.60% for sampled point-to-point (PP) to 0.3275% for point-to-surface (PS), with PS p95 1.4476% and maximum 2.3131%. No zero or near-zero distances. Signed means for 2,048 minus 4,096 give PP change 0.003705758 = PS change −0.000004953 + change in target excess 0.003710712 (rounded). Mean excess dropped from 0.010731 to 0.007020. Target spacing accounts for essentially the entire mean decrease on these selected edges. The residual can cancel across edges. H2 does not decide S3.

**Measured · H3 passed.** [Aggregate](../results/E-WP03-005-surface.json) and [manifest](../results/E-WP03-005-manifest.json) bind the uncommitted source over `e1a828e`, parent evidence and checksums. Used the same seed 31003 clouds for 2,950 internal training groups. Each of 16 queries searched 2,949 candidates. Scored every original PS 2,048 top-ten edge against PS 4,096.

| Gate | Required | Observed |
|---|---:|---:|
| S1 · Top-ten retention | ≥144/160 | 156/160 (97.5%) |
| S2 · Top three in top ten | ≥46/48 | 48/48 |
| S3 · Median absolute relative change | ≤10% | 0.3143% |

| Executed leaves | Hits | Median relative change | p95 | Maximum |
|---|---:|---:|---:|---:|
| 3–6 | 40/40 | 0.251% | 0.720% | 1.220% |
| 7–10 | 37/40 | 0.220% | 1.172% | 1.187% |
| 11–16 | 40/40 | 0.527% | 1.898% | 2.057% |
| 17+ | 39/40 | 0.376% | 1.762% | 2.313% |
| All | 156/160 | 0.314% | 1.632% | 2.313% |

15/16 first neighbours stayed first. 134/160 kept rank, worst rank 13. No boundary ties, zero transitions, exact zeros or numerical near-zeros. Same-budget PP and PS top tens shared 129/160 entries at 2,048 and 138/160 at 4,096. This agreement measures estimator differences, independent of shortlist recall.

**Interpretation.** The matched H2 comparison supports target discretisation as the main contributor to the historical mean change. H3 uses different edges on the same development queries. Neither stage establishes population-wide accuracy, performance on transfer data, a P1 ranking or a production graph. Internal faces count and distinct primitive multisets can share boundary support. Training-seed and evaluation-sample uncertainty do not apply.

**Cost and recovery.** Apple M4, 16 GiB, macOS arm64, Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1, zero GPU-hours. H2 took 4.08 s wall. The 0.178 s serial kernel projected 12.22 s for four single-thread workers. H3 took 23.74 s including 19.93 s to measure 47,064 unique pairs at both budgets. Command peak RSS was 767,541,248 and 825,556,992 bytes respectively, excluding simultaneous worker totals. H2 serial replay for 40 edges per ascending query stratum took 32.5, 46.4, 49.1 and 66.2 ms. These are descriptive timings. Batch G took 75.02 s for its single new budget. H reused clouds, and tests ran concurrently during part of H3. No controlled speedup claim.

Six-face checks passed for all 160 edges of each panel at both budgets. Full and isolated suites each passed 112 tests, minimal profile 108 with four upstream skips. Cached same-host restart reused all pairs and reproduced audit and verdict bytes. [Recovery](HANDOFF.md#wp03-recovery) remains local. Stopped for [adoption review](DECISIONS.md#surface-adoption).

### Batch I

**E-WP03-006 A01 · 19 December 2026 UTC · R1 failed.** Can the analytic grid recover exhaustive 2,048-point PS neighbours? [Protocol](PREREGISTRATION.md#batch-i-retrieval), [aggregate](../results/E-WP03-006-retrieval.json) and [manifest](../results/E-WP03-006-manifest.json) bind the panels, per-query diagnostics, working source over `e1a828e`, costs and evidence. Used the same 3,038 internal training programs in 2,950 groups and seed 31003 clouds. Stratum totals are out of 160. Coverage counts queries recovering at least eight neighbours.

| Panel | L | 3–6 | 7–10 | 11–16 | ≥17 | Hits / 640 | Coverage / 64 | Equal mean | Weighted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Calibration | 256 | 157 | 146 | 158 | 144 | 605 | 60 | 94.53% | 95.58% |
| Calibration | 384 | 158 | 152 | 159 | 144 | 613 | 60 | 95.78% | 97.24% |
| Calibration | 512 | 158 | 154 | 159 | 149 | 620 | 61 | 96.88% | 97.82% |
| Confirmation | 384 | 155 | 156 | 146 | 141 | 598 | 59 | 93.44% | 94.91% |

**Measured.** The smallest passing length was 384. Confirmation missed 608 by ten. Coverage exceeded 58 and every stratum exceeded 136. Of 42 misses, 33 occurred at ≥11 leaves and 26 came from the five queries below eight hits. Minimum recovery was two, while 49 queries recovered all ten. The shortlist retained 63/64 first and 186/192 top-three neighbours. Relative rank-distance inflation had median 0%, p95 3.29% and maximum 27.65%. Absolute inflation was 0, 0.001700 and 0.009609 respectively. 183/640 retrieved edges joined groups with equal leaf counts. No boundary ties, distinct-group zeros or numerical near-zeros were detected among evaluated pairs.

**Cost.** Apple M4, macOS arm64, Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1. Four single-thread CPU workers, zero GPU-hours. Preparation took 5.57 s including 0.16 s for descriptors and 1.20 s for search. Calibration took 23.74 s and confirmation 29.48 s. Total 58.79 s excluding separate verification, packaging and prior H costs. Per-command peak RSS was 432,128,000, 481,509,376 and 535,003,136 bytes, excluding aggregate worker memory. Tests overlapped part of confirmation. Reused 47,064 PS distances from H, added 139,656 at calibration and 182,624 at confirmation. The panels shared 4,096 pairs. Projected remaining time after calibration was 185.41 s.

**Checks and limitations.** The independent ranking recount and six-face checks agreed. Full and isolated suites passed 119 tests each. Minimal suite passed 115 with four upstream skips. Isolated same-host recovery rebuilt identical descriptors, reused all distance chunks and matched both verdict digests. No second host. This fixed training-pool experiment measures retrieval. It cannot establish model uncertainty, predictor utility, why individual queries failed, or whether a different length would pass. The fresh panel is spent. [Review required](DECISIONS.md#batch-i-review) before further work. No graph.

### Batch J

**E-WP03-007 A01 · 19 December 2026 UTC.** [Fixed-512 amendment](PREREGISTRATION.md#batch-j-retrieval) after the Batch I failure. Recounted 512 calibration on Batch I evidence and preserved its original 384 selection. The v3 panel excluded 192 past queries from query eligibility while retaining all internal training groups as candidates. No alternate length was evaluated.

| Panel | 3–6 | 7–10 | 11–16 | ≥17 | Recovered | Coverage | Equal mean | Weighted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Historical calibration | 158 | 154 | 159 | 149 | 620/640 | 61/64 | 96.88% | 97.82% |
| Fresh confirmation | 156 | 153 | 157 | 149 | 615/640 | 61/64 | 96.09% | 96.84% |

**Measured.** Passed by seven neighbours, three covered queries and thirteen recoveries in the weakest stratum. All first neighbours and 189/192 top-three neighbours survived. Five weakest queries contributed 19 of 25 misses (76%). Minimum recovery was 2/10. Median, p95 and maximum rank-distance inflation were 0, 0.000829 and 0.012616 native units, or 0%, 1.46% and 30.72%. No boundary ties, exact zeros or numerical near-zeros. 111/640 retrieved edges joined groups with the same leaf count. The six-face oracle checked all 640 reference positions. This is conditional evidence for the current chair pool. Different query panels preclude attributing the change from Batch I solely to shortlist length. No independent population, predictor or training outcome is established.

**Production.** [Aggregate](../results/E-WP03-007-retrieval.json) and [manifest](../results/E-WP03-007-manifest.json) bind the uncommitted working source over `e1a828e`, PS-2048, seed 31003 clouds, 512-dimensional analytic grid, fixed shortlist and split. All 2,950 groups had ten distinct outgoing neighbours. No self edges, numerical exceptions or boundary ties. 13,714 of 29,500 directed edges had a reverse edge. 8,450 joined equal-count groups and 21,050 joined unequal counts (71.36%). The real P1 comparison policy remains pending.

**Cost.** Apple M4, macOS arm64, Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1. Four single-thread CPU workers, zero GPU-hours. Lock and recount took 2.97 s, confirmation 28.88 s and production 117.10 s (148.95 s combined excluding separate verification, historical computation and packaging). Per-command RSS was 486,195,200, 427,704,320 and 536,690,688 bytes, excluding concurrent worker totals. Tests and replay overlapped portions of the run. Of 186,720 unique confirmation pairs, 8,192 were reused. Production requested 1,510,400 directed comparisons, comprising 1,040,146 unique pairs with 130,978 reused and 909,168 newly measured. Confirmation and production search took 24.61 and 108.13 s.

**Recovery.** All 29,500 edges were recounted against ranked candidates. Independent rectangle checks covered the closest edge of every node. Replaying completed chunks in a separate source copy on this host reproduced the confirmation, membership and graph bytes with zero new pairs. Full and isolated suites each passed 121 tests. Minimal suite passed 117 with four upstream skips. No independent reviewer, second machine or model uncertainty estimates. See [handoff](HANDOFF.md#wp03-recovery). Stopped before predictor work.

## Comparison record

When evidence exists, append one row per matched comparison. Include category and scope of exclusions. Keep rule-level checks such as exact ties distinct from aggregate quality. Reference the [protocol](PREREGISTRATION.md#comparisons-and-core-figure) for definitions.

| Experiment IDs | Training size and step | Rules or strategies | Predicted versus observed | 1-NNA, COV, MMD | Paired seed spread | Evaluation interval | Stage costs and GPU type | Evidence link |
|---|---|---|---|---|---|---|---|---|

Record early versus late evidence at fixed training IDs and size comparisons at matched budgets separately. Both comparisons are currently untested. Link the figure, its source table and any missing baselines. Identify which observations influenced selector development.

## Sprint verdict

**Unassessed.** Append a dated memo against the [decision gates](SPRINT_0.md#decision-gates). Include the Day 7 extraction outcome, supporting IDs for each control and credible gap, separate uncertainty estimates, evidence for each scaling axis, frozen prediction versus default and short-run selection, unresolved conflicts and the researcher's verdict. Identify any untested claim and conditional next action.

### Batch K

**E-WP03-002 K A01 · 19 December 2026 UTC** · [Protocol](PREREGISTRATION.md#batch-k-measurements) and [configuration, statistics and rankings](../results/E-WP03-002-batch-k.json). Test whether credible orderings reduce neighbour distortion and increase slot consistency relative to fixed random. One example per exact group, 2,950 internal training chairs, 28,329 real boxes. Same Batch J graph throughout. All channels cleared the floor, no undefined PS ratios.

| Rule | Primary P1 median ↓ | Primary p95 ↓ | Equal median ↓ | Equal p95 ↓ | Padded median ↓ | Padded p95 ↓ | P3 ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Height | 142.512 | 552.730 | 115.054 | 979.226 | 163.325 | 593.861 | 0.135500 |
| Volume | 149.208 | 602.840 | 129.297 | 930.837 | 167.425 | 634.600 | 0.105476 |
| Hilbert | 152.892 | 570.102 | 102.393 | 764.663 | 168.953 | 590.192 | 0.093907 |
| Fixed random | 190.163 | 1250.235 | 261.025 | 3609.976 | 206.340 | 1254.256 | 0.007936 |

**Support and interpretation.** Height leads primary median, primary p95 and P3. All three credible rules outperform fixed random on those statistics. Equal counts favour Hilbert on both P1 statistics but retain only 8,450 of 29,500 edges and 2,135 of 2,950 queries. Height leads median for gaps 1 through 6, volume for 7+. Padded median retains the primary order, padded p95 favours Hilbert. The presence penalty is identical across rules on a given edge. The reversal under filtering also changes which shapes contribute, so it cannot isolate the effect of the penalty. PS retrieval remains approximate. These data-only comparisons cannot establish training efficiency or a selector advantage over height.

Of 25,379 adjacent gaps, height had 8,115 exact and 4,676 positive near ties, volume 9,484 and 928. Hilbert had one cell collision involving two rows. Slots 36–51 (one-based) each have one observation and zero within-slot scatter. Centre P3 is highest for height and length P3 for volume. No selection or combined ranking.

**Cost and verification.** [Manifest](../results/E-WP03-002-batch-k-manifest.json) records working sources, split via config, fixed control seed via report, environment and stage times. Apple M4 CPU, 3.48 s wall, 246,497,280 bytes peak RSS, zero GPU hours excluding prior graph and verification. Training-seed and held-out sample uncertainty both inapplicable. Independent recount passed on all edges and slots. Minimal tests 124 passed, four skipped. Full environment 128 passed. First manifest packaging call used a string where the checksum helper required a path and stopped before publication. Corrected without changing measurements. See [local recovery](HANDOFF.md#wp03-recovery). Isolated same-host v7 restore and restart produced byte-identical reports and all 20 array hashes matched. Next is D009-C review.

### Batch L

**E-WP03-002 L A01 · 19 December 2026 UTC.** [D009-C](DECISIONS.md#batch-l) investigates velocity ambiguity under each ordering. [Report](../results/E-WP03-002-batch-l.json) includes all spectra, matched Gaussian values, per-time diagnostics, strata, paired differences and configuration. [Manifest](../results/E-WP03-002-batch-l-manifest.json) records source hashes, environment and timing. Primary Gaussian population includes all 2,950 training groups. The empirical split contains 2,822 references and 128 queries (38/44/40/6 across ascending count strata), each with 32 paired draws. See [protocol](PREREGISTRATION.md#batch-l-measurements).

| Rule | K P1 median ↓ | L integrated P2-G ↓ | Geometry only ↓ | K P3 ↑ |
|---|---:|---:|---:|---:|
| Height | 142.512 | 95.299 | 91.020 | 0.135500 |
| Volume | 149.208 | 99.201 | 93.699 | 0.105476 |
| Hilbert | 152.892 | 99.897 | 95.312 | 0.093907 |
| Fixed random | 190.163 | 112.453 | 106.009 | 0.007936 |

**Measured.** All three primary statistics and geometry-only P2-G agree in order. Presence-only integral 7.6493 across all four, full numerical ranks 306/304/299/304 in table order. Gaussian score is a full-vector proxy. It does not directly measure the masked loss.

| Empirical IV | t=0.3 | 0.4 | 0.5 ± MC SE | 0.6 | 0.7 | Low support at 0.5 / 0.7 |
|---|---:|---:|---:|---:|---:|---:|
| Height | 37.572 | 32.404 | 23.274 ± 0.258 | 15.015 | 9.413 | 17.82% / 59.72% |
| Volume | 38.702 | 34.572 | 26.223 ± 0.255 | 17.327 | 11.714 | 18.12% / 60.08% |
| Hilbert | 39.132 | 34.154 | 24.450 ± 0.267 | 15.652 | 10.242 | 19.56% / 59.13% |
| Fixed random | 45.579 | 44.123 | 37.689 ± 0.294 | 27.857 | 19.680 | 19.04% / 81.08% |

**Uncertainty and limits.** At 0.5, matched reference Gaussian IV is 77.402, 80.271, 80.385 and 94.128 respectively. Empirical Hilbert and volume switch places relative to P2-G. Paired height minus Hilbert is −1.176 with descriptive 95% query interval [−2.712, 0.348]. Height minus volume is −2.949 [−4.008, −1.855]. These intervals condition on the reference bank. Neither training-seed nor evaluation-sample uncertainty applies yet.

All four rule-level warnings trigger at 0.7 only. At 0.5, height's low-support rate rises from 4.19% for 3–6 primitives to 50.52% for 17–51, with only six queries in the latter stratum. A finite bank can concentrate as noise falls. The lower empirical values alone cannot distinguish genuine certainty from inadequate support or departures from Gaussianity. No observations removed. Agreement on the fixed default does not establish selector advantage or generative performance.

**Verification and cost.** 81,920 observations including all 2,822 references per calculation. Direct D009-B comparisons passed on 80 states. Paired SEs, bootstrap intervals and support independently recounted. Minimal suite 134 passed, four skipped. Full suite 138 passed. Apple M4 CPU 11.12 s wall, peak RSS 386,646,016 bytes, zero GPU hours. No measurement failures. Isolated same-host replay and restart matched the report and all 17 private file hashes exactly. [Recovery](HANDOFF.md#wp03-recovery). D012 and remaining evaluation and training choices precede F01.
