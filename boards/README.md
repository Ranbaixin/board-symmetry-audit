# Endgame symmetry and evaluation weights

A finite study of [OpenML Task 49](https://www.openml.org/t/49) and [Aha's 958 terminal boards](https://doi.org/10.24432/C5688J). The [report](REPORT.md) explains why two identical sets of perfect test probabilities respond differently to the loss of symmetry matches. The [appendix](APPENDIX.md) contains mathematical arguments and finite certificates. The two [design](DESIGN.md) and [extension](EXPLORATORY.md) notes distinguish screening, initial comparisons and later analyses.

## Reproduce the calculations

These commands use Bash on Linux. Use a new private working directory outside this source tree. The source fetch is public and requires no account. No code in this package publishes anything.

~~~bash
umask 077
work="$(mktemp -d)"
python3 -IB download.py "$work/sources"
nice -n18 bash replay.sh "$work/sources" "$work/offline"
~~~

After downloading, the last command works offline. Python's standard library is enough for the mathematical certificates, public-fold direct lookups, counterfactuals and all aggregate tables except the OpenML SDK check. These were tested with Python 3.14. Keep assertions enabled. The commands write the source copies and temporary products under the private directory and compare the recomputed tables with this package. If the primary input hashes differ, stop and check for a changed dataset or split. The ancillary metadata can change over time.

For the official SDK replay, point SDK_PYTHON to a Python executable with the packages in [requirements.txt](requirements.txt). The tested stack uses Python 3.12.16, OpenML 0.15.2, scikit-learn 1.8.0, NumPy 2.5.5, SciPy 1.18.1 and pandas 3.1.2. In a fresh environment, one possible invocation after the source fetch is

~~~bash
python3.12 -m venv "$work/client"
"$work/client/bin/python" -m pip install -r requirements.txt
SDK_PYTHON="$work/client/bin/python" nice -n18 bash replay.sh "$work/sources" "$work/with_sdk"
~~~

The second replay fetches public task metadata and data through the [OpenML client](https://docs.openml.org/python/usage/). It checks the class order, all nine inputs and the exact training and test order of every fold against a separate parser. The five estimators are built in [models.py](models.py), with one worker and seed 4901 supplied to the client. Every test prediction and both probabilities are compared with direct empirical frequencies and with a model reconstructed from the SDK's own XML. The latter check uses the XML reader of the pinned client. The pipeline stores a named SciPy norm function, so the exact dependency versions matter. XML is only read from this local computation.

Only the private replay tree contains row-level predictions, complete training and test indices, XML, the raw boards and the task cache. The [aggregate SDK check](aggregates/sdk_verified.json) records their order and prediction file hashes, versions and numerical discrepancies. The hashes of generated prediction files can depend on formatting. An unexpected difference warrants a row comparison before claiming agreement. The private files should stay outside any public release. This package contains no remote acceptance receipts or claims of platform verification.

## Checks and outputs

| Implementation | Result |
|---|---|
| [core.py](core.py), [population.py](population.py) | Byte identity of the source rows, explicit square images, line-intersection counts, [population and masses](aggregates/population.json) |
| [models.py](models.py), [sdk.py](sdk.py) | Five official candidate estimators, [SDK and XML verification](aggregates/sdk_verified.json) |
| [evaluate.py](evaluate.py) | [Risk decomposition](aggregates/risk.json) and [subgroup support](aggregates/subgroups.json) |
| [invariance.py](invariance.py) | [All ternary arrays and unrestricted palettes](aggregates/invariance.json) |
| [capacity.py](capacity.py) | [Quota bounds, random-assignment probabilities and identified error counts](aggregates/capacity.json) |
| [whole_folds.py](whole_folds.py), [whole_check.py](whole_check.py) | [Whole-orbit fold matrices and sharp ranges of conditional expected error](aggregates/orbit_folds.json) |
| [recheck.py](recheck.py) | Independent bitboard traversal of every cell permutation, cyclic-coordinate invariants, separate urn process, direct packing checks, optional full private prediction checks |

The input field Class takes the values negative and positive. Keys in the tables are occupancy, marks, marks_regions, regions, orbit and marks_orbit in report terminology. The first two represent move count and X count. The next two count X alone or all symbols by zone. The last two identify entire board or X patterns modulo square symmetry. Only the X-only orbit key is local to the mathematical analysis. The files store exact rational fractions as strings. Brier is for the positive event alone. The symbol indices in the subgroup table refer to the eight explicit permutations in core.py.

## Sources and licensing

- David W. Aha, 1991. [Tic-Tac-Toe Endgame](https://doi.org/10.24432/C5688J). UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The study uses the unmodified input space and labels, constructs features and reports derived aggregates.
- [OpenML data 50](https://www.openml.org/d/50), version 1, and [Task 49](https://www.openml.org/t/49) supply the official order, class declaration and folds. The data page's public access label is distinct from the UCI licence. See the [OpenML terms](https://docs.openml.org/intro/terms/).
- [Source manifest](sources.json) records the anonymous GET URLs, UTC retrieval times, byte lengths, response statuses and SHA-256 checksums. The UTC timestamps for the two design notes on the research host are 2026-12-28 07:45:46 and 08:03:53. These are local records only.
- Code by Ran Baixin, [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0). Original narrative and aggregate results, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Rights in the underlying third-party material remain with its respective owners. No raw records or third-party paper copies are redistributed.
- OpenAI Codex (GPT-6) assisted with literature discovery, derivations, programming, checks and writing. The separate implementations are internal cross-checks, with no claim of external peer review.

