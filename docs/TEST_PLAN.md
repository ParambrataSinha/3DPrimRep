# Test plan and acceptance criteria

**Day 1** · T01, T02, T04 and T16 passed under [Batch A](RESULTS.md#day-1). [Batch B](RESULTS.md#batch-b) passed T03 ordering, P1 and P3 plus the synthetic scalar-rule portions of T08 and T09. [D009-B](RESULTS.md#d009-b) completed the T03 empirical P2 check. [WP02](RESULTS.md#structural-census) covers structural T05–T07 and the provisional split boundary of T12. [Batch D](RESULTS.md#batch-d) passed real reconstruction, scalar permutations and count masks. [W15](RESULTS.md#declaration-audit) passed its primary gate. Unapproved ordering arms, model-specific T10, downstream T12 and T13–T15 remain untested. [T11](RESULTS.md#batch-e) initially failed and [Batch J](RESULTS.md#batch-j) subsequently passed. The entries below define expected behaviour. Record executions under an experiment ID in [results](RESULTS.md). Reference the [technical specification](TECHNICAL_SPEC.md) and the applicable version of each [decision](DECISIONS.md).

## Reading the checks

Exact means identity, count, set membership, order or symbolic equality. For floating values, record the reference, dtype, absolute and relative tolerances before the check. For geometry compare unordered corners and check multiplicity. For paired metrics use identical permitted inputs. The named decision controls any unresolved threshold. Never choose a tolerance after seeing errors. If unspecified, leave numerical acceptance pending. A failure blocks the operation in the last column while independent checks may continue.

## Batch A numerical checks

Approved 2026-12-18 under [Batch A](DECISIONS.md#batch-a). Use float64 references. T01 absolute error must be at most 1e-10. T02 requires converging centred differences and final relative error at most 1e-5 for each slope. Use a halving sequence starting at 1e-5 and ending at 6.25e-7 in state coordinates. For synthetic Gaussian spectra, compare direct time integration to the closed form with relative tolerance 1e-6. Include zero eigenvalues, an all-zero spectrum (exact zero) and a global factor of two on the inputs before refitting.

For T04, check unordered corners with multiplicity at 1e-9 times the fixture's longest side. Verify identical encoding and idempotence for every relabelling. The synthetic geometry validator rejects improper frames without repair. For T16 use exact masks, counts and stored float32 values against independently constructed references. These tests do not establish tolerances for real executor output.

## Batch B numerical checks

[Approved scope](DECISIONS.md#batch-b) · E-WP01-002. Compare float64 values at relative tolerance 1e-9 and absolute tolerance 1e-12. Require exact discrete permutations, IDs, masks and counts. Ties use exact keys regardless of test tolerances.

- **T03, T08 and T09.** Sweep the five positive magnitudes 1/128 through 1/2048 by halving. Use both signs and a zero crossing example. Fit the shared transform once over the ten nonzero chairs, each real box once. Keep the zero chair for the exact tie check. Verify every enumeration preserves the same geometric output, instance IDs, multiplicity and inverse permutation. Volume swaps the legs across zero and breaks the exact tie by x. All three spatial orders stay stable.
- **T08.** Check adjacent primary ties before fallback, disjoint near ties including the threshold boundary, no gap for a singleton and exact duplicate geometry with distinct IDs. Classify both possible zero-distance outcomes without epsilon. Check summary counts, median and 95th percentile over defined ratios.
- **T03 P1.** Each leg corner moves by 4 times the perturbation magnitude across a pair. Sixteen moved corners out of 24 give symmetric distance 8|δ|/3. Both swapped x-coordinates contribute squared distance 2 each after scaling. Expect representation distance 2 and volume distortion 3/(4|δ|), doubling on each halving. For fixed spatial slots only two widths change by 8|δ|. Expected distortion is √6 divided by the common width standard deviation, independent of δ.
- **T03 P3.** For two rows of x-coordinates (−0.5, +0.5), require 1 for identical rows and 0 when one row is reversed. Compare full-chair scores and block totals across rules. Check equal global dispersion and occupancy, valid-observation weighting, singleton flags, empty slots, unavailable constant blocks and invariance to added masked slots. Report unexpected rankings rather than treating them as code failures.

Real programs, padding in training and graph-based aggregation are outside this test.

## D009-B checks

[E-WP01-003 tests](../tests/test_d009b.py) follow the [synthetic measurement protocol](TECHNICAL_SPEC.md#empirical-p2). Use absolute tolerance 1e-12 for normalisation and both relative 1e-9 and absolute 1e-12 for analytical values, independent covariance calculations and permutations. Identities and same-environment replay must match exactly. Report Monte Carlo uncertainty without a convergence cutoff.

| Checks | Inputs and acceptance |
|---|---|
| E1–E2 | At time 0.5 use equal atoms ±1. State zero gives IV 4. State ln(3)/4 gives weights 0.25 and 0.75, mean 0.5 and IV 3. |
| E3–E5 | Four signed unit basis vectors in 2D at the origin and time 0.5 give IV 4. Identical references give zero. At time zero recover the population covariance trace. |
| E6–E8 | Weights sum to one. Compare with explicit posterior covariance trace and half the weighted pairwise squared distance divided by the squared noise coefficient, including chair queries. |
| E9–E10 | Reordering references only permutes their weights. Applying the same coordinate permutation to states and references preserves IV. |
| E11–E12 | Reject empty, incompatible or nonfinite inputs, invalid time including 1, and nonfinite calculations. Extreme finite log likelihoods must yield finite normalised posteriors. |
| E13–E14 | Uniform reference weights give effective size N. The asymmetric two-atom case gives 1.6. |
| E15–E16 | Reject reference/query overlap. Perturbing queries must preserve fitted statistics and reference transforms. |
| E17–E18 | X, Y and Z agree under paired noise. Repeat the same seed and environment and compare all recorded measurements and input checksums. |
| E19–E20 | Flag near-single-reference concentration at 0.95. Verify known positive and negative group masses and a case where multiple references support just one group. |

Any failed mathematical or data-boundary check blocks T03 acceptance. Low support and disagreements between correctly computed estimators are reportable findings.

## Analytic and synthetic checks

### T01 · Two equally likely atoms

Take data values −1 and +1 with equal probability, standard normal noise, time 0.5 and observed state zero. The two likelihoods are equal. Posterior mean is zero, posterior data variance is 1 and the two possible velocities are −2 and +2. The **conditional velocity variance is 4**. This is a pointwise result. Averaging over all observed states is a different quantity.

Require exact symbolic agreement and a numerical comparison at the declared precision under D009. A mismatch suggests a missing time factor, an incorrect posterior or confusion between conditional and averaged quantities. Block P2 reporting.

### T02 · Atomic one-dimensional wall

Use equally likely atoms at ±J/2, standard Gaussian noise and state zero. The posterior data variance there is J²/4. For the exact conditional mean velocity, the derivative at zero is

$$
u_*'(0,t)=\frac{t J^2}{4(1-t)^3}-\frac{1}{1-t}.
$$

At t = 0.98 the analytic slopes are 30,575 for J = 1 and 122,450 for J = 2. The slope **plus** 1/(1−t) quadruples when J doubles. Compare the analytic derivative with an independent expression or convergent centred differences under declared precision and step-size tolerances (D009). A sign, offset or scaling failure blocks wall interpretation. Do not extend the atomic divergence to a smooth population.

### T03 · Near-equal chair legs

Hold a seat and two distinct left/right centres fixed. Give the legs labelled identities and volumes V+δ and V−δ for small positive, zero and negative δ. Include identical geometries in a different input order. Retain labels solely as a test oracle.

- Volume order swaps leg IDs across zero. A centre key that separates the legs stays stable. The equality case uses the deterministic tie rule. Check permutations, exact ties and identities exactly (D001, D008).
- Across the crossing, geometry approaches equality as δ shrinks while the swapped slot centres remain separated. Compare P1 components before aggregation on nonzero-distance pairs (D007, D008).
- Check P2 on a tiny enumerable pool against direct covariance and posterior calculations (D005, D006, D009). No direction of change in VIV is assumed.
- Compare P3 with known slot identities and a deliberately swapped sequence using the approved formula (D010). Record if the statistic fails to distinguish them.

Check numeric components at their declared tolerances. Block only the failing ordering or estimator. Distinguish incorrect code from an accurately computed predictor that carries no signal.

## Geometry and representation

| ID | Fixture input | Expected behaviour and tolerance | Failure meaning and blocked work |
|---|---|---|---|
| T04 | Rotated scalene box, two equal lengths and a cube, each under 24 proper signed permutations | Identical canonical representation and same unordered corners within D002 tolerance. Repeat canonicalisation to check idempotence. Flag nonfinite data and invalid lengths. | Encoding adds orientation ambiguity or damages geometry. Block canonical dataset. |
| T05 | Root declares child A before leaf B. A declares leaves C and D. Also inspect [chair 173](https://github.com/rkjones4/ShapeAssembly/blob/cc22bd84afb65e8e37c7d14bebd9a4a629b5d943/code/data/chair/173.txt). | For the synthetic hierarchy, queue emission B,C,D and declaration C,D,B must remain distinct. Check exact paths, indices and omission of containers. On 173 trace local names through both levels. | Missing lineage blocks extraction. Unsupported semantic inference blocks only the declaration candidate (D003). |
| T06 | Source leaf and its reflection, translated instances and a copied subtree with repeated local names | Exact counts, instance IDs, parent/source links, ordered operations, axes and copy indices. Reflection follows source in declaration view. Check transformed corners under D002. Escalate ambiguous groups under D003. | Lost symmetry or duplicated source identity blocks affected extraction. |
| T07 | Hierarchy with 13 executed leaves after expansion | All 13 present before any cap. Reconcile exact counts, histogram and exclusion log under D004. | Hard-coded slot limit or silent truncation blocks census and K selection. |
| T08 | Same primary keys, coincident duplicate leaves and distinct shapes at zero distance | Exact reproducibility under repeated reads. Count ties before secondary keys. Preserve multiplicity. Flag zero denominators and check D008 policy without inventing a finite ratio. | Unstable keys block ordering. Invalid ratios block P1. |
| T09 | Reorder a single extracted multiset using each eligible rule and repeat from shuffled enumeration | Same instance multiset, exact inverse permutation, fixed random rule stable per shape. Same corners under D002. No change to source operations. | A changed shape invalidates the entire affected comparison. |
| T10 | Shapes with one and K real leaves, changed pad sentinel and an all-absent generated example | Exact presence masks and counts. Check excluded coordinates have no effect where masking is specified. For deliberate padding controls check the declared change. Apply D006 to empty predictions. | Leakage through absent slots or dropped shapes blocks training and affected metrics. |
| T16 | Same geometry under two permutations, a constant channel, rescaled units and added pads | Check fitted populations and transform IDs exactly under D005–D007. For the analytic Gaussian case, multiply all channels by 2 and expect double the integrated score before refitting. Check declared numerical tolerances and zero-scale policy. | Accidental unit differences, inappropriate refitting or pad contamination block predictor comparison. |

## Retrieval, protocol and recovery

| ID | Fixture input | Expected behaviour and tolerance | Failure meaning and blocked work |
|---|---|---|---|
| T11 | Fixed eligible query subset with reordered equivalents, duplicate distances and exhaustive reference neighbours | Same descriptor and graph under permutation within declared numerical tolerance. No self-IDs. Measure top-k overlap divided by k against exhaustive retrieval with identical tie handling. Meet D011 recall criterion. | Biased shortlist blocks graph reuse and dependent scores. |
| T12 | Disjoint ID manifests plus deliberately contaminated scaler, graph, posterior pool, reduced-size cache and selector inputs | Reject every prohibited ID, duplicate group crossing and incompatible cache. Changing held-out values must leave fitted artifacts and predictions unchanged under fixed randomness (D013). | Leakage invalidates affected scores and confirmatory comparisons. |
| T13 | Dated F01 or F02 snapshot, digest, outcome access log, altered copy and late amendment | Verify exact digest and earlier timestamp. Reject altered or retrospective freezes. Keep amendments separately attributable. | Unverifiable chronology blocks confirmatory status for that claim. |
| T14 | Uninterrupted short run versus interruption at a saved boundary, plus a truncated export | Restore step, model, optimiser, schedule, random streams, sampler and counters. Check next sample IDs exactly and state/metrics within D014 tolerance. Reject damaged bundle by checksum. | Incomplete restore blocks continuation as the same run. |
| T15 | Clean checkout or equivalent isolated copy on another CPU/GPU host with verified bundle and relocated roots | Resolve all paths without the original host. Exact hashes for transferred files and exact IDs/indices. Compare numeric fixtures within recorded environment tolerances (D002, D014). Keep hardware costs distinct (D017). | Nonportable inputs block cross-machine reproduction. Hardware drift alone cannot justify pooled timing. |

## WP02 structural checks

Before production use unmodified and instrumented executions on chair 173, synthetic hierarchies and 32 other upstream training chairs by lowest SHA-256 of the parity seed `3dprimrep-parity-v1` and shape ID. Require identical emitted geometry and counts. The production pass uses one traced execution per program. The development runs are separate controls.

- W01 and W17 reconcile source files and split lists with a mutually exclusive status per input. W02 expects six leaves for 173 with declaration permutation of executor indices [2,4,3,5,0,1].
- W03–W08 check queued versus depth-first indexing, copied subtree lineage, ordered translation and reflection, absence of intermediate containers and deterministic instance IDs. W09 compares the native and traced geometry exactly. W10 retains expansions above 12.
- W11–W12 record every raw leaf's diagnostic status. Report orthogonality bands at 1e-8, 1e-6, 1e-4 and 1e-2. Never treat band edges as acceptance thresholds. Keep failures and negative frames for review.
- W13–W14 check duplicate boundaries and prohibit held-out or transfer inputs in training diagnostic summaries. W15 requires the [blinded audit](PREREGISTRATION.md#declaration-audit) after review. W16 verifies resume without duplicate writes and rejection of stale or corrupt records.

[Executor fixtures](../tests/test_wp02.py) check three, thirteen and fifteen leaves, the two levels of chair 173, native equality, invalid frames and restart corruption. [Partition fixtures](../tests/test_census.py) check transitive duplicate linkage, exact signed-axis equivalence, multiplicity, order independence and the diagnostic read boundary. See [E-WP02-001](RESULTS.md#structural-census) for actual scope. W15 is reported separately in [E-WP02-003](RESULTS.md#declaration-audit).

## Batch D checks

Before acceptance verify the [five inclusive limits](DECISIONS.md#census-review), unchanged raw data, proper frames and all 24 equivalent relabellings. Require exact canonical keys and idempotence, independent float64 two-column reconstruction with maximum assigned corner displacement ≤ 1e-9 times longest side, exact source IDs and multiplicities. Exercise invalid and over-limit cases. Block release on any quarantine or changed duplicate group or partition pending review. Reconcile exact capacities and occupancy across splits. Test corrupt and mismatched files. On internal training chairs only verify scalar permutations against shuffled inputs, inverse recovery, exact primary ties before fallback and mask counts. No fitted transforms, real near-tie threshold or predictor evaluation.

[Geometry fixtures](../tests/test_batch_d.py) include exact trace ties, repeated lengths, all axis variants, over-limit and negative frames and corrupt manifests. [Mask checks](../tests/test_verify_d.py) cover one and K real rows, altered sentinels and overflow. [Audit tests](../tests/test_audit.py) cover exclusions, copied subtrees, unequal pair counts, exactly 90%, insufficient coverage and separate flattened results. The [replay commands](../README.md#verify-batch-d-and-the-declaration-audit) check the registered bytes. T10 model noise, loss, controls and generated empty shapes await D006.

## Batch E checks

Use [registered gates](PREREGISTRATION.md#batch-e-retrieval). Verify point membership in local face coordinates within 1e-12 times max(1, absolute centre coordinates, largest side), analytic distance fixtures with 1e-12 absolute and relative tolerances, finite nonnegative distances, and exact same-host point, descriptor and ID invariance after shuffling. Require exact counts, exclusion of own and prohibited groups, disjoint panels, stable equal-distance decisions and rejection of corrupt or incompatible caches. Verify clean replay and restart. Preserve zero distances. Confirm tie counts against WP02. No cross-host tolerance for changed graph IDs is authorised.

[Geometry and pool fixtures](../tests/test_retrieval.py), [gate fixtures](../tests/test_retrieval_gate.py) and [graph fixtures](../tests/test_graph.py) cover area rounding, symmetry, order invariance, prohibited groups, damaged chunks, threshold logic, self exclusion, resume and the production block. [The recount](../src/primrep/retrieval/verify.py) reads saved distances for the registered lengths and checks top-one distances independently. Passing software tests does not waive T11. No production graph or subsequent T12 model checks were performed.

## Batch F checks

Apply [the amended gates](PREREGISTRATION.md#batch-f-amendment) inclusively. Verify group disjointness and stratum sizes, original cloud bytes and per-face prefixes, full sample counts, permutation invariance and Batch E face tolerances. Confirm the 1,024 ranking against archived hashes. Measure the higher-resolution distance for the original pairs even when they leave the top ten. Test zero transitions and all three failure boundaries. A failed sampling check must leave revised confirmation unused.

The [Batch F fixtures](../tests/test_batch_f.py) cover the exact thresholds, disjoint panels, the full-block thin slab and invalid distances. The [independent check](../src/primrep/retrieval/verify_f.py) reconstructs ranks and recomputes the 160 original distances at both budgets by dense comparison. [A01](RESULTS.md#batch-f) passed verification and failed the scientific S3 criterion. Amended T11 remains untested.

## Batch G checks

Block scientific acceptance on any integrity failure. Verify [S-B](TECHNICAL_SPEC.md#batch-g-sampling) against the original sequence and every prior cloud byte. Check every index, both sides of the 1,024 boundary, a thin slab at capacity, coincident boxes, exact budget, reversal and the existing face tolerance. Restore locked 2,048 distances and reference ranks. Independently rerank, check all 160 original pairs by dense distances at both budgets within 1e-12, verify gate arithmetic, reject corrupt chunks and reproduce a cached restart. Confirm no downstream stage was used. Apply the [amendment](PREREGISTRATION.md#batch-g-amendment).

[Batch G fixtures](../tests/test_batch_g.py) cover the complete block mapping, empty faces, overflow rejection, duplicates and a partial final dense-distance tile. The [recount](../src/primrep/retrieval/verify_g.py) checks the saved rankings, paired distances, extension exposure, gate arithmetic and stop boundary. [A01](RESULTS.md#batch-g) passed integrity checks and failed S3. T11 remains suspended.

## Batch H checks

H01–H18 cover axis-aligned analytic answers, interior and boundary cases, rotations and all proper relabellings, thin, separate, nested, overlapping and duplicate boxes, permutation, rigid transformation, linear scaling, sampled upper bound, independent finite rectangle distances and invalid inputs. H19–H22 cover block and worker agreement, verified restart, panel pairing and isolation. Require [numerical agreement](TECHNICAL_SPEC.md#batch-h-geometry) on all H2 and H3 reference edges at both budgets. Stop on failure.

[H1 fixtures](../tests/test_batch_h.py) and [chunk tests](../tests/test_retrieval_gate.py) passed. The [H2/H3 run](../src/primrep/retrieval/batch_h.py) and [recount](../src/primrep/retrieval/verify_h.py) checked both panels against finite rectangles, compared serial with worker distances and checked absence of downstream outputs. [Same-host replay](RESULTS.md#batch-h) exercised recovery from completed chunks. No live interruption or second host tested.

## Batch I checks

I01–I10 verify training bounds, grid, six-face oracle, invariance, duplicate and overlap handling, Euclidean ranks, deterministic tie breaks, prefixes and self exclusion. I11–I18 require 2,048 PS only, all reference edges checked by rectangles, shortlist coverage equal to reranked hits, monotonicity, inclusive thresholds, smallest pass, sealed selection and blocked downstream work on failure. I19–I26 enforce both gate identities, training-only inputs, corrupt or incompatible cache rejection, restart, independent recount, all graph rows, nearest edge per node and isolated replay. Use [Batch H tolerances](TECHNICAL_SPEC.md#batch-h-geometry).

[Batch I fixtures](../tests/test_batch_i.py), [retrieval stages](../src/primrep/retrieval/batch_i.py) and [recount](../src/primrep/retrieval/verify_i.py) verified descriptor and cache consistency, gates, all panel reference edges, stage isolation and completed-cache recovery. [R1 failed](RESULTS.md#batch-i). Production I23–I24 and graph-specific I25/T12 remain untested. No live interruption or second machine tested.

## Batch J checks

J01–J11 require historical calibration recount, immutable 384 verdict, fixed 512, panel exclusion, deterministic strata and exact descriptor, pool and PS cache compatibility. J12–J17 enforce one confirmation configuration, identical coverage and reranking, inclusive gates, blocked production after failure or mismatched seals, and numerical review. J18–J22 require 2,950 unique rows, 29,500 directed edges, independent ranking and nearest-edge rectangle checks, verified chunk restart and isolated recovery. See [protocol](PREREGISTRATION.md#batch-j-retrieval).

[Batch J](RESULTS.md#batch-j) passed T11 and graph-specific T12 checks. [Fixtures](../tests/test_batch_j.py) and [stages](../src/primrep/batch_j.py) cover exclusion, fixed selection and production gating. The [recount](../src/primrep/retrieval/verify_i.py) verified all graph rows against the PS cache and all nearest edges against finite faces. Isolated completed-cache replay matched. Live interruption, second-host recovery and model-specific T12 remain untested.

## Execution record

For each run preserve fixture ID, input and reference digest, expected and observed values, tolerance source, environment, pass/fail/blocked state, discrepancy, evidence location and rerun ID. A failed test stays visible after a successful rerun.

### Batch K checks

All block acceptance of E-WP03-002 K. See [fixtures](../tests/test_batch_k.py). Exact discrete checks and same-host replay, independent numerical recount within 1e−10 relative and absolute.

- K01–06 · Complete small Hilbert grids must follow the unit Gray path and cover every cell exactly once with face continuity. Check endpoints, clipping, X before Z for tied heights, cell fallback, duplicate retention, random replay and inverse permutations. Failure changes the ordering.
- K07–12 · Fit symmetric real rows and constants, reverse inputs, reject tiny nonconstant scale, overlap and overflow. Check zero pads, threshold, holes, empty and known masked versus padded losses. Failure confounds representation.
- K13–18 · Append a real slot of value five (primary squared 1, padded 26), insert it first (21), test absent sentinel exclusion, equal-count parity, invalid PS stop, singleton and zero dispersion, tied scores. Failure invalidates reduction.
- K19–24 · Require exact locked group and edge alignment, support census, packed reconstruction and independent P1 summaries and P3 recount, followed by isolated artifact replay. Reject changed bytes or leaked inputs.

### Batch L checks

Block acceptance on any failure. Use exact memberships, checksums, permutations and discrete counts. Numerical agreement uses 1e−10 absolute and relative tolerance, except SVD versus covariance integral at 1e−6 relative. Investigate negative eigenvalues beyond roundoff.

- L01–05 · Require locked 2,950 groups, disjoint 2,822/128 split, Batch K packed reconstruction, a single transform per permitted pool, finite 51 × 13 tensors and exact prefix masks.
- L06–11 · Require identical existence views, known analytic integral, zero contribution from null directions, direct covariance agreement, linear absolute rescaling and invariance to a common slot permutation.
- L12–17 · Require finite normalised probabilities, direct posterior agreement on selected states, reversible noise permutations, uniform time-zero posterior with correct trace, stable concentrated fixture and exhaustive cardinality mass partition.
- L18–20 · Reject overlap and forbidden data. Independently recount paired errors, bootstrap intervals and support. Restore and replay in isolation with matching outputs.
