# Research proposal · Path 05 v2.1

This is the portable research brief for the 8 December 2026 revision of `Path05_Revised.md`, with the researcher's subsequent sprint clarifications. Source SHA-256 for comparison with the read-only draft is `bafd8323a9148e1c7acc95b1659afa96c570c9e933b876ec14fd69f619d604be`. The older proposal and work plan supply background only.

## Question and hypotheses

For a fixed small flow-matching (FM) model, which ordering of an identical set of oriented cuboids reaches a prespecified held-out quality at the least total GPU cost? Can a data-only selector anticipate that choice? Does any advantage persist when training lasts longer or more training shapes become available?

Three hypotheses motivate the comparison. These are expectations to test, with no ranking asserted here.

- **H1 · Order matters.** Two credible, geometry-preserving rules may allocate similar parts to slots differently enough to affect learning beyond the noise floor. A random baseline alone cannot answer this.
- **H2 · The difference is predictable.** Neighbour distortion and ties, velocity irreducible variance (VIV), or slot consistency may anticipate the relative performance of the rules. A measurable failure could identify where a diagnostic breaks down.
- **H3 · The difference depends on scale.** An early advantage may persist, reverse or disappear. More training steps and more training shapes can have different effects.

For the secondary question, examine where and how often small geometric changes switch the ordering. At such a boundary, or *wall*, two nearby shapes can have distant slot vectors. Exact symmetry ties and near ties are related mechanisms worth measuring separately.

## Study design and limits

Use the released [ShapeAssembly programs](https://github.com/rkjones4/ShapeAssembly/tree/cc22bd84afb65e8e37c7d14bebd9a4a629b5d943/code/data). Extract chairs, tables and storage for the census. Run the pilot on chairs. Transfer to tables or storage and larger budgets depends on the [sprint verdict](SPRINT_0.md#decision-gates). No milestone waits on a reply from an author.

The intervention changes the permutation of executed leaf boxes. The [technical specification](TECHNICAL_SPEC.md) defines the candidate rules, input representation and predictors. Use a small slot-aware FM transformer with learned index embeddings. Padding treatment, sorted versus fixed random and removal of index embeddings serve as controls. The [preregistration](PREREGISTRATION.md) defines the comparison against a fixed rule, validation-based short runs and hindsight.

The claim is limited to simplified, parseable furniture built from oriented cuboids. The categories share PartNet origins. Treat them as case studies. Repeated seeds improve within-category comparisons and cannot establish transfer to independent datasets. Report extraction failures, exclusions and the observed size range with every claim. Do not extrapolate savings to larger models or other primitive families.

VecSet, rotation-frame synchronisation, the SAE pilot and unrelated branches are deferred. A matching-based quotient distance may serve as an optional diagnostic. No gate, predictor or required deliverable depends on it.

## Evidence and open questions

The following published context comes from the proposal's source review. Follow the [evidence conventions](GUIDELINES.md#evidence-and-review) for new observations.

| Source | Evidence | Implication or limitation |
|---|---|---|
| [ShapeAssembly](https://rkjones4.github.io/pdf/shapeAssembly.pdf), §§5.1–5.3 and 7 | Canonical programs use semantic and spatial information. Attachment order can affect geometry. Symmetry expansion can exceed 12 leaves. | The paper's order ablation changes more than a permutation. Verify the released declarations and count executed leaves directly. Generic names alone do not establish semantic meaning. |
| [PrimitiveAnything](https://doi.org/10.1145/3721238.3730732), §3.3.1 | Uses height-first lexicographic centroid ordering in a z-up convention. | A y-up height-first analogue is a credible default. Secondary axes require an explicit convention. |
| [Diffusion over Superquadrics](https://arxiv.org/abs/2606.08957) | Reports sensitivity to padding and a smaller difference between volume and height ordering. | Single-study numbers motivate controls. Its runtime and effect sizes are not estimates for this model. |
| [Orbit-Space Geometric Probability Paths](https://arxiv.org/abs/2605.02222), §7.3 | Discusses canonicalisation together with index embeddings. | Check the full ablation before any novelty claim about selection. |
| [Zhong et al. on VIV](https://arxiv.org/abs/2606.03578), Eqs. 4–5 | Relates a time-integrated variance score to image generation quality in studied settings. | The relation to box order is a hypothesis. Scaling and padding can change that score. |

The research contribution under test is selection and persistence. An inexpensive short-run search could erase a selector's practical value. A reproducible null or a well-explained loss of advantage still informs the research question.
