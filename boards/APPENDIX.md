# Mathematical and computational appendix

Notation and the sampling laws are defined in the [report](REPORT.md). These are paper arguments and finite executable certificates. No proof assistant is required.

## A. Recovering a square board from two shapes and the centre

Put the corners \(c_0,c_1,c_2,c_3\) clockwise around the square starting from the upper left. The edge midpoint between \(c_i\) and \(c_{i+1}\) is \(e_i\). All subscripts are modulo four. Write brackets for the **unordered multiset** of the colours inside. Retain two multisets, each with four observations,

\[
D_1=\big\{[c_i,e_{i-1},e_i]\big\}_{i=0}^3,\qquad
D_2=\big\{[c_i,c_{i+1},e_{i+2}]\big\}_{i=0}^3.
\]

The first samples a corner and its incident midpoints. The second samples the endpoints of one side and the opposite midpoint. Neither samples any winning line. Rotation and reflection preserve each of the two collections.

**Proposition A1.** For any colour alphabet, these two collections determine the perimeter up to square symmetry. Adding the centre determines the whole square. For three named colours coded by \(z=1,4,9\), it suffices to retain just the two integers
\[
L_a=\sum_{d\in D_a}\prod_{x\in d} z(x),\qquad a=1,2.
\]

### A.1. Ternary certificate

For every element of \(\{0,1,2\}^9\) evaluate the centre and the two integers. Sort each word to a representative by taking the lexicographically smallest of its eight square images. The two assignments agree as partitions, with 2,862 classes including the centre. With centre fixed this gives 954 classes. A count check by averaging the numbers of fixed perimeter words gives
\[
(3^8+2\cdot3^2+3^4+4\cdot3^5)/8=954.
\]
There are two quarter turns with two cycles each, a half turn with four, and four reflections with five. [invariance.py](invariance.py) asserts that the integer code of each board maps back to the same representative, and that each representative appears. [recheck.py](recheck.py) verifies the reverse direction and injectivity via cyclic coordinates. Both enumerate every word. Ordinary unsquared weights \(1,2,3\) in the sums separate only 672 perimeter classes.

### A.2. Why three colours suffice to test arbitrary palettes

Any recolouring acts on \(D_1,D_2\) by applying the same map to every occurrence. By A.1, identical decks imply equivalent perimeters under every recolouring into three colours. We show this forces the original perimeters to agree up to symmetry.

Suppose a colour occupies a set \(P\) of cells whose setwise stabilizer in \(D_4\) has size at most two. Give it a special symbol and plan to split all other colours between the remaining two symbols. A candidate symmetry must carry \(P\) exactly to the corresponding colour set of the second perimeter. There are at most two such maps, since a nonempty set of them is a coset of the stabilizer. If none works for the original colours, choose one mismatched pair of other colours witnessing each failure. A graph on colour names with at most two edges is bipartite. Its bipartition gives a two-symbol recolouring preserving those mismatches. Together with the special symbol this contradicts the ternary test.

Each singleton has stabilizer of order two. Each two-cell set that is not an opposite pair has stabilizer of order at most two. A palette using more than four colours on eight cells has a singleton. With exactly four colours and no singleton, all colours occupy pairs. The only remaining case has every colour on an opposite pair. Recolouring one colour separately forces it to occupy the same type of opposite pair on both perimeters. The two corner pairs and the two edge pairs admit independent swaps. Reflection about a horizontal axis swaps the corner pairs alone, and reflection in a diagonal swaps the edge pairs alone. These generate every required pair assignment. This proves A1.

Two-symbol recolourings alone do not suffice. With corners \(0012\) and edge midpoints \(0012\) on one perimeter and \(0120\) on the other, the perimeters lie in different orbits. Checking all eight maps from three colours to two gives matching image orbits in every case. The certificate uses synthetic arrays.

### A.3. A second finite proof and minimality within this family

The counts of a given colour in the two collections are \(u+2v\) and \(2u+v\), where \(u,v\) count corners and edge midpoints of that colour. Thus any other candidate has the same two margins. Rename colours by order of appearance in the first word of length eight, using the corners first and the midpoints second. The possible equality patterns are the 4,140 partitions of eight positions. For each pattern, independently permute its corner and midpoint entries and exclude its eight images, allowing for repetitions. The resulting 623,672 inequivalent same-margin comparisons include no equal-deck pair. This argument uses actual unordered triples, with no numerical coding or restriction on the alphabet.

