# Perfect scores and unequal dependence on symmetry in a finite classification benchmark

**Ran Baixin** · Technical report · Version 1.0.0 · OpenAI Codex (GPT-6) assisted

[Report and supporting tables](https://doi.org/10.5281/zenodo.25714589) · [Reproduce](REPRODUCE.md) · [Sources and terms](NOTICE.md)

Can two classification rules have exactly the same test probabilities but respond differently to the loss of closely related training examples? We compare lookup rules on 958 terminal boards. The label asks whether X has won.

## Why the same perfect score can conceal a difference

The full-board rule treats rotated and reflected copies as equivalent. An auxiliary rule compares only X positions up to the same symmetries. Both classify **958 of 958** official test rows correctly and return the same probabilities. For 956 queries, the training set contains another board in the same symmetry orbit.

- Remove each query's full-board symmetry matches from its training fold. The first rule makes **332 errors**, the auxiliary rule **76**. It can still use different arrangements of O.
- Remove equal numbers of other rows with the same outcome and move count instead. Both remain perfect.
- The no-match prediction matters. For a negative fallback, the targeted counts become 626 and 62. The reported rules use the training majority, which is positive.

This is a conditional sensitivity analysis with the query and fold fixed. The [report](boards/REPORT.md) also groups entire symmetry classes, studies **83,835,180** feasible allocation matrices and changes the scoring unit from boards to legal histories. The [appendix](boards/APPENDIX.md) explains the finite proofs.

## Five public evaluations

| Observed information | Correct of 958 | OpenML |
|---|---:|---|
| Occupied cell count | 942 | [10596379](https://www.openml.org/r/10596379) |
| Number of X marks | 654 | [10596382](https://www.openml.org/r/10596382) |
| X counts by zone | 782 | [10596385](https://www.openml.org/r/10596385) |
| All symbol counts by zone | 942 | [10596386](https://www.openml.org/r/10596386) |
| Full board up to symmetry | 958 | [10596387](https://www.openml.org/r/10596387) |

The X-only symmetry key was used for analysis only. The two 942-correct methods return different probabilities. Grouped folds and changed fallback rules were not submitted. These tests concern terminal-state classification, with no claim about decision making or play.

Run `sh reproduce.sh` offline for a finite audit. See [reproduction](REPRODUCE.md) for reconstruction with the source data and verification of the official records.

## Citation and terms

The report DOI is reserved for this version. If the deposit is still being processed, use the source revision and [CITATION.cff](CITATION.cff). Code is Apache-2.0. Original text and summary material are CC BY 4.0. See [scope and attribution](NOTICE.md). This report has not undergone peer review.
