# Scientific decision register

This is the sole authority for decision status. The researcher approved the documentation structure and scope on 2026-12-18. That approval does not select any option below. **Recommendations are discussion proposals only.** No numerical setting below becomes a default through silence.

Use the [roadmap](SPRINT_0.md) to identify affected work. Block only the dependent operation. For example, counting leaves does not require approving a cap. For new uncertainties, append a permanent ID and record the affected work, available choices and consequences before seeking a decision.

## Representation and ordering

| ID | Status | Question and affected work | Recommendation and rationale | Alternative or point to resolve |
|---|---|---|---|---|
| D001 | [PARTIAL · B](#batch-b) | Pilot rules and random control · WP01, WP04, WP05 | Compare volume, height and Hilbert to cover distinct credible rules. Cost the fixed random control separately. | Substitute a validated declaration rule or another axis. Decide control allocation, volume direction, secondary and final keys, Hilbert quantisation and random seed policy. |
| D002 | [PARTIAL · A](#batch-a) | Canonical box representation · WP01, WP02 | Compare equivalent right-handed signed axis permutations using a deterministic key. Preserve geometry and the original transform for audit. | Choose rotation encoding, equal-side convention, treatment of imperfect frames, physical scale, precision and reconstruction tolerance. A nearest-reference frame has its own ties. |
| D003 | PENDING APPROVAL | Declaration audit and ambiguous lineage · WP02 | Review a prespecified sample by category using independently identified part types and relative positions. Require verifiable consistency before admission. | Set sample, adjudication and pass criterion. Resolve translated groups, nested symmetry and indistinguishable copies. Drop this arm if the check fails. |
| D004 | PENDING APPROVAL | Exceptional slot cap · WP02, WP04 | Retain the observed maximum under the proposal whenever feasible. Quantify the memory and exclusion cost of any alternative. | Approve any cap, eligibility population, handling of overflows and IDs excluded before applying it. No silent truncation. |
| D005 | [PARTIAL · A](#batch-a) | Shared or ordering-specific standardisation · WP01, WP03, WP04, WP05 | Pool valid training boxes by channel and reuse one transform across orderings to reduce a scale confound. | Per-ordering or per-slot statistics may absorb ordering effects. Specify fit pool, reuse across sizes and constant channels. |
| D006 | [PARTIAL · A](#batch-a) | Padding, masks and existence · WP01, WP02, WP04, WP05 | Separate existence from padded geometry. Specify the positive control independently of the main treatment. | Compare explicit padding with masked treatment. Decide sentinel, standardisation, noise, loss, predictor masks, generated presence decoding and empty predictions. |
| D007 | [PARTIAL · A](#batch-a) | Scaling and relative channel weights · WP01–WP05 | Use a common documented geometry scale and fixed block weights so results are comparable. | Choose raw versus normalised units, dimension and orientation parameterisation, relative centre, size, rotation and presence weights, and where applied. |

## Measurement and selection

| ID | Status | Question and affected work | Recommendation and rationale | Alternative or point to resolve |
|---|---|---|---|---|
| D008 | [PARTIAL · B](#batch-b) | P1 distances and ties · WP01–WP03, WP05 | Use a declared vector norm and shared shape distance. Report a robust centre and upper tail, counting zero denominators separately. | Select distance powers, reduction, duplicate policy, tie denominator and near-tie threshold in the chosen units. Compare absolute with relative gaps. |
| D009 | [PARTIAL · A](#batch-a) + [B](#d009-b) | P2 estimation · WP01, WP03, WP05 | Reuse the documented input transform. Pair the integrated Gaussian score with mid-time empirical checks on queries withheld inside training. | Choose covariance estimator, treatment of masking and rank deficiency, times, support diagnostic, sample count and normalisation. Avoid late-time empirical conclusions. |
| D010 | [APPROVED · B](#batch-b) | P3 definition · WP01, WP03, WP05 | Consider dispersion of valid box attributes within each slot, checked against known toy identities. This needs no real semantic labels. | Compare cross-neighbour agreement of slot attributes. Resolve missing slots, aggregation, direction and whether the measure simply repeats P1. |
| D011 | PENDING APPROVAL | Neighbours · WP03 | Use an invariant descriptor of pooled box geometry and select shortlist length by measured recall against exhaustive queries. | Consider a coarse occupancy descriptor. Fix descriptor, query subset, neighbour count, tie policy, recall floor and response to failure before validation. |
| D012 | PENDING APPROVAL | Selector and baselines · WP03–WP05, transfer | Consider a transparent rank aggregation with fixed directions and an explicit fallback for ambiguity, inspectable with few pilot settings. | Compare a single prespecified predictor. Decide weights, missing scores, tie rule, confidence threshold, default rule, baseline sweep and which adjustments may use chairs. |
| D013 | PENDING APPROVAL | Splits, allowed inputs and evaluation · WP02–WP05, transfer | Group shape identities before splitting and keep predictor fitting and internal queries within training. Use identical evaluation settings for every arm. | Choose fractions, duplicate grouping, census access, validation use, transfer inputs, point sampling, Chamfer convention, metric ties and generated/reference counts. |

## Training, inference and stewardship

| ID | Status | Question and affected work | Recommendation and rationale | Alternative or point to resolve |
|---|---|---|---|---|
| D014 | PENDING APPROVAL | FM implementation and budget · WP04, WP05 | Use a small common architecture with paired seed IDs and resumable early and late checkpoints. Size the budget from a full benchmark. | Fix depth, width, embeddings, optimiser, batch size, learning schedule, seeds, precision, solver, checkpoint policy, control allocation and resource cap. |
| D015 | PENDING APPROVAL | Success target and uncertainty · WP04, WP05 | Specify a primary quality target and paired differences. Require a meaningful gap beyond both seed spread and evaluation uncertainty. | Select primary metric or joint rule, target, seed statistic, bootstrap unit, interval level, repetitions, comparison rule, persistence and prediction failure criteria before training. |
| D016 | PENDING APPROVAL | Scaling schedule · WP04, WP05 | Use within-run checkpoints for duration. If approved, use nested training subsets at matched optimisation steps to isolate data effects. | Match epochs or compute instead. Fix sizes, budgets, evaluation checkpoints and what can be supported by nine runs. Additional training requires explicit allocation. |
| D017 | PENDING APPROVAL | Mixed hardware · WP04, WP05 | Prefer matched end-to-end timings on one GPU type for cost claims. Preserve actual measurements by hardware. | If hardware varies, approve matched workload, precision, calibration repetitions and uncertainty before conversion, or leave costs stratified. |
| D018 | PENDING APPROVAL | Licensing and redistribution · WP02, WP05, release | Review the pinned source and applicable data terms before sharing programs, derived data, checkpoints or results. Keep local artifact references private meanwhile. | Decide which materials may be distributed and whether to provide regeneration instructions only. No rights determination has been made. |

## Approval and amendment log

Append one entry per explicit decision. Update the corresponding status above and point to the entry. Preserve superseded entries, prior freezes and contrary observations. If approval resolves only part of a row, record that scope and keep the remainder pending.

| UTC date | ID and revision | Researcher approval reference | Exact adopted choice and rationale | Affected records, runs and effective boundary |
|---|---|---|---|---|
| 2026-12-18 | D002 / A | Researcher, Day 1 Batch A | Closest-to-identity right-handed representative avoids dimension-driven swaps. Resolve exact ties lexicographically. Keep two rotation columns, 12 geometry channels plus existence. Float64 synthetic checks with corner error at most 1e-9 times characteristic length, float32 model inputs. | Effective before E-WP01-001. Real-executor validity and repair thresholds, real-data scale and frame handling. |
| 2026-12-18 | D005 / A | Researcher, Day 1 Batch A | Pool valid training boxes once across slots before ordering. Share population mean and standard deviation across orderings to preserve slot structure. Use scale one for constant channels. | Effective before E-WP01-001. Reuse across different training-size pools and near-constant variance floor remain open. |
| 2026-12-18 | D006 / A | Researcher, Day 1 Batch A | Separate existence mask, append zero padding after standardisation, exclude absent geometry from fitting and geometric comparisons. Avoid pad contamination. | Effective before E-WP01-001. FM noise, loss, presence weighting and decoding, empty generations, P2 covariance handling and control design. |
| 2026-12-18 | D007 / A | Researcher, Day 1 Batch A | Synthetic validation only. Divide standardised centre, full-length and rotation blocks by the square roots of their widths to balance nominal contributions. | Effective before E-WP01-001. Real-data scaling, near-constant channels and presence weights. |
| 2026-12-18 | D009 / A | Researcher, Day 1 Batch A | Synthetic validation only. Test conditional variance, atomic wall and integrated Gaussian VIV, including singular spectra and rescaling. See [test tolerances](TEST_PLAN.md#batch-a-numerical-checks). | Effective before E-WP01-001. Real covariance estimator, support diagnostic, empirical times, normalisation and sample budget. |
| 2026-12-18 | D001 / B | Researcher, Day 1 Batch B | [Four scalar keys](TECHNICAL_SPEC.md#candidate-rules), exact comparisons and geometry-first fallback to avoid inherited traversal order. | E-WP01-002 onward. Pilot roster, random policy, Hilbert and declaration eligibility remain open. |
| 2026-12-18 | D008 / B | Researcher, Day 1 Batch B | [Synthetic P1](TECHNICAL_SPEC.md#synthetic-p1) uses compatible linear distance scales, separates ties from sorting and counts undefined ratios. | E-WP01-002. Real sampling, unequal cardinality, real near-tie thresholds and graph aggregation remain open. |
| 2026-12-18 | D010 / B | Researcher, Day 1 Batch B | [Normalised slot dispersion](TECHNICAL_SPEC.md#slot-consistency) with support, component and zero-variance reporting. No labels required. | E-WP01-002 onward. Use only on approved input representations. No real-data preprocessing or selector approval implied. |
| 2026-12-18 | D009 / B | Researcher, Day 1 D009-B | [Empirical P2 protocol](TECHNICAL_SPEC.md#empirical-p2) with disjoint synthetic queries, paired noise, independent numerical checks and perturbation-sign support. | E-WP01-003. D009-C real-data choices and D012 aggregation remain pending. |

### Batch A

The researcher explicitly approved the five portions above for Day 1. The recommendation columns remain discussion history. Only the adopted portions in the log are active. All unresolved parts remain **PENDING APPROVAL**, including any application of synthetic-only conventions to real data. No pilot or transfer freeze has occurred.

### Batch B

The researcher approved Batch B on 19 December 2026 IST (18 December UTC). Use the [synthetic acceptance checks](TEST_PLAN.md#batch-b-numerical-checks). D001 and D008 are partial. D010 settles the statistic only. All other open portions of the register remain pending. Correctness on the fixture cannot dictate a pilot ordering or justify fitting a selector.

### D009-B

Approved 19 December IST (18 December UTC) for the T03 synthetic validation only, including the sign-group diagnostic and [E1–E20 checks](TEST_PLAN.md#d009-b-checks). Do not remove low-support observations or turn diagnostic flags into selector rules. D009-C remains **PENDING APPROVAL** for real-data covariance, reference and query budgets, times, estimator approximations, masking, normalisation and support thresholds. No change to other decisions or either freeze.
