# Preregistration and selector protocol

**Draft protocol. No freeze has occurred.** This document preserves what was specified before outcomes became known. [Decisions](DECISIONS.md) owns the approval record. [Results](RESULTS.md) owns observed values. Never populate an earlier freeze from a later measurement.

## Data boundaries

Define the shape population, exclusions and grouping of duplicates before assignment. Establish and hash the split manifest before any fitted transformation. Record every stage's read set and check it against the approved ID lists in D013. Keep the structural census and the declaration eligibility audit separate from predictor fitting. If the census would influence a fitted choice, obtain a ruling on its allowed scope first.

| Input | Permitted role | Excluded use |
|---|---|---|
| Training partition for the current setting | Fit transforms, calculate predictor statistics, construct the invariant graph, train FM | Borrowing validation, test or additional training-size examples outside the approved pool |
| Internal training holdout for empirical P2 | Supply query shapes distinct from posterior reference shapes | Using the final test set as a convenient query bank |
| Validation partition | Prespecified model and short-run baseline choices under equal tuning budgets | Retrofitting data-only scores to outcomes or reporting tuned validation as held-out performance |
| Final held-out partition | Evaluate the frozen protocol at declared checkpoints and estimate sample uncertainty | Fitting transforms, tuning rules or selecting a checkpoint after inspection |
| Transfer categories | After F02, apply the frozen procedure to permitted target training inputs and record recommendations before target outcomes | Using transfer quality, exploratory target rankings or test data to revise the selector |

Preserve shape and group IDs through graph caches, transforms and generated records. Rebuild incompatible caches when pool membership changes. Do not reuse a full-training graph for a reduced pool if it exposes extra examples. Protect held-out observations even when the same researcher performs every role.

### Structural census

