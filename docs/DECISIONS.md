# Scientific decision register

This is the sole authority for decision status. The researcher approved the documentation structure and scope on 2026-12-18. That approval does not select any option below. **Recommendations are discussion proposals only.** No numerical setting below becomes a default through silence.

Use the [roadmap](SPRINT_0.md) to identify affected work. Block only the dependent operation. For example, counting leaves does not require approving a cap. For new uncertainties, append a permanent ID and record the affected work, available choices and consequences before seeking a decision.

## Representation and ordering

| ID | Status | Question and affected work | Recommendation and rationale | Alternative or point to resolve |
|---|---|---|---|---|
| D001 | [APPROVED · K](#batch-k) + [B](#batch-b) | Pilot rules and random control · WP01, WP04, WP05 | Compare volume, height and Hilbert to cover distinct credible rules. Cost the fixed random control separately. | Substitute a validated declaration rule or another axis. Decide control allocation, volume direction, secondary and final keys, Hilbert quantisation and random seed policy. |
| D002 | [APPROVED · D](#batch-d) | Canonical box representation · WP01, WP02 | Compare equivalent right-handed signed axis permutations using a deterministic key. Preserve geometry and the original transform for audit. | Choose rotation encoding, equal-side convention, treatment of imperfect frames, physical scale, precision and reconstruction tolerance. A nearest-reference frame has its own ties. |
| D003 | [APPROVED · C](#batch-c) | Declaration audit and ambiguous lineage · WP02 | Review a prespecified sample by category using independently identified part types and relative positions. Require verifiable consistency before admission. | Set sample, adjudication and pass criterion. Resolve translated groups, nested symmetry and indistinguishable copies. Drop this arm if the check fails. |
| D004 | [APPROVED · D](#batch-d) | Exceptional slot cap · WP02, WP04 | Retain the observed maximum under the proposal whenever feasible. Quantify the memory and exclusion cost of any alternative. | Approve any cap, eligibility population, handling of overflows and IDs excluded before applying it. No silent truncation. |
| D005 | [APPROVED · K](#batch-k) + [A](#batch-a) | Shared or ordering-specific standardisation · WP01, WP03, WP04, WP05 | Pool valid training boxes by channel and reuse one transform across orderings to reduce a scale confound. | Per-ordering or per-slot statistics may absorb ordering effects. Specify fit pool, reuse across sizes and constant channels. |
| D006 | [APPROVED · K](#batch-k) + [A](#batch-a) | Padding, masks and existence · WP01, WP02, WP04, WP05 | Separate existence from padded geometry. Specify the positive control independently of the main treatment. | Compare explicit padding with masked treatment. Decide sentinel, standardisation, noise, loss, predictor masks, generated presence decoding and empty predictions. |
| D007 | [APPROVED · K](#batch-k) + [A](#batch-a) | Scaling and relative channel weights · WP01–WP05 | Use a common documented geometry scale and fixed block weights so results are comparable. | Choose raw versus normalised units, dimension and orientation parameterisation, relative centre, size, rotation and presence weights, and where applied. |

## Measurement and selection

| ID | Status | Question and affected work | Recommendation and rationale | Alternative or point to resolve |
|---|---|---|---|---|
| D008 | [APPROVED · K](#batch-k) + [B](#batch-b) + [C](#batch-e) + [F](#batch-f) + [G](#batch-g) + [H](#batch-h) + [I](#batch-i) | P1 distances and ties · WP01–WP03, WP05 | Use a declared vector norm and shared shape distance. Report a robust centre and upper tail, counting zero denominators separately. | Select distance powers, reduction, duplicate policy, tie denominator and near-tie threshold in the chosen units. Compare absolute with relative gaps. |
| D009 | [APPROVED · L](#batch-l) + [A](#batch-a) + [B](#d009-b) | P2 estimation · WP01, WP03, WP05 | Reuse the documented input transform. Pair the integrated Gaussian score with mid-time empirical checks on queries withheld inside training. | Choose covariance estimator, treatment of masking and rank deficiency, times, support diagnostic, sample count and normalisation. Avoid late-time empirical conclusions. |
| D010 | [APPROVED · B](#batch-b) | P3 definition · WP01, WP03, WP05 | Consider dispersion of valid box attributes within each slot, checked against known toy identities. This needs no real semantic labels. | Compare cross-neighbour agreement of slot attributes. Resolve missing slots, aggregation, direction and whether the measure simply repeats P1. |
| D011 | [APPROVED · J](#batch-j) | Neighbours · WP03 | Use an invariant descriptor of pooled box geometry and select shortlist length by measured recall against exhaustive queries. | Consider a coarse occupancy descriptor. Fix descriptor, query subset, neighbour count, tie policy, recall floor and response to failure before validation. |
| D012 | PENDING APPROVAL | Selector and baselines · WP03–WP05, transfer | Consider a transparent rank aggregation with fixed directions and an explicit fallback for ambiguity, inspectable with few pilot settings. | Compare a single prespecified predictor. Decide weights, missing scores, tie rule, confidence threshold, default rule, baseline sweep and which adjustments may use chairs. |
| D013 | [PARTIAL · K](#batch-k) + [C](#batch-c) + [D](#batch-e) | Splits, allowed inputs and evaluation · WP02–WP05, transfer | Group shape identities before splitting and keep predictor fitting and internal queries within training. Use identical evaluation settings for every arm. | Choose fractions, duplicate grouping, census access, validation use, transfer inputs, point sampling, Chamfer convention, metric ties and generated/reference counts. |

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
| 2026-12-18 | D002 / C | Researcher, WP02 Batch C | Native execution, float64 raw diagnostics and SVD candidates only. Quarantine whole shapes with invalid geometry. Separate negative determinants. | E-WP02-001. No automatic projection, repair, rescaling, acceptance threshold or cap. |
| 2026-12-18 | D003 / C | Researcher, WP02 Batch C | Instrument original executor. Preserve full instance paths. Source-adjacent copies by statement and generation index, copied subtrees kept together. Blinded chair audit per [protocol](PREREGISTRATION.md#declaration-audit). | E-WP02-001 onward. Declaration eligibility depends on the audit. Transfer audits deferred. |
| 2026-12-18 | D013 / C | Researcher, WP02 Batch C | [Structural census and split rules](PREREGISTRATION.md#structural-census) protect held-out evaluation. | E-WP02-001 onward. Final evaluation metrics and duplicate weighting remain open. |
| 2026-12-18 | D002-D | Researcher, Batch D | [Bounded projection](#batch-d), native coordinates and independent reconstruction. | E-WP02-002 onward. No unapproved repairs or exclusions. |
| 2026-12-18 | D004-A | Researcher, Batch D | Fixed maximum eligible count per category. | E-WP02-002 onward. Any exceptional cap requires new approval. |
| 2026-12-19 | D011 | Researcher, Batch E | [Retrieval protocol](PREREGISTRATION.md#batch-e-retrieval). | E-WP03-001. Approval of protocol precedes empirical acceptance. |
| 2026-12-19 | D008-C | Researcher, Batch E | [Surface distances and ties](TECHNICAL_SPEC.md#wp03-geometry). | Graph denominator and scalar gaps only. Numerator and final predictor reduction pending. |
| 2026-12-19 | D013-D | Researcher, Batch E | Training-only geometry groups and independent query panels. | No model duplicate weighting or generative evaluation policy. |
| 2026-12-19 | D008-C / F | Researcher, Batch F | [Sampling stability gates](PREREGISTRATION.md#batch-f-amendment). | E-WP03-003 only. No change to evaluation or the P1 numerator. |
| 2026-12-19 | D011 / F | Researcher, Batch F | [Revised shortlist and panel](PREREGISTRATION.md#batch-f-amendment). | Conditional on sampling acceptance. No revision of the previous verdict. |
| 2026-12-19 | D008-C / G | Researcher, Batch G | [Bounded stability check and Sobol extension](PREREGISTRATION.md#batch-g-amendment). | E-WP03-004 only. Stop for review regardless of outcome. |

### Batch A

The researcher explicitly approved the five portions above for Day 1. The recommendation columns remain discussion history. Only the adopted portions in the log are active. All unresolved parts remain **PENDING APPROVAL**, including any application of synthetic-only conventions to real data. No pilot or transfer freeze has occurred.

### Batch B

The researcher approved Batch B on 19 December 2026 IST (18 December UTC). Use the [synthetic acceptance checks](TEST_PLAN.md#batch-b-numerical-checks). D001 and D008 are partial. D010 settles the statistic only. All other open portions of the register remain pending. Correctness on the fixture cannot dictate a pilot ordering or justify fitting a selector.

### D009-B

Approved 19 December IST (18 December UTC) for the T03 synthetic validation only, including the sign-group diagnostic and [E1–E20 checks](TEST_PLAN.md#d009-b-checks). Do not remove low-support observations or turn diagnostic flags into selector rules. D009-C was pending until [Batch L](#batch-l) for real-data covariance, reference and query budgets, times, estimator approximations, masking, normalisation and support thresholds. No change to other decisions or either freeze.

### Batch C

Approved 19 December 2026 IST (18 December UTC) through the WP02 structural census. Bring training-only diagnostics and structural counts back for D002 final acceptance and D004 review. Only after review, finalise the canonical dataset and frozen partitions and conduct the scored audit. D018 still governs redistribution. No authorisation to train, score transfer candidates or publish data.

### Census review

Historical proposal after [E-WP02-001](RESULTS.md#structural-census), 18 December UTC. Adopted below in [Batch D](#batch-d).

- **D002** · For positive frames, leave exact rotations intact. For other finite positive-determinant frames with positive lengths, propose float64 nearest-rotation projection only if Gram Frobenius error, absolute determinant error and maximum axis norm error each stay within 1e-6, and both frame Frobenius change and maximum relative corner displacement stay within 5e-7. The rounded limits allow modest headroom above internal training-chair maxima. Retain raw observations and verify Batch A reconstruction separately against the accepted frame. Quarantine the whole shape on any failure for review. A strict rejection rule would avoid projection but risks excluding many chairs for small numerical errors. Recheck grouping and split membership after any change.
- **D004** · Prefer the maximum eligible count in each category. This preserves the full population. The observed padding burden may warrant testing an exceptional cap if measured resource costs later justify it. Report every affected ID privately and counts by split before any exclusions. Padding treatment and model costs are separate decisions.

### Batch D

Approved 19 December 2026 IST (18 December UTC). Adopt the five inclusive [census review](#census-review) limits for every category and split, with no retuning. D002-D preserves native units, centres, full lengths and raw observations. Use float64 bounded SVD projection, then Batch A canonicalisation and two-column reconstruction within 1e-9 of the longest side. Quarantine whole shapes for review. Reconcile exact identities, provenance and partition boundaries before freezing. D004-A fixes the maximum eligible count per category across partitions, orderings, seeds, training durations and training-set sizes. No truncation or exceptional cap. Reconsider 35 for chairs only with resource evidence and new approval. All other open decisions retain their status.

### Batch E

Approved 19 December 2026 before retrieval. D011 governs the [shortlist and confirmation gates](PREREGISTRATION.md#batch-e-retrieval), D008-C governs the [geometry convention](TECHNICAL_SPEC.md#wp03-geometry), and D013-D restricts the graph to internal training chair groups. Keep program mappings and all cardinalities. A graph representative has no authority over declaration, program weighting or model training. Keep the real representation numerator, unequal-count penalty, scaling, final aggregation, evaluation and other unresolved choices pending. No selector, training or transfer experiments.

### Retrieval review

Historical proposal superseded by [Batch F](#batch-f). [E-WP03-001](RESULTS.md#batch-e) failed confirmation. Preserve the original equal-stratum gates and retire the exposed confirmation panel for tuning and future confirmation. Proposed next attempt would keep 512 samples and the descriptor fixed, extend calibration to 384 and 512 candidates, then assess only the smallest passing length on a newly committed, disjoint confirmation panel. This isolates shortlist error at additional cost. Separately review whether the [sampling sensitivity](RESULTS.md#batch-e) warrants changing resolution first. Changing resolution changes the reference neighbours, costs and all dependent caches. No revised configuration, seed or confirmation panel has been selected or tested.

### Batch F

Approved 19 December 2026 before new measurements. Apply the [prospective amendment](PREREGISTRATION.md#batch-f-amendment) to D008-C and D011. Keep D013-D, exact group membership, native geometry and all open decisions unchanged. Stop on any failed stage for review. No approval for another resolution, alternate descriptor, relaxed thresholds, new predictors or model work.

### Sampling review

Historical D008-C proposal, resolved by [Batch G](#batch-g) after [E-WP03-003](RESULTS.md#batch-f). WP03 remains blocked. Recommend one paired 2,048 versus 4,096 diagnostic on the same queries with the same gates, using the 2,048 top ten as reference. This would test whether the denominator stabilises at a higher cost. The largest observed face allocation would outgrow the original Sobol block. Approve a deterministic extension preserving prior face prefixes and avoiding block reuse before any such run. An alternative is to pause and reconsider the distance estimator. Either path needs a prospective amendment. No automatic resolution escalation, change to the S3 limit or reuse of a failed calibration. Revisit the D011 reference resolution before any new shortlist work. Keep the fresh confirmation panel sealed.

### Batch G

Approved 19 December 2026 before measurements. G1–G7 cover one [paired diagnostic](PREREGISTRATION.md#batch-g-amendment) and [S-B](TECHNICAL_SPEC.md#batch-g-sampling). Additional disjoint blocks preserve the original sample locations while covering large faces. Retain the current estimator and thresholds to isolate resolution sensitivity. D011 remains suspended. All other open decisions retain their status.

### Distance estimator review

Historical proposal resolved for validation by [Batch H](#batch-h) following [Batch G](RESULTS.md#batch-g). Neither tested candidate met the registered distance stability gate. No resolution is accepted for production. D011 remains suspended. Recommend reviewing symmetric sampled point-to-cuboid-boundary distances as a potential alternative to sampled point-to-point Chamfer. This would remove target-cloud spacing from the nearest-surface calculation while retaining source sampling. It would require a new protocol, geometric fixtures, overlap and internal-face conventions, cost comparison and revalidation. The other option is to retain the current estimator and pause graph use. No automatic doubling, threshold revision, estimator development or new measurements are authorised.

### Batch H

19 December 2026 · Researcher approved D008-C H1–H11 for [staged validation](PREREGISTRATION.md#batch-h-amendment) only. Analytic target boundaries isolate target sampling while preserving primitive surfaces. Production adoption, D011 resumption and all remaining scientific choices require separate review.

### Surface adoption

Historical proposal approved in [Batch I](#batch-i) after [E-WP03-005](RESULTS.md#batch-h). Recommend PS at 2,048 for WP03 chair graph validation. It passed all stability gates and removes target discretisation on the registered surface support. Different neighbourhoods require fresh calibration against PS before any confirmation. Alternatively defer adoption for additional scrutiny of internal surfaces and duplicate support. No new work authorised.

### Batch I

19 December 2026 · Researcher approved I1–I17. Adopt Batch H PS at 2,048 for the WP03 chair geometry denominator, validation and reranking. Use the analytic descriptor to eliminate target-cloud discretisation. [Conditional production](PREREGISTRATION.md#batch-i-retrieval) requires both T11 passes and graph integrity. Remaining representation, predictor, evaluation and model choices retain their status.

### Batch I review

Historical proposal resolved by [Batch J](#batch-j). [E-WP03-006](RESULTS.md#batch-i) failed R1 on the sole confirmation attempt. Retire the Batch F panel for confirmation and tuning. D008-C adoption stands. Recommend reviewing a larger fixed shortlist against a new disjoint panel, weighing increased PS cost against changing grid resolution. Calibration alone cannot establish success. No selection, new panel, measurements or graph authorised.

### Batch J

19 December 2026 · Researcher approved D011 J1–J17, [one fixed-512 attempt](PREREGISTRATION.md#batch-j-retrieval) and conditional production. This increases coverage using existing calibration evidence after the 384 failure. Retain all historical verdicts and unresolved decisions. No extension to Sprint 0.

### Batch K

19 December 2026 · Researcher approved K1–K34 in full. The [implementation contract](TECHNICAL_SPEC.md#batch-k-representation) and [prospective analysis](PREREGISTRATION.md#batch-k-measurements) apply from E-WP03-002 K. Earlier options in the table are historical.

- D001 · Height is the fixed default. Volume and Hilbert provide size and locality comparisons. Defer declaration given the narrow sibling pass and weaker flattened agreement. Fixed random is a separate control outside the nine cells, initially one matched seed subject to D014.
- D005–D007 and D013 duplicate weighting only · One example per exact training geometry group for predictors and training. Share a fit across rules to avoid slot or ordering confounds. Refit within each permitted size. Separate geometry from presence so arbitrary pad values cannot dominate the primary loss.
- D008 · Preserve all directed edges given 21,050 unequal counts. Charge unit squared presence mismatch and retain matched-slot displacement. Equal-count filtering changes support and full padding introduces distance to the sentinel. Keep both as sensitivities. Use existing D010 for P3.
- Pending at Batch K close · D009-C (resolved in [Batch L](#batch-l)), D012, remaining D013 including invalid and empty output evaluation, D014–D018. No training, selector, GPU use, transfer, or F01 authorised by this batch.

### Batch L

19 December 2026 · Researcher approved D009-C1 through C11 in full for E-WP03-002 L. [Gaussian VIV](TECHNICAL_SPEC.md#batch-l-p2) provides the primary representation score. The complementary [held-out diagnostic](PREREGISTRATION.md#batch-l-measurements) checks departures from Gaussian behaviour with explicit support reporting. Full endpoint covariance avoids inconsistent pairwise masks. The full-vector proxy differs from the masked training objective. No additional standardisation, truncated posterior, automatic support exclusions or selector weights. D012, remaining D013 and D014–D018 remain **PENDING APPROVAL**. No F01, GPU use or model training.
