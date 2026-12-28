# The same perfect scores can hide different dependence on symmetry

**A finite audit of terminal boards, training support and evaluation weights on OpenML Task 49**

Ran Baixin, with OpenAI Codex (GPT-6) assistance. Original analysis and tables, CC BY 4.0. Source code, Apache-2.0.

## Summary

Two lookup rules give identical class probabilities on all 958 official held-out rows. Both classify every row correctly. Both lack an exact training match on the same two rows. When a query's own full-board symmetry class is excluded from its training fold, one rule makes **332 errors** and the other **76**. Deleting the same number of other training rows of the same outcome and move count leaves both perfect. The 256-error difference arises because the second rule retains support from boards with the same X pattern and different placements of O.

A separate calculation uses ten genuinely disjoint sets of symmetry classes. Keeping fold sizes fixed and changing class counts as little as possible permits 83,835,180 matrices of orbit counts. For any such matrix, assign actual orbits uniformly within class and size. The full-board rule has mean board error 34.66%. The X-pattern rule has mean error between 9.42% and 9.47%. A rule using only the number of occupied cells has mean error below 1.671%. Its advantage depends on which objects are sampled. The same 16 missed draws on the official folds account for 1.67% of terminal boards, 18.06% of legal histories, and 12.70% under uniformly random moves.

This is a finite-population analysis of a known-label benchmark. The lookup rules diagnose what can be achieved through training support and the stopping rule. They provide no evidence of learning how to play or of generalization to other games.

## 1. Scope and previous work

