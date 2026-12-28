# Exploratory extensions

After evaluating the comparisons in DESIGN.md, we noticed the identical full-orbit and X-only outputs and derived the attainable error set for hypothetical class-pure coarsenings. We also enumerated subgroups, studied fixed quotas, and calculated the conditional probability of a perfect exact lookup under random assignments preserving those quotas.

The following additional analysis was specified locally after those results. It asks for a genuinely orbit-disjoint ten-fold design. Preserve the original test sizes, minimize the sum over folds of the absolute changes in negative-class test counts, and consider every matrix of orbit-size counts attaining this minimum. Conditional on a matrix, distribute the distinct orbits of each label and size uniformly, independently across types. For each rule and weighting law, calculate the smallest and largest conditional mean classification error over the admissible matrices. The optimization is over capacity patterns, with no selection of actual groups by their realized errors. These are local tests only.

Neither document is a preregistration. We retain both algebraic and computational checks, including negative and equal results.

