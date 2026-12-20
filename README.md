# Evidence Assurance Patterns

A coverage database can match its reference even when the test command fails. An archive can match its expected digest while the accompanying CI record names another commit. These examples motivate three architectural patterns for checking evidence in tool-using AI systems.

This package accompanies *Composing Evidence Assurance Patterns for Tool-Using AI Agents*. It contains pattern cards, recorded experiments and executable verification tools.

## Start here

- [Pattern selection and composition](patterns/README.md): choose responsibilities and review an implementation.
- [Data guide](DATA_GUIDE.md): locate the evidence behind each research question and table.
- Run `python3 -B verify_results.py` with Python 3.10 or newer to check the package and recalculate the recorded results offline. Save any redirected output outside this directory.

## Experiments

| Study | Evidence | Main result |
| --- | --- | --- |
| Evidence scope | Seven test runs and 42 coverage questions | Four of nine database pairs match byte for byte; three of those pairs have different exit codes. |
| Pattern composition | Eight scenarios and eight configurations | Unsupported acceptances fall from six to zero; both valid acceptances remain. |
| Bounded reuse | Selective inspection, snapshots, observation reuse and cross-format comparison | Hashing volume falls from 217.91 to 108.95 MB in the 96-request experiment. |

## Replay

The [composition experiment](rq2/README.md) runs with the bundled RISU Probe 0.2.0b1 wheel. The [cross-format experiment](rq3/cross-format-reuse/README.md) generates its own ZIP and SQLite fixtures. The other studies retain recorded evidence for offline recalculation.

## Software and citation

RISU Probe: https://github.com/risu-research/risu-probe. See [citation metadata](CITATION.cff) and [licensing notes](LICENSING.md).