[Aha's Tic-Tac-Toe Endgame data](https://doi.org/10.24432/C5688J) encode all 958 legal terminal configurations when X starts. X wins are positive. O wins and draws are negative. There are nine board cells, no missing values, 626 positives and 332 negatives. Blank is a symbol. A game stops immediately when a line is completed or the board fills. We byte-compared the UCI records with the data section of [OpenML data 50](https://www.openml.org/d/50), then independently enumerated the terminal population. [Task 49](https://www.openml.org/t/49) supplies one stratified ten-fold partition. Every official test and training order is preserved.

The following precedents constrain how we interpret the results.

| Earlier work | Relation to this audit |
|---|---|
| [Aha's data notes and historical experiments](https://archive.ics.uci.edu/dataset/101/tic+tac+toe+endgame) and [1991 paper](https://doi.org/10.1016/B978-1-55860-200-7.50027-1) | Constructed features and instance-based learning on terminal positions have a long history. Our object is the comparison of training support under different keys and sampling laws. |
| [Meyer et al., pp. 11–12](https://arxiv.org/pdf/2205.06217#page=11) | Square symmetry, corner and edge classes and equivariant classification have been studied explicitly. Their problem has three outcomes and includes unfinished boards. |
| [Baumann, Linnhoff-Popien and Stein, §II](https://arxiv.org/pdf/2606.20316v2#page=2) | The closest split-design precedent uses 5,478 reachable positions, three classes and a balanced test of 348 boards in disjoint symmetry classes. It studies subgroups and interactions in a quantum circuit. This establishes prior use of orbit holdouts. We use the 958 binary endpoints, their fixed public folds, exact deletion controls and ranges over balanced fold designs. |
| [A. Yong and D. Yong, pp. 1–2](https://ayong.web.illinois.edu/ImportanceGames.arxivJan29.pdf) | The game-tree total, history counts by length and draw fraction among histories are known. We assign those masses to individual terminal boards and keep predictions fixed under reweighting. |
| [Simon, *Reconstructing Colourings of Finite Groups*, ch. 1](https://doi.org/10.18154/RWTH-2017-07674) | Multisets of coloured subpatterns, reconstruction under group actions and merging colours are established ideas. Our supporting certificate concerns just two unordered triple shapes on the square perimeter. |
| [Kapoor and Narayanan](https://arxiv.org/abs/2207.07048) and [StratifiedGroupKFold](https://scikit-learn.org/1.8/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html) | The general distinction between dependence and the intended unit of transfer is established. Here the group structure makes it possible to calculate how close whole-group folds can come to the original quotas. |

Two earlier reports by this author study [overlap on paths of sensor windows](https://doi.org/10.5281/zenodo.25685494) and [paired scores with fixed margins](https://doi.org/10.5281/zenodo.25702523). Here the groups are disjoint equivalence classes of positions. We reconstruct the full finite population, vary training support, and average the resulting lookup votes over constrained allocations. No sensor, gas or imagery results enter the calculations.

The work adds a checkable case where perfect probability vectors fail to determine a training-set intervention, sharp identified sets under explicit information restrictions, whole-orbit fold calculations and a compact representation for the exact control. We make no priority claim. We examined the official overlap and the class margins before specifying the controlled comparisons. [Design](DESIGN.md) and [exploratory additions](EXPLORATORY.md) document the sequence. This was not externally preregistered.

## 2. What the lookup rules can observe

Write \(D_4\) for the eight rotations and reflections of the square. A full-board orbit contains every distinct transformed version of one board. A key maps a board to an observable summary. For the query key, let \(n_0,n_1\) be its negative and positive counts in the training fold. Predict the positive fraction \(n_1/(n_0+n_1)\) when supported. In a tie predict negative. With no support give probability one to the global training majority, always positive here. This deliberately exposes the cost of unsupported keys.

| Key | Information available | Distinct values | Official errors | Unsupported tests |
|---|---|---:|---:|---:|
| Occupancy | Number of occupied cells | 5 | 16 | 0 |
| X count | Number of X marks | 3 | 304 | 0 |
| X zones | X counts by corner, edge midpoint and centre | 23 | 176 | 2 |
| Full zones | Symbol counts in each of the three zones | 62 | 16 | 2 |
| Full orbit | Entire board up to \(D_4\) | 138 | 0 | 2 |
| X orbit, local | X pattern up to \(D_4\), ignoring O versus blank | 51 | 0 | 2 |

The first five are candidate official workflows. We exclude the last from submission because its outputs duplicate the full-orbit outputs. These are local reproductions unless accompanied by separate platform receipts. The two 16-error workflows have different probabilities.

Our five [stock scikit-learn pipelines](models.py) use an empirical [radius lookup](https://scikit-learn.org/1.8/modules/generated/sklearn.neighbors.RadiusNeighborsClassifier.html) on separated keys. Their transformations use only the nine inputs. Neither a line test nor a computed label appears in the pipelines. The official estimator implementations, their OpenML XML round trips and a direct lookup agree on 4,790 predictions and both class probabilities. The direct implementation compares rotations and reflections explicitly. The serialized full-orbit pipeline uses two sums of products of non-collinear cells, plus the centre. [Appendix A](APPENDIX.md) proves equivalence on all \(3^9\) ternary boards, including illegal positions.

### 2.1. Why the two perfect results are possible

The 138 symmetry classes have sizes 1, 2, 4 and 8 with counts 2, 2, 30 and 104. In the published folds every non-singleton class spans at least two folds. Thus 956 rows can retrieve the correct outcome by an exact symmetry match. The two singleton cases are positive, so fallback handles both. All X patterns that occur in multiple full-board orbits have the same label across those orbits, since only X locations determine whether X has a line.

The [subgroup audit](aggregates/subgroups.json) shows that all rotations alone already give the same perfect classification with two unsupported cases. A horizontal and vertical reflection group also yields zero errors but has twelve unsupported cases. Raw equality without symmetry finds zero matches and gives 332 errors. These results are consistent with a support effect. Symmetry is a valid prior for the task. A high score on its own does not establish transfer beyond previously seen symmetry classes.

## 3. What the evaluation weights mean

For each terminal board \(b\), let \(t\) be the move count and \(H_b\) the number of legal ordered histories ending at it. If there is a winner, the last mark must belong to every completed line. Write \(a\) for the size of their intersection. After choosing one of these cells, all orders of the other marks for each player are valid. Earlier wins are impossible by monotonicity after removing that last mark. Thus

\[
H_b=a\lfloor (t-1)/2\rfloor!\,\lfloor t/2\rfloor!.
\]

For a draw, \(H_b=5!4!\). An independent propagation over reachable states and a separate traversal of all \(9!\) cell orders check these counts.

| Moves | Outcome | Possible last cells | Boards | Orbits | Histories | Full cell orders |
|---:|---|---:|---:|---:|---:|---:|
| 5 | X | 3 | 120 | 21 | 1,440 | 34,560 |
| 6 | O | 3 | 148 | 21 | 5,328 | 31,968 |
| 7 | X | 3 | 444 | 58 | 47,952 | 95,904 |
| 8 | O | 3 | 168 | 23 | 72,576 | 72,576 |
| 9 | Draw | 5 | 16 | 3 | 46,080 | 46,080 |
| 9 | X | 1 | 22 | 6 | 12,672 | 12,672 |
| 9 | X | 3 | 40 | 6 | 69,120 | 69,120 |

Take a fixed row loss \(L_b\). The four risks are \(\sum_b w_b L_b\) with weights

\[
\frac1{958},\qquad \frac1{138|\mathrm{orb}(b)|},\qquad
\frac{H_b}{255168},\qquad \frac{H_b(9-t)!}{9!}.
\]

These laws choose a terminal board uniformly, an orbit uniformly then a board within it, a legal history uniformly, or an unused cell uniformly at every step. In the last case the unused suffix can be permuted arbitrarily after the stop. This explains why equal weighting of histories and uniform random moves differ. None of the four laws is assumed to describe human players.

Before the ninth move the parity of \(t\) determines which player just won. On move nine the 62 X wins outnumber the 16 draws, including within each official training fold. The occupancy lookup learns this split from training labels. Its errors are exactly the draws, giving risks \(8/479, 1/46, 80/443, 8/63\), respectively. This is a genuine terminal-state shortcut. It would have a different meaning in a task that also presented unfinished states.

## 4. Removing symmetry matches while holding the tests fixed

For each test row in the published folds define \(d\) as its number of full-board orbit mates in training. The targeted calculation removes all \(d\). For a size-matched control, remove \(d\) other training rows sampled without replacement from the same outcome and move count, excluding the query orbit. All 958 controls are feasible. The labels define this retrospective comparison only. No such information enters a prediction. Different queries can induce different training sets.

If \(K\) of \(M\) eligible controls share the query key, the number \(J\) of lost matches has probability

\[
P(J=j)=\frac{\binom Kj\binom{M-K}{d-j}}{\binom Md}.
\]

All deleted matches carry the query's label. Targeted removal has \(J=d\). The exact calculations average the **loss** over possible \(J\), including changes of support. For these lookup rules, increasing \(j\) cannot improve the query's label share as long as any support remains. If the last support vanishes, the preceding matches were all correct and the fallback can only tie or worsen the result. Thus original, random-control and targeted losses are ordered row by row for misclassification and squared positive-probability error.

| Key | Original errors | Expected control errors | Targeted errors | Targeted unsupported | Strong match impossible |
|---|---:|---:|---:|---:|---:|
| Occupancy | 16 | 16 | 16 | 0 | 0 |
| X count | 304 | 304 | 304 | 0 | 0 |
| X zones | 176 | 176 | 206 | 26 | 78 |
| Full zones | 16 | 16 | 122 | 142 | 219 |
| Full orbit | 0 | 0 | 332 | 958 | 956 |
| X orbit | 0 | 0 | 76 | 138 | 169 |

The last column counts rows with \(K<d\). If \(K\ge d\), one can also match all deleted rows on the observed key and reproduce the targeted prediction exactly. A failure of that stronger match limits interpretation. For example, all 956 exposed full-orbit cases lack a same-key control outside their orbit, by construction. The experiment diagnoses support loss and cannot isolate a causal effect of symmetry independent of key availability.

| Key | Original Brier | Random control Brier | Targeted Brier |
|---|---:|---:|---:|
| Occupancy | 0.013569 | 0.015661 | 0.015661 |
| X count | 0.210603 | 0.218704 | 0.218704 |
| X zones | 0.134605 | 0.137412 | 0.187494 |
| Full zones | 0.012704 | 0.012893 | 0.126125 |
| Full orbit | 0 | 0 | 0.346555 |
| X orbit | 0 | 0 | 0.079332 |

Brier here means the mean of \((p-y)^2\) with one probability for the positive class. The first two keys are constant at each move count, so the two deletion designs have identical effects on them.

For any two laws \(w,v\), the change from the original score under \(w\) to the targeted score under \(v\) decomposes exactly as

\[
R_T(v)-R_O(w)=
\sum_b (v_b-w_b)L_{O,b}
 + \sum_b v_b(\mathbb E L_{C,b}-L_{O,b})
 + \sum_b v_b(L_{T,b}-\mathbb E L_{C,b}).
\]

The terms change the sampling law, reduce the training size within matched strata, and replace random deletions with orbit deletions. This decomposition fixes that order. A different order can change the allocation of interactions. [Exact fractions](aggregates/risk.json) include both losses and all four laws.

### 4.1. What perfect prediction records identify

For the two perfect workflows the original predicted probabilities and fallback flags agree row for row. Even knowing the total number of keys need not resolve the ambiguity.

**Finite identification result.** Consider hypothetical keys that merge whole full-board orbits only within a single class. Fix 51 keys, the observed perfect probabilities and the same two fallback flags as the X-orbit lookup. The attainable numbers of errors after the targeted deletion are exactly

\[
\{0,4,8,\ldots,324\}\ \cup\ \{332\}.
\]

*Proof.* Every non-singleton orbit occurs in at least two folds, hence offers training support in every fold. The two singleton positives must retain distinct keys of their own to preserve their fallback flags. For negative rows, removing the query orbit causes an error precisely when no other orbit shares their key. All positive rows remain correct. There are eleven negative orbits of size four and 36 of size eight. Choose any subset to stand alone. The remainder can be merged if it is empty or contains at least two orbits. Thus the remaining mass can be zero or any multiple of four from 8 to 332. In units of four, sums up to 11 can use size-one units, and larger sums can use ten or eleven ones and enough twos of the matching parity. A remainder of four would consist of one orbit, so 328 errors are impossible. If the number of negative keys is \(r\) then \(1\le r\le47\). Partition the remaining 89 non-singleton positive orbits into \(49-r\) nonempty blocks to get 51 keys. This gives every stated value. □

This is an information bound using abstract label-pure partitions. It is not a prescription to construct features from held-out labels. The two actual rules use geometry alone. Their key counts are 138 and 51. The 51-key result holds even when that smaller count is supplied as extra information to an analyst of hypothetical keys.

A small addition to the audit record suffices for these empirical-frequency rules. If \(n\) is the original support for a query of label \(y\) and \(n>d\), then the new positive probability is

\[
p_T=(np-dy)/(n-d).
\]

For \(n=d\) apply the known fallback. This requires a key constant on full orbits and exact frequencies. Smoothed probabilities and arbitrary fitted models need other arguments. The benchmark's public source and declared algorithms allow direct recomputation here.

## 5. What the fold margins allow

Define exposure as having at least one other member of one's full-board orbit in the training fold. A whole orbit assigned to one test fold makes all its members unexposed. All members of a split orbit are exposed.

Under the exact lookup, every exposed test is correct and unexposed negatives are the only errors. The official assignment has the maximum possible board exposure, \(956/958\). [Appendix B](APPENDIX.md) computes sharp minima under two sets of margins and gives the exact probability of perfect classification under uniform within-stratum permutation of labelled test slots.

| Preserved test margins | Least exposed boards | Least accuracy | Mean accuracy | Probability of perfect accuracy |
|---|---:|---:|---:|---:|
| Class per fold | 32 | 638/958 | 99.99612% | 99.07419% |
| Class and ply per fold | 80 | 662/958 | 99.99634% | 99.12748% |

In the first row, every negative orbit has size divisible by four. Eight folds require 33 negatives and two require 34. At least \(8+4=12\) negative records must belong to split orbits. Both positives with singleton orbits and the two positive doubletons together cover at most six of the 26 residual places modulo four among positive counts. At least 20 positive records must be exposed. The allocation test attains both minima. No assertion about how the site's original random seed was drawn is required. The probabilities describe specified counterfactual randomizations.

## 6. Disjoint test orbits with the nearest class counts

Targeted deletion keeps a query fixed while changing its training support. To study ordinary group holdouts we also form genuine ten-fold partitions. Keep the official eight test sizes of 96 and two of 95. Minimize the sum of absolute changes in negative counts over folds subject to preserving complete orbits. The minimum is 14. The closest class counts have three folds with 36 negatives and seven with 32.

A **capacity matrix** here records how many orbits of each class and size occupy each labelled test fold. There are 83,835,180 closest matrices. For each matrix, assign the actual orbits uniformly at random to their class and size slots. For each rule and evaluation law, we compute the minimum and maximum of its **conditional mean error** over the matrices. The endpoints in different columns need not occur together. They are not bounds on an individual realized split. See [Appendix C](APPENDIX.md) for exact enumeration and an independent second calculation.

| Key | Uniform boards, error % | Uniform histories, error % |
|---|---:|---:|
| Occupancy | 1.670146–1.670152 | 18.058691–18.058723 |
| X count | 31.8151–31.9647 | 47.0768–47.0973 |
| X zones | 22.0888–23.3631 | 50.1064–55.8406 |
| Full zones | 13.7484–15.0674 | 36.9270–42.7854 |
| Full orbit | 34.6555 | 48.5892 |
| X orbit | 9.4285–9.4678 | 23.9860–24.1131 |

Two rankings are informative. The two perfect official keys have sharply separated mean errors even after matching whole-fold sizes and optimizing class balance. Also, **the ordering of X zones and full orbit reverses with the sampling law for every allowed capacity matrix**. Under uniform boards the largest X-zone mean error is below the full-orbit value. Under uniform histories the smallest X-zone mean error exceeds it. Full orbit always falls back in this experiment, so this second comparison is effectively against the positive-majority classifier. The [exact table](aggregates/orbit_folds.json) includes uniform orbits and uniform moves.

## 7. Limits and practical use

- A board sampled from the same finite distribution as the official rows may legitimately have a transformed training neighbour. A target involving unseen geometry calls for a split at that level.
- Merging O with blank removes some move-count information but X count still carries information about elapsed play. No input directly encodes the class. Occupancy works because of the stopping rule and the selected population.
- The near-perfect occupancy result survives whole-orbit separation. A split audit alone cannot rule out simple shortcuts. Pair it with information controls.
- The probability-one fallback makes failure modes visible and can lead to severe overconfidence. The estimates describe this declared rule only. Changing the unsupported-case policy can change the findings.
- The observations exhaust the finite terminal population. We report exact expectations under named laws and do not use folds as independent replicates. The conclusions carry no claim about modern models, human play or other datasets.

For reproduction use the [source manifest and commands](README.md). The archive contains original code and aggregate tables. It excludes raw measurements, per-row correspondence tables and individual predictions. Ran Baixin is responsible for the work. OpenAI Codex (GPT-6) assisted with mathematical derivation, implementation, literature search, verification and writing. The independent checks are separate algorithms run within this collaboration.