[Batch C](DECISIONS.md#batch-c) permits inventory, execution, provenance, fixed validity checks, exact duplicate linkage, leaf histograms, depth and symmetry counts and costs for all categories and partitions. Upstream validation is reserved as final held-out evaluation. Group identical source IDs, byte-identical programs and exact order-independent canonical box multisets with multiplicity. Quarantine matching training members across the held-out boundary. Never reassign held-out members. Keep train-side groups intact. Assign the lowest tenth of the SHA-256 range to internal validation using the seed `3dprimrep-sprint0-split-v1`, category and stable group ID, the remainder to training. Report unlisted or missing inputs separately. Reconcile hashes after any approved frame changes before freezing.

Use the maximum eligible leaf count per category across partitions as proposed capacity, with explicit disclosure of this structural exception. D004 covers any exceptional cap. Only internal training chairs may inform tolerance design, preprocessing and comparative diagnostics. Never inspect transfer scores, semantic audits or comparative key statistics before the permitted stage. No generator metrics or prediction rankings are part of this census.

### Declaration audit

After eligibility and split review, select 50 chair training groups by deterministic hash with separate seed `3dprimrep-sprint0-audit-v1`. Exclude development groups including 173 and the 32 parity fixtures. No replacement for ambiguous examples. Present anonymised geometry with shuffled IDs and several views. Hide source order, semantic ranks and runtime position until recognisable type or ambiguity is recorded. Evaluate distinct-rank sibling pairs at their own hierarchical node, without scoring symmetry-generated repeats. Report coverage, violations, ambiguity, relation-specific evidence, hierarchy depths and leaf counts. Average the fraction correct across evaluable programs equally. Require 40 or more evaluable programs, at least 90% mean consistency and no unresolved reconstruction error. Drop the candidate if evidence is inadequate. Audit flattened order separately as a proxy. No guarantee of semantic identity follows.

#### WP02 dataset lock and W15 execution

2026-12-18 UTC · [E-WP02-002](RESULTS.md#batch-d) dataset SHA-256 `274a5716916ead649adc2fee021f9af77cc6603394af165becc96c8570c463b8`, partition SHA-256 `927612600c30d8c7ee995616c8cd7016293016d9b6e9d4616c0dffd5316cb343`. This records eligibility and grouping only. Neither prediction nor selector is frozen.

Before W15 sampling or viewing rank values, hash [seed, group ID] using the census digest convention, take the 50 lowest remaining hashes and choose one member per group by minimum hash of [seed, group ID, category/shape]. Shuffle nodes within each case by hashing their opaque IDs. Highlight the original instance or subtree in two projections of its full chair. Omit generated copies and their descendants from scoring. Show depth and whether the target is a subtree. Keep the source key separate.

Use the pinned chair vocabulary alphabetically, with no ranks visible during assessment. Identify the visible function at the highlighted level. Use chair-level labels for whole components, specific labels for recognisable subparts, and ambiguity for indeterminate or mixed functions. Record all labels and seal their digest before rank lookup. For scoring use the pinned json_parse.py getSemOrder convention (last path component, last occurrence wins, integer ranks). Exclude ambiguous and equal-rank pairs. Pool eligible sibling pairs within each program, then average evaluable program fractions equally. Report the same comparison over original leaf declarations in depth-first order as a separate descriptive proxy. No changes to the primary gate. This solo visual assessment is a self-check.

2026-12-18 19:25:42 UTC · W15 visual labels sealed before scoring, packet SHA-256 `389f4a3755e3676a4cdd65ffad951c1ac4a5e66366da86462adfe1ac95d0ae8a`, labels SHA-256 `f7dd988d765010d2c66ad3704bd9cbf71a5e5c981d0219e8d3261dc7edebc999`. No post-score label edits. See [E-WP02-003](RESULTS.md#declaration-audit). This evidence seal is separate from F01 and F02.

### Batch E retrieval

E-WP03-001 · 2026-12-19 UTC before retrieval. Use one node per exact group in the locked internal training chairs. Exclude own group. Rank groups by SHA-256 of compact JSON [seed, group] within 3–6, 7–10, 11–16 and ≥17 leaves. Seed `3dprimrep-wp03-retrieval-v1`. Per stratum take the first 16 for calibration, next 16 for confirmation and first four calibration groups for sampling stability. Freeze manifests before descriptors. These panels are internal training queries. Neither model validation nor final held-out nor transfer geometry is permitted. No predictions are frozen here.

Compare exact blocked descriptor shortlists of 64, 128 and 256 with exhaustive [sampled Chamfer](TECHNICAL_SPEC.md#wp03-geometry) for calibration queries. Reuse identical clouds, stable group ID as exact distance tiebreaker and ten directed neighbours per query. Count boundary ties. Report mean top-ten overlap divided by ten, per-stratum recalls and a population-weighted estimate. Gate on equal-stratum mean ≥95% (608/640), ≥58 of 64 queries recovering ≥8 neighbours and ≥136/160 recoveries in each stratum. Select the smallest passing length. Confirm only that length once on the other panel with identical gates. No eligible length or failed confirmation blocks production. Preserve failures. Any revision needs approval and fresh confirmation. A deterministic replay cannot change a selection.

Compare 512 and 1,024 samples by exhaustive top-ten overlap, distances, rank changes and runtime on the 16 stability queries. Diagnostic only. Bring substantial instability for review before reliance. Require T11/T12 integrity and reuse the same graph across orderings, seeds and durations for a fixed population. Rebuild pool-dependent quantities for changed populations, categories, geometry or measurement protocols. No F01/F02, P2 holdout or model evaluation choices here.

2026-12-19 07:58:37 UTC · Queries locked before feature construction. SHA-256 `f47bdc1558050499f02b842c8571cfc900cc238b3cd40d25fe4be3b40a9d5d33`. The four strata contain 887, 1,003, 915 and 145 eligible groups respectively.

2026-12-19 08:02:41 UTC · Calibration selected L = 256. The sole confirmation attempt [failed](RESULTS.md#batch-e). The panel is spent. A01 is closed without a graph. No threshold amendments, predictor rankings or transfer outcomes.

### Batch F amendment

2026-12-19 UTC · E-WP03-003. [Batch F](DECISIONS.md#batch-f) follows failed E-WP03-001. Retain its original 64 calibration queries and 16 paired diagnostic queries. Before sampling, lock 16 fresh confirmation groups per original stratum by ascending SHA-256 of compact JSON [seed, group], seed `3dprimrep-wp03-confirmation-v2`. Exclude all 128 prior query groups from the fresh panel only. The 2,950 training groups remain searchable. No model validation, test or transfer geometry.

Compare exhaustive top tens at 1,024 and 2,048 points under the [original surface convention](TECHNICAL_SPEC.md#wp03-geometry). Require at least 144/160 recovered, at least 46/48 original top-three positions retained in the higher-resolution top ten and median absolute relative change ≤10% on the original 160 pairs with positive distances, dividing by the 1,024 distance. Flag any zero transition for review. Report signed change, relative p95 and maximum, rank movement and strata. Preserve earlier point bytes. Stop on failure before any revised descriptor, calibration or confirmation.

Only after passing, rebuild the original 8³ descriptor from 1,024 points, calibrate lengths 256, 384 and 512 and confirm only the smallest passing length once. The [original T11 thresholds](#batch-e-retrieval) remain binding at both stages. Stop on failure. Production requires both approvals by evidence. No F01 or F02.

2026-12-19 08:15:22 UTC · Batch F panel locked before measurements. SHA-256 `29e04d2f04492add98429d70e59f529af57a8040ba11b6f6ecf98db1fdeda0f1`. Its parent is the Batch E query lock.

2026-12-19 08:17:34 UTC · [E-WP03-003](RESULTS.md#batch-f) stopped at S3. Verdict SHA-256 `f0dc88718c1395315a6541a55893c72f07690b8bc97ac1b447861bd6f84e25a5`. No revised descriptor, calibration, confirmation or production. The unused confirmation panel stays sealed. No threshold change.

### Batch G amendment

2026-12-19 08:27:53 UTC · E-WP03-004 A01 registered before new sampling. [D008-C / G](DECISIONS.md#batch-g) authorises a single paired 2,048 to 4,096 comparison. Lock the Batch F verdict `f0dc88718c1395315a6541a55893c72f07690b8bc97ac1b447861bd6f84e25a5`, original diagnostic queries, strata, search population and geometry. No panel draw. Retain the four single-thread CPU workers and [S-B mapping](TECHNICAL_SPEC.md#batch-g-sampling). Require [integrity checks](TEST_PLAN.md#batch-g-checks) before interpreting results.

Apply the [Batch F gates](#batch-f-amendment) with 2,048 as the candidate and 4,096 as the diagnostic. Reconstruct exhaustive 2,048 rankings from the archived distances. Use all 160 original 2,048 top-ten edges, including displaced pairs. S1 requires ≥144 retained. S2 requires ≥46 of the original 48 top-three entries in the new top tens. S3 requires median absolute relative change ≤10% over edges positive at both budgets, dividing by the 2,048 distance. Preserve undefined ratios, count zeros and stop for any zero transition across the search. Stable group ID breaks exact ties.

Report Batch F diagnostics, per-query changes, extension usage and results split by whether either endpoint uses the extension. These breakdowns are descriptive. The panel has informed this amendment. Any pass applies only to this panel. Stop for researcher review on every outcome. No further doubling, estimator change, descriptor, calibration, confirmation, production graph or prediction freeze.

2026-12-19 08:29:23 UTC · Sampling completed before distance measurement. SHA-256 `8979c29d7deb993e519128498a5dcdefa48c5275820cf64295af5d0d39413a5f`. Original counts, seed, gates and panel retained.

2026-12-19 08:31:27 UTC · [E-WP03-004 A01](RESULTS.md#batch-g) stopped at S3. Verdict SHA-256 `016ce0e6d4ae3debfce5cc6f448dc53a7832eee3d2da104ca1f0f8ff8d758100`. The subsequent dense recount and cached replay confirmed this outcome. No threshold or panel changes. Confirmation remains unused.

### Batch H amendment

Sat Dec 19 08:41:54 UTC 2026 · E-WP03-005 A01, [D008-C / H](DECISIONS.md#batch-h). Run [fixtures](TEST_PLAN.md#batch-h-checks) first. Keep Batch G population, 16 training queries, original clouds, float64 precision and stable group ties. H2 measures [point-to-surface distances](TECHNICAL_SPEC.md#batch-h-geometry) on all 160 historical edges. Record signed means of point-to-point change, residual surface change and change in target excess. No H2 S3 gate. Project both searches from serial H2 kernel time scaled by total endpoint cuboid counts over unique pairs and divided by four workers. Pause above 1,800 s.

H3 uses separate exhaustive searches at 2,048 and 4,096 on this panel only. Apply the [Batch G gates](#batch-g-amendment) unchanged to the new 2,048 top tens including displaced edges. Report matched neighbourhood agreement, per-query and stratum diagnostics, zeros, runtime and memory. Stop on integrity failure, distinct-group zero or numerical near-zero, zero transition or completion. No automatic adoption, D011, confirmation, model evaluation or prediction freeze.

2026-12-19 08:43:49 UTC · H2 complete before H3. Matched report `279ce96d2fb2bae695f45181f1fa2067d2e2660c972bd00641bf92b94af5044f`, timing `02b2a0cf9ce8bd5ab5e90c70e6bd26c2e54b8dc34a5869814797f1f1a7997992`. Projected search 12.22 s. Integrity checks passed. H3 eligible.

2026-12-19 08:44:31 UTC · [H3](RESULTS.md#batch-h) passed all three panel gates. Verdict `0de23f37d1a5254f372b7e75b06af8f7541b2c78de63bde8fb7852418c2191f8`. Validation closed without production adoption, D011 or confirmation.

### Batch I retrieval

Sat Dec 19 12:28:11 UTC 2026 · E-WP03-006 A01. [D008-C and D011](DECISIONS.md#batch-i) use the [analytic grid and PS](TECHNICAL_SPEC.md#batch-i-retrieval). Lock the original Batch E calibration queries and unused [Batch F confirmation panel](#batch-f-amendment) before descriptors. Keep the 2,950 internal training groups and D013-D restrictions. No reuse of spent Batch E confirmation as queries.

Calibrate prefixes 256, 384, 512. Apply the [Batch E T11 gates](#batch-e-retrieval) unchanged against exhaustive PS on each panel. Freeze the smallest passing length and evidence digest before scoring only that length once on confirmation. No passing length or failed confirmation stops production. Rank by distance then stable group ID. Record ties, top-one and top-three recovery, misses by rank, query coverage, strata, weighted recall and absolute and relative rank-distance inflation as descriptive evidence.

Use four CPU workers. Project remaining work from calibration time per new unique pair and remaining requests, conservatively including all directed production requests. Pause above 1,800 seconds. Stop on [integrity failure](TEST_PLAN.md#batch-i-checks), distinct-group zeros or near-zeros, or after verified graph production. No threshold changes, new descriptor, predictors or model work.

2026-12-19 12:30:53 UTC · Calibration selected **384** before confirmation. Prepared SHA-256 `4122e35483252c78614e9f88e0f6d2dbd5ff91c7bf214c68fc3caf2cd981a16a`. Selection SHA-256 `569fd7bbd5ff9a4ebc6b5d5a3fb9bcb0bf7b5be1e62b02913038e2683fd8ac21`. Projected remaining time 185.41 s. Only this length is eligible for the locked fresh panel.

2026-12-19 12:32:02 UTC · [E-WP03-006](RESULTS.md#batch-i) closed after R1 failed at 384. Confirmation SHA-256 `624475d3f9c3fd6730ab3358943507989daf3fd5611834e70de4fa2838aa05b5`. Batch F confirmation spent. No alternative length assessed. Cache replay reproduced the original verdict.

### Batch J retrieval

Sat Dec 19 12:41:15 UTC 2026 · E-WP03-007 A01. [D011 / J](DECISIONS.md#batch-j) fixes **512** before new query selection. Independently recount the Batch I calibration at 512 (620/640, coverage 61/64 and all strata passing). Preserve the original 384 selection and both failed confirmation records. Retain [Batch I geometry and graph conventions](TECHNICAL_SPEC.md#batch-i-retrieval).

Exclude all 192 prior query groups (Batch E calibration and confirmation, Batch F confirmation) from new query selection only. Use ascending SHA-256 of compact JSON [seed, group] with seed `3dprimrep-wp03-confirmation-v3`, 16 fresh queries per original stratum. Seal membership before scoring. All 2,950 groups remain searchable with self excluded. Reuse only compatible verified PS pairs. No alternative settings on any spent panel.

Apply [T11](#batch-e-retrieval) once at 512. Require ≥608/640, ≥58 queries recovering eight or more and ≥136/160 in every stratum. Retain [Batch I diagnostics](#batch-i-retrieval) and report the five weakest queries' share of misses. Preserve four CPU workers, 1,800 s projected remaining limit and zero/near-zero review. Only a pass permits the 29,500-edge graph and [checks](TEST_PLAN.md#batch-j-checks). Stop after verification or any failure. No automatic escalation or predictor work.

2026-12-19 12:42:30 UTC · Calibration recount agreed. Frozen fixed-512 configuration and v3 query membership SHA-256 `e10f94f247f1c42fa449b8acffe151dc77942e8ff54f24f0ca0d516380c710e4`. Projected search 239.20 s before scoring.

2026-12-19 12:43:14 UTC · v3 spent. The sole 512 attempt passed R1–R3. Confirmation SHA-256 `5905fb13522bc18b8c8e6a6f249891a5100d93fb736cbe4b0151d5b2d33588af`. The independent recount unlocked conditional production.

2026-12-19 12:45:19 UTC · Production record `e5a63c226e0362387ecb5c0976db67ca212bca32984defa0f612919a3ef481f9`. [Batch J](RESULTS.md#batch-j) closed after subsequent graph verification. No downstream predictions or comparison outcomes.

## Data-only selector

For each eligible rule, collect its P1 distortion and tie summaries, P2 Gaussian and empirical measurements, P3 value and validity flags from the same permitted pool. The output is a recommended ordering plus an auditable ranking or an explicit unresolved result under the approved fallback. Differentiate a predictor's own ranking from the combined recommendation.

Before application, record exactly which components enter, their preferred directions, score transforms, weights or fitted parameters, aggregation, treatment of missing measurements, tie threshold, ambiguity policy and default. Record close alternatives and compute consumed. D012 remains open. No selector is defined merely by listing the predictors. Training curves may inform development on chairs after F01 is evaluated, but never serve as inputs to a data-only recommendation for the setting being predicted.

## F01

**Pre-pilot prediction freeze · UNSTARTED.** Complete before comparative pilot training and before inspecting any ordering-dependent outcomes, including controls or benchmarks that might reveal the answer. Set the metric, target, noise rule and failure criteria before training. If a preliminary timing job cannot be insulated, freeze first. Log any prior exposure and classify affected analysis as exploratory.

Append a dated snapshot with the following fields.

- Freeze ID, UTC timestamp, researcher, code revision, configuration, split and input hashes, applicable decision revisions and durable snapshot digest or immutable version reference.
- Candidate rules and default, control allocation, feature definitions, training-only transforms, masking, acceptable inputs and neighbour audit.
- For each predictor, preserve numerical scores, predicted order, ties, expected directions and reasons. Include the pilot recommendation or the exact declared ambiguity, without retrospectively selecting the best predictor.
- Fixed run grid, budget, seed pairing, checkpoints, evaluation sample policy, comparisons, target attainment rule, uncertainty procedure and criteria for a failed prediction. State which exploratory analyses are excluded.
- Evidence that the snapshot predates access to comparative outcomes. Preserve a copy outside ephemeral storage before releasing outcomes.

## F02

**Pre-transfer selector freeze · UNSTARTED, conditional on a continue verdict.** After the chairs analysis, record each pilot-informed change relative to F01 and its rationale. Treat the chair outcomes used to refine the selector as development evidence.

Before transfer evaluation, append a separate dated snapshot with the same identity and durability fields. Include the complete executable scoring rule in words or equations, all fitted parameters, thresholds, fallback, eligible candidates, transfer category, allowed target transforms and data inputs, comparator settings, budget and failure criteria. Specify what is learned on chairs versus recomputed mechanically on target training data. Apply unchanged, then record the target recommendation before inspecting comparative transfer outcomes. Never use target results to justify the original freeze.

## Comparisons and core figure

Use the same source geometries, evaluation procedure, model budget and paired seeds across orderings. Isolate deliberately changed factors in controls. Report the padding contrast, sorted versus fixed random and no-index-embedding arm separately from credible-rule comparisons. Do not require reproduction of an external paper's numerical effect.

Plot held-out quality against cumulative GPU-hours, with separate panels for available dataset sizes. Include early and late checkpoints. State the primary target, checkpoint crossing rule and treatment of runs that never reach it under D015. Report unachieved targets explicitly. Never extrapolate a crossing from missing runs.

| Comparator | Selection and cost boundary |
|---|---|
| Data-only recommendation | Use the relevant frozen prediction. Include selector feature and graph costs plus the chosen training, generation and evaluation path. |
| Strongest fixed ordering | Identify the fixed rule and its selection evidence before the evaluation being claimed. Distinguish the prespecified obvious default if different. |
| Short-run selection | Train every candidate briefly, choose with validation, continue the selected run. Prespecify a short-budget sweep, report its best validation-selected setting and disclose all trial and tuning costs. Do not choose using test performance. |
| Hindsight best | Show the best observed candidate under the declared criterion as a retrospective bound. Report the search cost separately. It cannot be deployed as a prediction. |

Use the [cost ledger rules](GUIDELINES.md#compute-accounting). Mark unsupported curves and cells untested. A baseline estimated from stored checkpoints must be identified as a reconstruction with its assumptions and cost components. No additional runs are implied by this figure.

### Metric contract

Declare a common sampling and Chamfer distance convention, including point count, surface weighting, distance power, directional reduction, scaling and ties (D013). Evaluate generated and reference shapes with the same procedure.

- **1-NNA** is leave-one-out nearest-neighbour source classification accuracy on pooled real and generated shapes. With balanced counts, chance is about 50%. Specify the direction and handling of values below chance before ranking.
- **COV** is the fraction of distinct reference shapes selected as nearest references by generated shapes. Higher coverage is preferred.
- **MMD** here means minimum matching distance, the average over reference shapes of the distance to the closest generated shape. Lower is preferred.

### Two uncertainty sources

1. **Training seeds.** Keep per-seed results for each rule. Compute paired differences using the same seed IDs across arms and report the individual differences and their spread. Account for missing pairs. Multiple checkpoints of one seed are dependent.
2. **Evaluation samples.** Conditional on trained checkpoints, bootstrap held-out shapes with paired resampling across arms. Recompute the metric for each resample. Specify how generated samples, duplicate draws and nearest-neighbour self-exclusion are handled. Record bootstrap seed, replicates, interval level and method.

A meaningful gap must exceed both sources under the predeclared D015 criterion. Report them separately. Resampling cannot create more trained models. Three seeds provide limited precision. Do not invent a combined threshold or infer a tie from an imprecise estimate.

### Two scaling comparisons

| Question | Hold fixed | Vary and report |
|---|---|---|
| Does the advantage last longer? | Training shape IDs, rule, seed and run | Checkpoints within that run, with steps, epochs and cumulative time |
| Does the advantage survive more data? | Evaluation IDs, matched rules and seeds, approved budget convention | Training subset IDs and sizes, with steps, epochs and compute for each |

Three orderings multiplied by three seeds give nine pilot cells at one dataset size. Checkpoints can establish duration evidence within these cells. Without separately trained sizes, dataset-size scaling stays **untested**. D016 controls any additional allocation.

## Historical records

No snapshots or amendments exist. Append each snapshot under a new dated heading with its freeze ID. After a freeze, append an amendment with UTC timestamp, affected ID and digest, revised text, reason, exposure to outcomes, approval reference and effect on confirmatory claims. Preserve the prior snapshot byte-for-byte.

### Batch K measurements

2026-12-19 12:56 UTC · E-WP03-002 K A01 registered before scoring. Use [Batch K](DECISIONS.md#batch-k) on the locked Batch J graph SHA-256 c50b930180aa488944d1de980220f363148f5a474a362bc81368a9e6b7eb4561. Verify membership, 2,950 training groups, 29,500 directed edges, 8,450 equal counts and strictly positive PS above Batch J review tolerance. Stop on input, scale or fixture failure. Zero denominators are undefined and require review.

For each pilot rule and fixed random report pooled primary P1 median and linear p95 (lower favourable), squared block contributions, query support and absolute count-gap strata 0,1,2,3,4–6,7+. Report equal-count and full-vector sensitivities. Apply synthetic scalar gap rules to real data. Count Hilbert collisions only, no random key statistic. Report valid-only D010 P3 (higher favourable), block scatter and slot support. Rank each score separately preserving exact ties. No predictor combination, pilot prediction, P2 or F01. Recount independently and replay before acceptance.

### Batch L measurements

2026-12-19 13:06 UTC · E-WP03-002 L A01 before computation. [D009-C](DECISIONS.md#batch-l) after observing Batch K. All four K views, unchanged 2,950 training groups. Primary lower integrated Gaussian VIV on full 663 coordinates. Geometry-only sensitivity, presence invariance and complete spectra per [spec](TECHNICAL_SPEC.md#batch-l-p2). No rank required for acceptance.

Lock 128 queries by proportional largest remainders across counts 3–6, 7–10, 11–16, 17–51 (lower stratum first on equal remainders). Within strata take smallest SHA-256 of compact JSON ["3dprimrep-d009c-query-v1",group]. Sort selected and remaining IDs independently. Refit K transform and Hilbert bounds using only the 2,822 references for empirical and matched Gaussian calculations. No validation, test or transfer access. No graph conditioning.

Use PCG64 20261220 with 32 independent float64 draws per query in sorted query, draw, canonical geometry slot, channel order. Permute real noise blocks with query primitives, leave absent slots fixed. Reuse across rules and times 0.3 through 0.7 by 0.1. Report each time separately, 0.5 central. No empirical integral or time selection.

Use D009-B conditional Monte Carlo SE per rule and all six paired differences. Percentile 95% intervals from 1,000 common within-stratum resamples of query means with replacement, reference bank fixed. Bootstrap PCG64 child stream via SeedSequence(20261220, spawn_key=(1,)). Keep all observations. Report ESS, peak weights, rates ESS < 2 or peak ≥ 0.99, posterior mass and available counts below/equal/above query cardinality, overall and by query stratum. Flag rule/time when union rate ≥ 50%, descriptive only. Stop on [correctness failure](TEST_PLAN.md#batch-l-checks), reassess CPU measurement at 15 minutes. No automatic follow-up.
