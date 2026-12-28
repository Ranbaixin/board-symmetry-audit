# Check the symmetry comparisons

Run `sh reproduce.sh` with GNU coreutils and Python 3.10 or newer. It checks the release hashes and uses the standard library to regenerate all 958 first-stop terminal states, check finite counterexamples, reconstruct counts over the admissible class allocations and verify summary identities. It takes the public fold margins and SDK evidence as inputs. The script leaves assertions enabled.

## Reconstruct from the public records

Use Bash on Linux. The main calculation was tested with CPython 3.14 and the optional OpenML client with CPython 3.12.16. The second path also compares every SDK prediction to the independent calculation. Use fresh output paths and keep downloaded inputs, scratch tables and any individual alignments outside the checkout.

    set -eu
    umask 077
    root=$PWD
    work=$(mktemp -d)
    cd "$root/boards"
    python3 -IB download.py "$work/sources"
    nice -n18 bash replay.sh "$work/sources" "$work/offline"
    python3.12 -m venv "$work/client"
    py="$work/client/bin/python"
    "$py" -m pip install -r requirements.txt
    SDK_PYTHON="$py" nice -n18 bash replay.sh "$work/sources" "$work/with_sdk"
    cd "$root"
    "$py" -IB official/public_runs.py

The last command checks the five [public receipts](official/runs.json), the frozen [configuration records](official/parameters.json) and the individual prediction files at OpenML. No account or upload is required. See [component notes](boards/README.md) for the input checks, model definitions, baseline and temporal order of the analysis. The term whole orbit describes a different local partition whose capacity constraints are discussed in the [appendix](boards/APPENDIX.md).

## Rebuild the report

The text, graphics and tables are typeset locally with Typst's bundled fonts. In a fresh checkout at the cited release revision, the following commands build the PDF in a private working directory. The first two commands install the pinned Python binding. They are unnecessary for numerical verification.

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-report.txt
    .venv/bin/python -IB report/render.py --date 2026-12-28 \
      --doi 10.5281/zenodo.25714589 --repository https://github.com/Ranbaixin/board-symmetry-audit \
      --revision "$(git rev-parse HEAD)" --out .local/report.pdf

Use `--draft` in place of the DOI, repository and revision arguments if the checkout has been modified. The script refuses to replace an existing PDF with different bytes. Use a fresh output path when experimenting. There is no CI upload or background process.
