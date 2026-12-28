# Analysis design and chronology

The mathematical population is the set of reachable first-stop boards, with the first mark X and an immediate stop at any line or a full board. The label is whether X won. The unit at deployment can be a board, a symmetry class, a legal history, or a sequence of uniformly random choices. We distinguish all four sampling laws and never infer a real player's distribution.

We have already examined the public description, margins, official fold overlap and row-to-class map. We know that 956 of the 958 held-out rows have an orbit mate in the matching training fold, that the two singletons are positive, and that a classifier on occupancy alone can miss just 16 draws. We have inspected representation cardinalities and tuned a complete signature against arbitrary ternary arrays. These observations motivate the experiment. This document fixes comparisons before computing the tables below. It is a local protocol, with no external preregistration.

## Official split comparisons

Use the active Task 49 on data 50. A single empirical lookup rule estimates the fraction of positive labels among training rows with exactly the same observed key. Resolve exact ties by the first category in the official class declaration. If the key is unsupported predict the most frequent training class with point mass. The fallback ties are resolved in class order. The rule is intentionally simple to isolate support and information effects. No test label, test frequency or split identifier is an input to the rule.

The keys are the number of occupied squares, the number of X marks, counts by corner, side midpoint and centre with X alone, counts in those zones for all three symbols, and the full board modulo square symmetries. The first two keys compare termination time with mark count. The zone keys cross mark visibility with partial location. The last key diagnoses plain orbit memorization with an exact invariant fixed for the whole ternary cube. The companion X-only orbit diagnostic stays local. Do not submit two models with identical prediction and probability vectors.

Generate candidate runs only from stock scikit-learn classes and named SciPy functions. XML must round-trip, and every output must match independent direct arithmetic. Retain the row order and full predictions privately. The task owner handles any remote requests and duplicate checks.

## Local counterfactuals

For each official held-out row keep the test example fixed. Remove all symmetry relatives from the training fold. Compare with deleting other same-label examples at the same move count, keeping training size fixed. Where possible match the removed records on the key as well. Keep separate the population where this stronger matching is impossible. Report exact expectations over uniform admissible deletions, with training/test support, fallback usage, accuracy and class probability error quantified under all four sampling laws. These estimands concern perturbations to the training set, not a proposed replacement for official runs.

Audit all eight-element square symmetries, all subgroups if useful, and paired losses on the same held-out cases. Check against explicit enumeration. Do not treat symmetry mates, records within a held-out fold or alternative sampling laws as independent replications. The design concerns finite populations, not causal or prospective validation.

