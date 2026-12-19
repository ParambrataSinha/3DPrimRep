# Technical specification

The [Day 1 CPU checks](../README.md#run-the-day-1-cpu-checks) cover only the approved synthetic portion of this design. Read [decisions](DECISIONS.md) before selecting a convention, threshold or dependency version. The interfaces below describe information that must survive a stage boundary. They do not prescribe a storage library.

## Planned repository

```text
3DPrimRep/
├── README.md
├── AGENTS.md
├── docs/
├── configs/
├── src/primrep/
│   ├── data/
│   ├── geometry/
│   ├── orderings/
│   ├── predictors/
│   ├── models/
│   ├── training/
│   └── evaluation/
├── tests/
│   └── fixtures/
├── scripts/
├── results/
└── artifacts/                 # Local, excluded from Git
```

The repository root holds documentation and, later, reproducible configuration and small result tables. Future scripts call the package stages below. Bulky outputs use a configurable artifact root. The [portability rules](GUIDELINES.md) govern what may enter Git.

## Environments

| Profile | Proposed components | What needs verification |
|---|---|---|
| Common | Git, isolated Python, NumPy, SciPy, PyTorch, YAML reader, pandas, Matplotlib, pytest | Record OS, architecture, interpreter and exact versions after smoke tests. Check parsing, linear algebra, tests and plotting. |
| CPU | CPU-compatible PyTorch and FAISS, pinned ShapeAssembly source | Verify imports and execution on a nested example. Confirm the runtime can return cuboids without a GPU. |
| GPU | Compatible CUDA PyTorch build and driver, same scientific dependencies | Record GPU model, VRAM, driver, runtime and precision. Verify forward, backward, sampling, evaluation and restore. |

The upstream [executor imports](https://github.com/rkjones4/ShapeAssembly/blob/cc22bd84afb65e8e37c7d14bebd9a4a629b5d943/code/ShapeAssembly.py#L1-L10) include FAISS. The [Day 1 profile](../requirements-day1.txt) and [WP02 CPU profile](../requirements-wp02.txt) have been tested on macOS arm64. See the [census run record](RESULTS.md#structural-census) for environment limits. Use the same pinned release for the executor and input programs, recording patches separately.

## Extraction and provenance

Reference revision of [ShapeAssembly](https://github.com/rkjones4/ShapeAssembly/tree/cc22bd84afb65e8e37c7d14bebd9a4a629b5d943) is `cc22bd84afb65e8e37c7d14bebd9a4a629b5d943`. Read the released text programs under `code/data`. The [hierarchical execution path](https://github.com/rkjones4/ShapeAssembly/blob/cc22bd84afb65e8e37c7d14bebd9a4a629b5d943/code/ShapeAssembly.py#L1364-L1423) accepts a parsed hierarchy from `make_hier_prog(lines)`. Calling `hier_execute(root, return_cubes=True)` exposes leaf cuboids before conversion to mesh. The list alone is insufficient to reconstruct their origins.

| Order | Defined by | Rule |
|---|---|---|
| Execution | Operations within the source program | Preserve attachment and squeeze sequence. Execute once per source instance set and reuse the geometry. |
| Executor traversal | Queue of visited program instances and emitted leaves | Keep the actual return index for auditing. The executor may emit a root leaf before a previously declared child program's leaves. |
| Declaration | Source positions and hierarchy | Expand a child depth-first at its parent's declaration position. Place reflected copies immediately after their source. Resolve ambiguous groups under D003. |
| Experimental | A candidate permutation of the final leaf multiset | Reindex existing leaves only. No candidate may re-execute or alter the program. |

Before execution, index declarations by hierarchical source path and local position. Carry instance paths through the executor's queue, including copied subtrees. Associate every final leaf with the original declaration and the full chain of symmetry events. Where the runtime drops this information, trace the events during the same execution. Never reconstruct identity by coordinates, names alone or return position.

| Record | Required information |
|---|---|
| Program | Source revision, category, shape ID, program ID, source digest, parse and execution status, failure reason, emitted count |
| Leaf instance | Stable instance ID, original cuboid ID, ancestor program and instance paths, local declaration index, parent and source links, executor index |
| Symmetry lineage | Ordered operations along the path, source instance, operation type, axis, parameters and generated-copy index at each expansion |
| Geometry | World-space centre, full lengths, frame, original and canonical encoding, reconstruction check |
| Ordering view | Shape ID, rule and version, permutation of instance IDs, primary keys, ties, eligibility and mask |

Exclude bounding boxes and intermediate containers. Keep reflected and translated leaves even when coincident. Retain failed records separately. For the declaration audit, compare the relative order of independently recognisable part types across sampled files. Unverifiable semantics cannot validate a proxy. Preserve the lineage even if this arm is dropped.

### Raw census interface

[WP02](../src/primrep/wp02.py) reconciles source hashes and train/val lists before running [the observer](../src/primrep/data/assembly.py). The observer calls the original Program.execute and logs newly created cuboids. It checks the executed statements and queue against the parsed hierarchy and each emitted object against the returned object by identity. The executor SHA-256 is pinned. A module-local NumPy namespace restores the old np.float alias for control and observer equally. Source and global NumPy are unchanged.

Each path step stores program, original declaration, runtime name, zero-based declaration index excluding bbox, parent instance, original source instance and ordered symmetry events. The declaration key concatenates (local index, sequence of statement index and one-based copy index) along the path. An empty sequence precedes copies. Lexicographic comparison keeps a copied subtree together. The instance ID hashes category, source shape and this key. Both executor and declaration indices are zero-based.

The local output root contains inputs.json, inventory.json, parity.json and one atomically written gzip JSON per category and shape. Each successful record retains source metadata, root and bbox declaration, raw leaves, [diagnostics](../src/primrep/data/diagnostics.py) and an exact geometry digest. Keep native coordinates with no rescaling. Cast the raw frame to float64 for the Frobenius norm of its Gram error, signed determinant, absolute determinant error and largest absolute axis norm error. For an SVD $R=U\Sigma V^T$ compare $UV^T$ with the input by Frobenius distance and maximum corresponding corner displacement divided by the longest side. For a negative determinant first flip the local third axis in the diagnostic copy only and flag the shape. These are measurements, with no projection written into raw geometry.

[Aggregation](../src/primrep/census.py) checks source membership, parity traces, unique instances and permutations. For provisional identity, normalise signed zero and choose the lexicographically smaller sign of each raw axis, sort axis/full-length pairs within each box and sort boxes including centres and multiplicity. Link exact program bytes and these exact multiset hashes transitively. The group ID hashes the sorted category/shape strings. The bucket hashes the [split seed](PREREGISTRATION.md#structural-census), category and group ID as a JSON array. Hashes use SHA-256 over compact sorted-key JSON unless explicitly byte hashes. The local provisional.json maps sources to groups, partitions and compressed-file checksums. After approved frame handling recheck canonical identities and boundaries before any freeze. Only structural.json is the aggregate report.

## Geometry and representation

Use a right-handed y-up world convention. Preserve original program units and document any source-to-world mapping. A column vector $u$ in local coordinates maps to $c+Ru$, where $c$ is the centre, $R$ has the box axes as columns and $\ell$ contains **full** positive side lengths in corresponding order. The eight corners use $u_i=\pm \ell_i/2$. Record numeric dtype, conversion and tolerance for every geometry check. Metric units must not be assumed.

For a proper frame, a signed permutation matrix $Q$ with determinant $+1$ gives the same box under $(R,\ell)\mapsto(RQ,|Q|^\top \ell)$. Check all 24 such relabellings, including equal sides. Check orthogonality, handedness, finite values and corners as an unordered set. Flag malformed or reflected frames for explicit handling. For [Batch A](DECISIONS.md#batch-a), [canonicalize](../src/primrep/geometry/boxes.py) maximises the trace of RQ over the 24 choices, using the smallest row-major rotation tuple on an exact tie. This minimises distance from the identity in Frobenius norm. It avoids sorting by length, but orientation boundaries remain. The original box is preserved and Q is returned. The synthetic validator checks the frame Gram matrix against identity within 64 float64 machine epsilons and rejects improper frames. This roundoff guard does not define a real-executor acceptance threshold. The eight-corner assignment checks one box's reconstruction only. It is unrelated to the optional shape-level quotient diagnostic.

Let $n_s$ be the executed leaf count of shape $s$. Measure the full histogram before eligibility changes. The proposal takes $K=\max_s n_s$ over the documented extraction population. Report counts and any exclusions under D004. Never assume 12 slots. Separate this structural census from estimating preprocessing on allowed training shapes under D013.

For each shape keep an ordered feature array of shape $K \times d$, an existence vector of length $K$ and the link back to real instance IDs. In Batch A, $d=12$ consists of centre, full lengths, then the first and second rotation columns. For a proper rotation the third column is their cross product. The boolean existence flag is stored separately, giving 13 coordinates per slot in total. A batch adds a leading batch dimension. Preserve the same set of real leaves and the same K across compared orderings. The existence vector records real versus padded slots regardless of the chosen model interface.

### Canonical dataset interface

[Batch D](DECISIONS.md#batch-d) uses [bounded correction](../src/primrep/data/canonical.py). For equivalent imperfect orientations, perform SVD in a common proper signed basis selected by the trace and row-major rule, then undo the basis change before measuring displacement. This minimises sensitivity to input labelling. Compare corrected and raw corresponding corners, then compare accepted and decoded unordered corners separately. Check all 24 relabellings via the multiplication table, including length permutations. Preserve the original raw frame, corrected canonical matrix, proper relabelling, 12 unpadded float64 features, projection flag and errors. The accepted pre-canonical matrix is the canonical matrix times the transpose of its relabelling.

[The build](../src/primrep/batch_d.py) retains the full raw record per shape and indexes it by category/shape. It hashes the sorted multiset of exact canonical feature rows after normalising signed zero. Recompute duplicate groups and stop for review on changed membership or invalid shapes. The last output, dataset.json, binds records.json, partitions.json and development.json by SHA-256. Consume via load_dataset with an external digest and read_shape with its verified row. The index retains raw and canonical geometry and file hashes. Capacity is a property of the category. Mask positions are logical counts only. [Verification](../src/primrep/verify_d.py) treats hex instance IDs as integers for the scalar keys. No model-specific padding, scaling or prediction rule is stored here.

### Candidate rules

- Volume uses the product of full lengths and a deterministic tie-break.
- Centre x, y (height) and z each lead a lexicographic key with the other two coordinates following.
- Hilbert uses a spatial index of centres on a documented common grid.
- Fixed random uses one replayable permutation per shape, independent of training seed, machine and input enumeration.
- Declaration uses the audited source rule above only when the check passes.

Under [Batch B](DECISIONS.md#batch-b), [scalar_order](../src/primrep/orderings/__init__.py) takes a mapping from opaque integer instance IDs to canonical boxes. It returns ordered IDs and primary values. Sort the following keys ascending on canonical geometry before applying the shared transform. Volume uses (−V, x, y, z). X uses (x, y, z), Y uses (y, z, x) and Z uses (z, x, y). Append canonical full lengths and the six canonical rotation entries, then a stable non-semantic instance ID only for identical geometry. Preserve duplicate instances. Compare keys exactly. No labels or traversal indices are permitted. For the pilot use the [Batch K override](#batch-k-representation).

### Comparability

For an input channel $j$, the transformation $z_j=w_j(x_j-\mu_j)/s_j$ separates centring, scale and weight. The [Batch A implementation](../src/primrep/data/scaling.py) fits population statistics once on an unpadded matrix of real training rows. The caller supplies the permitted pool. Exactly constant channels use their observed value and unit scale. In synthetic tests the three blocks use weights $1/\sqrt{3}$, $1/\sqrt{3}$ and $1/\sqrt{6}$ respectively. Append zeros after transforming real rows, retaining a separate boolean mask. The transform computes in float64 and packs float32 inputs. It refuses to truncate real leaves. [Batch K](#batch-k-representation) extends this transform to real chairs.

[The labelled chair fixture](../src/primrep/data/synthetic.py) uses a fixed seat and two unit-height legs at x = ±0.5, with volumes 1/16 ± δ. The labels remain external to the feature vectors. No ordering is selected by the fixture.

Shared training statistics and ordering-specific or slot-wise statistics can give different covariance spectra and distances on identical geometry. Fitting on pads biases means toward the sentinel. Counting padded coordinates can turn cardinality into a shortcut. Unit changes or extra rotation channels can dominate a vector norm. A zero scale makes the expression undefined.

Record the fitted population, axis of reduction, constant-channel rule, weights and order of masking, scaling and padding for each stage. Distinguish presence as a target from a mask on geometry. State how each enters the model, loss, predictors and decoding. Consult D005–D007 before comparing scores.

## Flow and predictors

Flatten the approved ordered representation to a data vector $x_1$. Draw independent $x_0\sim\mathcal N(0,I)$ of the same modelled dimension. Time advances from noise to data. A slot-aware transformer predicts the velocity

$$
x_t=(1-t)x_0+t x_1,\qquad v=x_1-x_0,\qquad 0\le t\le1.
$$

**P1 · Neighbour distortion and ties.** For ordering $o$, representation $R_o$ and nearby shapes $a,b$ use

$$
\rho_o(a,b)=\frac{d_{\mathrm{rep}}(R_o(a),R_o(b))}{d_{\mathrm{shape}}(a,b)}.
$$

Build an ordering-invariant descriptor shortlist within the allowed pool. Rerank with Chamfer distance (CD) on common geometry samples. Store neighbours, distances, pool IDs, sampling seeds and graph digest. Reuse this graph across rules for the same pool. Verify recall on a subset by searching the whole eligible pool for those queries only. Exclude self-matches by identity. A distinct zero-distance pair has an undefined ratio. Count such pairs and apply only the approved reporting policy. Record exact and near-tie fractions with denominators. D008, D011 and D013 govern these choices.

### WP03 geometry

[Batch E](DECISIONS.md#batch-e) uses float64 native coordinates. Choose the lexicographically first program key per training group for geometry only. Sort canonical boxes by the twelve geometric coordinates. Retain repeated boxes. Enumerate local x, y, z faces, negative then positive, with both transverse axes in ascending index order. All six faces count including internal overlaps. Allocate 512 points by face area, floor then largest remainder, stable face index for ties. Use a scrambled two-dimensional Sobol sequence with seed 31003 and a 1,024-point block per face, taking its allocated prefix. Repeat allocation at 1,024 for the diagnostic. Map face points to world space. A small face may receive zero samples.

Use the mean of the two directed means of unsquared nearest-point Euclidean distances. Report zero edges and keep them in the graph. Subsequent ratios with zero denominator remain undefined, with agreement and disagreement counted separately. Keep every finite positive distance. Take 8³ cell centres in the common cube centred on pooled training corner bounds with side equal to their largest span. The descriptor is each centre's nearest sample distance. Compare by Euclidean norm. See [retrieval protocol](PREREGISTRATION.md#batch-e-retrieval).

Apply the [synthetic scalar gap convention](#synthetic-p1) to real volume, x, y and z separately, with exact equality and strictly positive normalised gaps through 0.01. Record original gaps, equal-group mean fractions, pooled group-gap fractions and original program counts for continuity. No threshold alters sorting. This does not extend the synthetic numerator or establish a real predictor ranking.

### Batch F sampling

[Batch F](PREREGISTRATION.md#batch-f-amendment) compares 1,024 with 2,048 points. Recompute the allocation at each budget using the [same face mapping](#wp03-geometry). Opposite faces have equal area, so any face receives at most half the even budget after rounding. At 2,048 the existing blocks suffice. Preserve the sequence prefix on each face for the common allocation. Whole clouds need not be nested. Check both earlier clouds against the archived bytes and reverse leaf order to check the new one.

Reconstruct the exhaustive 1,024 rankings. At 2,048 rank the same eligible groups for each query. Compute a symmetric distance once per unordered pair and score directed ranks separately. For each original top-ten edge, even a displaced one, record its new rank, signed change $d_{2048}-d_{1024}$ and, for positive distances, $|d_{2048}-d_{1024}|/d_{1024}$. Use linear percentile interpolation. Check zero transitions across the entire search. The [registered gates](PREREGISTRATION.md#batch-f-amendment) precede descriptor construction.

### Batch G sampling

Extend the [existing geometry](#wp03-geometry) with S-B. Draw $2^{20}$ scrambled 2-D Sobol points using the original seed interface and seed 31003. Split into two banks of 512 disjoint blocks of 1,024 points. For zero-based face $f$ and within-face offset $j$, the global index is $524288\lfloor j/1024\rfloor+1024f+(j\bmod1024)$. Require $0\le f<512$ and $0\le j<2048$. The first bank must reproduce the original sequence byte for byte. Recompute the same area allocation for each budget. Opposite face areas bound each count at 2,048 for 4,096 samples. Do not clip or redistribute overflow. Distinct faces use disjoint indices within a shape. Reuse the mapping across shapes.

Preserve common face prefixes. Concatenated blocks and arbitrary prefixes carry no claim of contiguous Sobol balance. An extended face uses more than 1,024 points. Count points above that offset and flag an edge if either endpoint has such a face. Retain [Batch F distance and ranking conventions](#batch-f-sampling) with the [new budgets](PREREGISTRATION.md#batch-g-amendment).

### Batch H geometry

Keep the [Batch G clouds](#batch-g-sampling) as sources, with duplicates. For each target cuboid set $q=|R^T(p-c)|-\ell/2$. Its boundary distance is $|\|\max(q,0)\|_2+\min(\max_i q_i,0)|$. Take the minimum **after** absolute value across all leaves, retaining internal faces. Average over points, then average both directions equally. This symmetric Chamfer-style dissimilarity PS can vanish for different primitive multisets. Keep raw distances. Review at or below $10^{-12}\max(1,L)$ with L the largest absolute world coordinate (including corners) or full side length across the pair. Use this tolerance for verification only.

For matched clouds the target excess $E_N=PP_N-PS_N$ must be nonnegative within tolerance because each sampled target belongs to a boundary. The signed 2,048 minus 4,096 change in PP equals the PS change plus the change in E. Source sampling and allocation still affect PS.

### Batch I retrieval

Use the [Batch H surface](#batch-h-geometry) at 2,048 points, with original samples and numerical flags. Evaluate exact unsigned distances from the 512 shared Batch E cell centres to each shape's primitive boundaries. Compare these raw vectors by unweighted Euclidean distance. Exclude self and use nested prefixes. Rerank by PS. Cache symmetric pairs once while retaining ten directed neighbours per group. Preserve group membership, counts, ranks, both distances, ties, source, panel, population, split and gate digests. Reuse only for the identical geometry population and measurement configuration. No model weighting follows from grouping.

### Batch J graph

[Fixed-512](PREREGISTRATION.md#batch-j-retrieval) uses the existing Batch I descriptor order and sealed PS cache. graph.npz stores sorted group keys, neighbour indices, ranks, PS distances, descriptor distances, counts, neighbour counts, boundary ties and stage digests. The calibration field points to fixed.json, linking the preserved historical 512 evidence separately from the original 384 selection. members.json maps nodes to programs. Preserve all ten directed outgoing edges and the split identity. [Verification instructions](../README.md#verify-wp03-batch-j).

### Synthetic P1

For the [Batch B](DECISIONS.md#batch-b) synthetic pairs, [P1](../src/primrep/predictors/distortion.py) uses the Euclidean norm of the flattened difference of the 12 weighted coordinates per real slot in float64, at equal cardinality only. Sample all eight corners per box, retaining multiplicity. Compute both directional means of nearest-point Euclidean distances and take their arithmetic mean. Reuse that unsquared Chamfer distance for all rules. If it is zero, distinguish zero representation difference from a disagreement. Exclude both from ratio summaries, report counts and leave undefined summaries unavailable. Report the median and linearly interpolated 95th percentile of valid pair ratios.

Count adjacent equal primary values before considering secondary keys. For volume divide the absolute gap by the larger volume. For each centre axis divide by the full extent of the world-space corners on that axis. Retain gaps. The synthetic near-tie fraction counts strictly positive normalised gaps up to and including 0.01. Both fractions use the number of adjacent gaps. Report unavailable fractions for fewer than two real boxes and flag degenerate extents. Neither statistic changes sorting. See [Batch K](#batch-k-representation) for real edges.

### P2

**P2 · Velocity irreducible variance.** For $t<1$, $v=(x_1-x_t)/(1-t)$ conditional on $x_t$. Thus the expected trace of conditional velocity covariance is

$$
IV(t)=\frac{\mathbb E[\operatorname{Tr}\operatorname{Cov}(x_1\mid x_t)]}{(1-t)^2}.
$$

For a Gaussian data approximation with covariance eigenvalues $\lambda_i$ after the documented coordinate treatment,

$$
IV_G(t)=\sum_i\frac{\lambda_i}{(1-t)^2+t^2\lambda_i},
\qquad
\int_0^1 IV_G(t)\,dt=\frac{\pi}{2}\sum_i\sqrt{\lambda_i}.
$$

Zero eigenvalues contribute zero to the integral. Avoid direct singular endpoint substitution. A global rescaling by $a$ multiplies the integral by $|a|$. Compare like coordinate treatments. The Gaussian approximation uses only second-order structure.

For the empirical variant, weight reference vectors by their Gaussian likelihood of the intermediate query $x_t$ under the FM path. Evaluate posterior covariance on queries withheld from this reference pool within approved training data. Record effective support and times under D009. Late-time mass can collapse to a single reference, biasing variance downward. Do not infer wall behaviour from that collapse.

### Empirical P2

[D009-B](DECISIONS.md#d009-b) gives each of the ten complete reference chairs equal prior mass. The [posterior estimator](../src/primrep/predictors/empirical.py) consumes an N × D reference matrix and noisy states with final dimension D. It returns probabilities over N endpoints, conditional endpoint means and total velocity variance for each observation. Only the [synthetic measurement procedure](../src/primrep/d009b.py) knows the query and reference perturbation signs. With $s=1-t$ and noisy observation $y$, compute

$$
w_i=\operatorname{softmax}_i\left(-\frac{\|y-t r_i\|^2}{2s^2}\right),\qquad
\mu=\sum_i w_i r_i,\qquad
I(y,t)=\frac{\sum_i w_i\|r_i-\mu\|^2}{s^2}.
$$

Use float64 and subtract the largest log likelihood before exponentiation. Keep every reference and sum over dimensions. Divide by 36 only for the supplementary per-coordinate measurement. Reject invalid inputs and nonfinite intermediates. No bandwidth or search approximation.

**Inputs.** In decreasing magnitude and positive then negative order, use reference perturbations ±1/128 through ±1/2048 by halving, and disjoint queries ±3/512 through ±3/4096 by halving. Fit the existing shared transformation on the 30 valid reference boxes only. Use the four scalar ordering views and flatten three weighted real boxes to 36 coordinates. No padding or existence channel. For a same-time Gaussian comparison, square singular values of the centred reference matrix divided by the square root of the reference count to obtain its population covariance spectrum.

**Sampling.** Seed NumPy PCG64 with 20261219. Draw independent standard normal values in query, draw, primitive (seat, left, right), channel order, 256 draws per query. Permute the noise blocks with each query's primitive permutation. Reuse the bank for every rule and time. Hash the little-endian float64 C-order bytes. For $t$ in 0.3, 0.4, 0.5, 0.6 and 0.7 use $y=tq+s\epsilon$. Reserve 0 and 0.95 for analytical and collapse checks only.

**Reporting.** Average within each query then equally across the eight queries. Report the Monte Carlo standard error $\sqrt{\sum_j s_j^2/M}/Q$ for $Q$ queries, $M$ draws each and within-query sample variances $s_j^2$ using denominator $M-1$. Apply the same calculation to paired draw differences. This quantifies noise sampling conditional on these queries. The held-out average of a finite-reference posterior is distinct from population VIV. Keep times separate. Do not integrate the empirical grid or use any ordering rank as a pass condition.

**Support.** Per observation record effective sample size $1/\sum_i w_i^2$ and maximum posterior weight. Summarise mean, median and fifth percentile of effective size, mean maximum weight, and rates below 2 effective references or at least 0.99 maximum weight. As an oracle only, partition posterior mass by the sign of each reference perturbation. Report both masses and the mean of their per-observation minimum. No label enters the estimator. The flags never filter observations.

### Slot consistency

[P3](../src/primrep/predictors/consistency.py) takes a shapes × slots × 12 geometry array and a separate boolean shapes × slots mask. It measures the fraction of geometric variation explained by slot membership. For valid rows only, let $z_{ik}$ denote the weighted geometry of shape $i$ at slot $k$, $\mu_k$ its slot mean and $\mu$ the pooled mean. Sum over all valid observations.

$$
W=\sum_{i,k}\|z_{ik}-\mu_k\|^2,\qquad T=\sum_{i,k}\|z_{ik}-\mu\|^2,\qquad P3=1-W/T.
$$

Use all 12 geometric coordinates and report centre, full-length and rotation blocks separately. Weight each real observation equally. Report occupancy per slot, flag support below two and ignore empty slots. Singletons contribute zero within-slot dispersion. Return unavailable for each zero-total block or overall zero total. Higher values indicate greater geometric consistency. Sorting by a measured attribute can create consistency mechanically. This statistic does not establish semantic identity or predictive utility.

## Stage outputs

1. The extraction manifest and split manifest identify which shapes feed each later stage. Preserve source and representation hashes separately.
2. Each predictor output links its ordering, transform, graph where applicable, input pool, score components, coverage, warnings and runtime to a configuration digest.
3. The selector consumes these measurements under the [preregistration](PREREGISTRATION.md). Training consumes the approved ordering view, split, model settings and seed. Save progress using the [recovery contract](GUIDELINES.md#portable-export).
4. Evaluation links samples, metric configuration and checkpoint to the experiment ID. Retain disaggregated results for pairing, uncertainty and accounting in the [results record](RESULTS.md).

### Batch K representation

Use native canonical features. Height compares (y,x,z) overriding synthetic Y, volume (−V,x,y,z), Hilbert (index,x,y,z). Finish with lengths, rotation and opaque ID as above. Quantise XYZ centres on the training corner cube with span=max(hi−lo), origin=(lo+hi−span)/2. Floor 1024 times each unit coordinate and clip to [0,1023]. Use Skilling axes-to-transpose, forward axis exchange, Gray encoding and XYZ bit interleaving MSB first. Random sorts SHA-256 priorities on compact JSON ["3dprimrep-sprint0-random-v1",group,zero-based position] with position breaking hash ties. Positions follow full native geometry then ID.

Fit the Batch A transform on canonical real rows in group and geometry order. For nonconstant channels stop for review at or below the scale floor 1e−6 × max(1,max absolute observed channel). Keep float64 predictor geometry. Model targets are 51 × 13 float32, weighted geometry then unit binary presence, with trailing all-zero rows. Noise covers every coordinate. Only the loss sees the clean mask. Per shape add geometry squared velocity error on real slots divided by 12 max(1,n) to presence MSE over 51. Padding control includes all geometry divided by 612. Retain slots with presence ≥ 0.5, record holes, empty outputs and invalid values without resampling.

P1 numerator squared is the sum of squared weighted differences over the common prefix plus |n−m|. A new terminal slot costs one squared unit. An insertion may also shift every subsequent pairing. This masked dissimilarity need not obey the triangle inequality. Full sensitivity uses all 663 coordinates including presence, evaluated before float32 rounding. Divide each norm by the unchanged native PS-2048 edge distance. Never add epsilon or match boxes.

### Batch L P2

Reconstruct [Batch K](#batch-k-representation) float64 clean endpoints from canonical records before rounding. For each centred N × D matrix divided by √N use full singular values s. Population eigenvalues are s², integrated score π sum(s)/2. Report total, per-coordinate, trace, same-time Gaussian IV, spectrum and numerical rank (s above max(N,D) × machine epsilon × largest s). Rank threshold never truncates scores. Use all channels including binary presence, geometry-only D=612 and presence-only D=51. Preserve cross-covariance in the primary. No jitter or whitening.

For [Batch L](PREREGISTRATION.md#batch-l-measurements) use the [finite posterior](#empirical-p2) formula over all references with uniform mass. Evaluate in float64 batches via dot products, omitting the common state norm from log weights. Check nonfinite values and handle cancellation near collapse via direct weighted residuals. Compare to the matched reference-only Gaussian. The held-out finite-bank mean differs from population IV. Cardinality concentration can reflect informative existence channels as well as limited support.