For a fixed centre there are 27 distinct orbits of subsets of the nine positions of sizes one through three. The richest **one** such shape yields 408 different multisets of unordered colours over the 954 ternary perimeter classes. Hence a single shape in this family is insufficient. The two chosen triples succeed. Even pooling every ordered pair histogram over its corresponding position orbit misses some binary patterns. Synthetic row-major binary arrays \(000101101\) and \(001101001\) are inequivalent but agree on all twelve such ordered pair histograms. This is a reconstruction statement. It places no lower bound on arbitrary feature maps, prediction of the target alone or the number of real coordinates needed for an unrestricted encoding.

### A.4. Implementation as a stock estimator

The official folds have all three symbols at every cell in training. The ordinal encoding gives blank, O and X the values 0, 1 and 2. The full-colour models use a constant replacement of 0 by 3, implemented by SimpleImputer configured to map precisely zero to that constant. This rotates three positive integer codes without estimating an imputation statistic. The squared values for O, X and blank are \(1,4,9\).

Occupancy and X count use Euclidean norms of binary mark indicators. X zones use two such norms and the centre. Full zones use norms of the four positive codes in each zone. If a zone contains \(x\) X marks and \(b\) blanks, the squared norm equals \(4+3x+8b\), which is injective over possible zone counts. Indeed \(3\Delta x=-8\Delta b\) would require a nonzero \(\Delta x\) to have magnitude at least eight.

For full orbits, interaction-only polynomial features generate triple products. Only the two groups of four displayed above and the centre pass to the classifier. Euclidean pooling gives \(\sqrt{L_1},\sqrt{L_2}\). FeatureAgglomeration with one cluster pools the entire second block regardless of its dendrogram, using the same SciPy norm as the first. Since both integers lie between 0 and \(4\cdot9^3=2916\), any distinct square roots differ by at least \(1/108\). The radius \(10^{-5}\) admits equal keys and excludes all distinct keys. The SDK check also applies the XML-reinstantiated transform to the entire ternary cube.

## B. Quota constraints and the probability of a perfect score

Within a stratum let \(q_i\) be the number of test positions in fold \(i\). An orbit is a packet of indistinguishable size for capacity purposes, but it has a known total evaluation weight. If all its records enter a single test fold it is **whole** and none of its records has a training mate. Otherwise all its records have a mate. We use distinct strata for each class, or for each class and move count.

### B.1. A divisibility criterion

Suppose the possible packet sizes form a divisibility chain, here \(1,2,4,8\). A selected subcollection with \(m_s\) packets of size \(s\) can be placed whole if and only if for every size \(s\),

\[
\sum_{h\ge s}h m_h\ \le\ s\sum_i\lfloor q_i/s\rfloor.
\]

Necessity follows by counting available size-\(s\) slots. For sufficiency, place the selected packets in descending size. Every larger packet of size \(h\) consumes exactly \(h/s\) slots at level \(s\), regardless of the fold chosen. Thus at every step a fitting fold exists. For given \(m_s\), taking the largest weights at each size maximizes the whole mass. A dynamic program tracks previously used rows and maximum retained weight. With positive weights, no remaining packet can fit in a single residual capacity at an optimum. Fill all remaining slots arbitrarily. Every remaining packet splits. This constructs the optimum for actual row assignments.

Maximum whole mass gives minimum exposure. Maximum whole negative mass gives minimum accuracy for full-orbit lookup because the fallback is positive. The weighted objectives are optimized separately. [capacity.py](capacity.py) implements this recursion. The other calculation enumerates all size-count vectors and fills the first fitting bin directly.

### B.2. Uniform assignments preserving the test margins

Under a uniformly random assignment of the \(N=\sum q_i\) labelled rows to test positions, a particular packet of size \(s\) remains whole with probability
\[
p_s=\frac{\sum_i\binom{q_i}{s}}{\binom Ns}.
\]
Linearity gives the expected whole mass without assuming independence between packets.

For perfect classification no negative packet may remain whole. In one negative stratum write \(m_4,m_8\) for its numbers of size-four and size-eight packets. Let \((q)_h=q!/(q-h)!\) for \(0\le h\le q\), zero otherwise. Define
\[
G(x,y)=\prod_i\sum_{4u+8v\le q_i}
\frac{(q_i)_{4u+8v}}{u!\,v!}x^u y^v .
\]
For fixed sets of \(a\) and \(b\) packets the number of ways to place those packets whole in distinct labelled slots is \(a!b![x^a y^b]G\). The remaining rows can use any free slots. Inclusion-exclusion gives the probability of no whole negative packet in this stratum,

\[
\sum_{a=0}^{m_4}\sum_{b=0}^{m_8}(-1)^{a+b}
\binom{m_4}{a}\binom{m_8}{b}
\frac{a!b![x^a y^b]G}{(N)_{4a+8b}}.
\]

