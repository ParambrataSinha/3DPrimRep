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
