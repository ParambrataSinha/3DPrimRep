# Sprint 0 results

**Day 1 · synthetic checks, canonical dataset and declaration audit.** No pilot ranking, model timing, generative quality, retrieval recall or uncertainty has been measured. Fixture expectations and published numbers are kept outside this ledger.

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
| E-WP03-001 | Retrieval validation, distortion, VIV and slot consistency | UNSTARTED |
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

## Comparison record

When evidence exists, append one row per matched comparison. Include category and scope of exclusions. Keep rule-level checks such as exact ties distinct from aggregate quality. Reference the [protocol](PREREGISTRATION.md#comparisons-and-core-figure) for definitions.

| Experiment IDs | Training size and step | Rules or strategies | Predicted versus observed | 1-NNA, COV, MMD | Paired seed spread | Evaluation interval | Stage costs and GPU type | Evidence link |
|---|---|---|---|---|---|---|---|---|

Record early versus late evidence at fixed training IDs and size comparisons at matched budgets separately. Both comparisons are currently untested. Link the figure, its source table and any missing baselines. Identify which observations influenced selector development.

## Sprint verdict

**Unassessed.** Append a dated memo against the [decision gates](SPRINT_0.md#decision-gates). Include the Day 7 extraction outcome, supporting IDs for each control and credible gap, separate uncertainty estimates, evidence for each scaling axis, frozen prediction versus default and short-run selection, unresolved conflicts and the researcher's verdict. Identify any untested claim and conditional next action.
