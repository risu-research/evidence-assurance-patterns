# Pattern composition

Eight scenarios test a requested addition, the declared commit association, and the availability of a comparison copy. Only the normal and restored scenarios meet all three conditions. The harness executes 16 Probe reviews and derives 64 acceptance decisions across eight configurations. The CI records are locally authored fixtures.

To replay, copy this directory to a temporary location and run `python3.13 run.py` on Linux with Git at `/usr/bin/git`, SQLite and venv. Compare the generated `results.csv` with the archived CSV. The script replaces its output files.

P1 selects the independent or submission-derived expected change; P2 includes or omits the declared commit check; P3 selects the current or initial artifact verdict. All configurations use the same component reports.
