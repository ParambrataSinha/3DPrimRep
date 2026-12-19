# Sprint 0 · 14-day roadmap

One researcher owns this sprint. The later three-person team is outside this schedule. Days are relative to the start of research work. Overlap indicates scheduling flexibility for one person with intermittent GPU access. Use the [handoff](HANDOFF.md) for the current session and the [decision register](DECISIONS.md) for authority.

## Progress

19 December 2026 UTC is Day 2 of 14, counting [Day 1](RESULTS.md#day-1) on 18 December. Original Day 14 remains 31 December. The researcher advanced the finish target to **20 December 2026**. Original windows below are planning references. No extension. Three packages of data and predictor work complete, zero of nine pilots. F01 remains open. Resolve remaining approvals urgently, then time the GPU pipeline before claiming feasibility. Preserve gates and record missing evidence as untested.

| Work package | Days | Hardware | State | Required evidence |
|---|---|---|---|---|
| [WP01](#wp01) | 1–3 | CPU | COMPLETE · Day 1 | Hand-checkable fixtures and predictor validation |
| [WP02](#wp02) | 1–5 | CPU | COMPLETE · Day 1 | Extraction census, provenance checks and declaration verdict |
| [WP03](#wp03) | 4–7 | CPU, optional GPU acceleration | COMPLETE · graph and all three predictors verified | Validated shared neighbour graph and predictor inputs |
| [WP04](#wp04) | 5–10 | GPU plus CPU evaluation as needed | UNSTARTED | Complete timing, controls and two uncertainty estimates |
| [WP05](#wp05) | 8–14 | GPU plus CPU analysis | UNSTARTED | Chairs pilot, scaling figure and decision memo |

For each completion, attach an experiment ID from [results](RESULTS.md) and the applicable [test evidence](TEST_PLAN.md). Mark a work package blocked or partial when evidence is missing. A completed diagnosis may yield a negative verdict.

### WP01

Requires the [mathematical conventions](TECHNICAL_SPEC.md#flow-and-predictors). D001, D002 and D005 through D010 affect particular tests. The analytic examples can be checked independently.

- [x] Check the conditional variance and atomic wall by hand. Record separate numerical checks. See [E-WP01-001](RESULTS.md#day-1).
- [x] Verify T04 synthetic equivalent frames and T16 synthetic scaling under [Batch A](DECISIONS.md#batch-a).
- [x] Construct the labelled near-equal-leg family and verify fixed centres and controlled volumes.
- [x] Verify T03 scalar orderings, P1 and P3, including synthetic T08 and T09 coverage. See [E-WP01-002](RESULTS.md#batch-b).
- [x] Validate T03 empirical P2 under [D009-B](DECISIONS.md#d009-b) with E1–E20. See [E-WP01-003](RESULTS.md#d009-b). D009-C followed in WP03.
- [x] Reproduce T01–T03 and T16 for the approved synthetic definitions. E-WP01-003 records the same-host replay and support limitations. No predictive or transfer claim follows from this gate.

### WP02

Start alongside WP01 from the pinned release. D002–D004, D006, D008 and D013 govern encoding, eligibility and evidence use. D018 applies to sharing.

- [x] Inventory and reconcile all three categories. Extract uncapped leaves with lineage, validate parity and record structural histograms, provisional groups and internal chair training diagnostics in [E-WP02-001](RESULTS.md#structural-census).
- [x] Verify reconstruction, eligibility, duplicate groups and partitions. Record exclusions, K and approved exact ties in [E-WP02-002](RESULTS.md#batch-d).
- [x] [E-WP02-003](RESULTS.md#declaration-audit) narrowly passes the blinded sibling gate. Declaration is eligible. Flattened order is a weak proxy. Pilot choice awaits D001.
- [x] Accept shared unpadded geometry and partitions for WP03. Applicable T04–T10 checks passed. D006 model treatment remains open. Real scalar near ties are recorded in WP03.

### WP03

Requires a validated WP02 subset, a split manifest and WP01 distance checks. See D005, D007–D013.

- [x] [E-WP03-001](RESULTS.md#batch-e) completed group checks, scalar gaps, shortlist calibration, exhaustive confirmation and sampling diagnostic. T11 failed. No production graph.
- [x] Record [Batch F](DECISIONS.md#batch-f) as a separate attempt. Preserve all failed comparisons.
- [x] [E-WP03-003](RESULTS.md#batch-f) tested sampling stability. S1 and S2 passed, S3 failed. The fresh panel was reserved then used in Batch I.
- [x] Register [Batch G](DECISIONS.md#batch-g) after the D008-C sampling review.
- [x] [E-WP03-004](RESULTS.md#batch-g) completed and independently recounted. S3 failed again. No D011 work.
- [x] Register [Batch H](DECISIONS.md#batch-h).
- [x] [E-WP03-005](RESULTS.md#batch-h) passed on the development panel. Stopped for [review](DECISIONS.md#surface-adoption).
- [x] [Batch I](RESULTS.md#batch-i) adopted PS and validated the shortlist through confirmation. R1 failed. No graph.
- [x] Approve [Batch J](DECISIONS.md#batch-j) after the D011 review.
- [x] [Batch J](RESULTS.md#batch-j) passed T11 and applicable graph T12 checks. Verified the 2,950-node graph and recorded split, recall, cost and recovery evidence.
- [x] [Batch K](RESULTS.md#batch-k) completed real P1 and P3, including unequal cardinalities and the fixed random control.
- [x] [Batch L](RESULTS.md#batch-l) completed P2-G and P2-E. All WP03 measurements complete.
- [ ] Resolve D012–D016 for selection, evaluation and GPU work. Ask the researcher before GPU use.
- [ ] Prepare [F01](PREREGISTRATION.md#f01) before comparative training. An incomplete graph cannot support a frozen ranking that depends on it.

### WP04

Requires valid data, applicable WP01 checks and an evaluation protocol. Resolve D001, D004–D007 and D012–D017 as applicable. A non-comparative timing job can be scheduled while WP03 finishes only if its performance cannot inform the prediction. Otherwise freeze F01 first.

- [ ] Time one full training, generation and evaluation cycle. Include feature and graph costs in the budget. Verify T14–T15 before relying on a resumed run.
- [ ] Check padding and sorted-versus-random positive controls and the no-index-embedding negative control. Keep comparative outcomes sealed until F01.
- [ ] Report paired training variation separately from held-out sample variation. Accept the benchmark when stage costs, controls and uncertainty are auditable. Record weak controls as evidence against continuing.

### WP05

Requires WP01–WP03, the WP04 budget and controls, F01 and T12–T13. Check D001 and D005–D017 as applicable. D018 governs release.

- [ ] Run three candidate orderings on chairs with three paired training seeds. Reconcile all nine cells, including failures. Identify controls separately.
- [ ] Produce the [core figure](PREREGISTRATION.md#comparisons-and-core-figure) for supported cells. Identify missing comparisons and distinguish duration from dataset-size evidence.
- [ ] Compare frozen predictions with outcomes, document exceptions and write the verdict in [results](RESULTS.md#sprint-verdict). No automatic transfer runs.

## Decision gates

**Day 7.** If extraction still fails or canonical geometry remains ill-defined, record an inconclusive tooling outcome. Do not substitute a different dataset or treat this as a negative scientific finding.

**Day 14.** Use the prespecified uncertainty criteria. Record evidence for each condition, including unresolved conflicts.

- **Continue** only if positive controls clear noise, two credible rules differ beyond noise with a persistent advantage at larger data size or later training (or a cleanly explained disappearance), and the frozen prediction or its explainable failure informs the choice relative to the obvious default.
- **Drop the selector as the main direction** if credible orderings are indistinguishable within adequately resolved noise, ordinary sorting catches up quickly and short-run selection is cheap, or sorted versus random is the only repeatable effect. Preserve useful censuses and nulls.
- **Inconclusive** if uncertainty cannot resolve the meaningful effect or required evidence is missing. Name the missing comparison. Absence of data is not evidence of a tie.

If the evidence conflicts, document the conflict for researcher review. Only a continue decision opens preparation for [F02](PREREGISTRATION.md#f02) and a subsequent transfer test.