Multiply over independent negative strata. One implementation uses labelled-packet counts and another expands the generating polynomial directly. [Exact results](aggregates/capacity.json) include all margins, packet-size distributions, optimal whole counts and probabilities.

## C. Balanced whole-orbit designs

### C.1. The closest feasible quotas

The ten test folds have original \((\mathrm{size},\mathrm{negative})\) counts \((96,33)\) six times, \((96,34)\) twice and \((95,33)\) twice. Negative orbits have size four or eight. Consequently each new negative count must be divisible by four. Under the sum of absolute changes, a nearest vector with sum 332 must use only 32 and 36. If a count were smaller, transferring four negatives to it from a fold with at least 36 would decrease cost. If a count were larger, shifting four from it to a fold of at most 32 would also decrease cost. Thus there are three 36s. Putting them on both original 34s and one of the 33s minimizes the change, at \(4+3+7=14\).

There are two positive singleton and two positive doubleton orbits. Each odd test fold needs one singleton. The remaining positive requirement there is two modulo four, requiring one doubleton in each. The rest must be filled with fours and eights. Define
\[
V_h(z)=1+z+\cdots+z^h .
\]
The 36 negative size-eight orbits have four slots in each of ten folds, giving \([z^{36}]V_4^{10}=715\) possible vectors. Positive size-eight slots depend on which original 33 is raised. Once these two vectors and the locations of the larger negative quotas are known, every remaining count is forced.

| Placement of the extra 36 | Choices | Positive size-eight vector count | Matrices per placement |
|---|---:|---:|---:|
| Size 96 | 6 | \([z^{68}]V_7^5 V_8^5=11440\) | 8,179,600 |
| Size 95 | 2 | \([z^{68}]V_7^4 V_8^6=24306\) | 17,378,790 |

All these patterns are feasible. For each type, permute its orbits into the indicated slots and every fold size is satisfied. The total number of capacity matrices is \(6\cdot8179600+2\cdot17378790=83835180\). A matrix generally represents many concrete data partitions.

### C.2. Probability calculation at a fixed matrix

Index packet types by \(j=(y,s)\), meaning class \(y\) and size \(s\). Let \(n_j\) be the number of packets of type \(j\), and \(b_j\) the seats of that type in the fold under consideration. Orbits are assigned by a uniform permutation within each type. For a query orbit \(A\), let \(k_j\) count the packets with its key and \(d_j\) equal one for the type of \(A\) and zero for other types.

The unconditional probability that \(A\) enters this fold and the fold holds exactly \(h_j\) packets of the key for every type is
\[
\prod_j
\frac{\binom{k_j-d_j}{h_j-d_j}\binom{n_j-k_j}{b_j-h_j}}
     {\binom{n_j}{b_j}} .
\]
Infeasible terms vanish. The count of training rows with the key and label \(y\) is
\(\sum_{j=(y,s)}s(k_j-h_j)\). These counts determine the class vote and the unsupported-key fallback. Sum the resulting error times the evaluation mass of \(A\) over the choices of \(h_j\), the query orbits and the folds. Each held-out row appears once in expectation. This needs independence of the permutations across types. It does not require independence of different test folds.

### C.3. Sharp ranges and independent checks

At a specified placement let \(\ell_i(a,b)\) be the unconditional expected error mass contributed by fold \(i\) when it holds \(a\) negative and \(b\) positive size-eight packets. All the other counts in that fold are forced. For each rule and law, begin with zero cost at \((0,0)\) and apply
\[
V_i(u,v)=\min_{a,b}\{V_{i-1}(u-a,v-b)+\ell_i(a,b)\}
\]
over feasible local choices. The target is \(V_{10}(36,68)\). Maximizing gives the other endpoint. Every transition sequence corresponds to a valid capacity matrix and vice versa. Considering both placement types proves sharpness. The computation uses exact rational probabilities and a common integer scale for optimization.

[whole_folds.py](whole_folds.py) uses the query-orbit calculation and tracks deficits from maximum eight-packet counts. [whole_check.py](whole_check.py) does not condition on a designated query. It enumerates how many same-key packets enter the test fold and sums selected masses. In a type with \(k\) relevant packets and \(h\) selected, each relevant packet contributes to \(\binom{k-1}{h-1}\) of their subsets. Multiplying by the number of possible other packets gives the held-out weight associated with each vote. The second program checks all extrema by recursion on remaining counts and verifies the matrix total using inclusion-exclusion for bounded compositions. All reported bounds agree exactly.

