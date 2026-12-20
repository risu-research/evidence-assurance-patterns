# Data guide

## Evidence scope

`rq1/execution-outcomes/evidence/` contains command records and coverage databases from NetworkX (development) and jsonschema (evaluation). Compare database SHA-256 digests within each project and read `rc` from `command.json`. Seven executions yield nine pairs. The runs include deliberately changed test conditions.

`rq1/coverage-claims/` contains 14 command cases, before/after database states, recorded answers and an independent SQLite decoder (`audit.py`). The 42 questions compare primary coverage semantics, shard inventory and shard semantics. The aggregate baseline returns 38 correct, three wrong and one unknown; exact inspection returns 41 correct and one unknown. Coverage.py 7.13.3, Python 3.13.5 and pytest 9.0.2 were used in the recorded studies. See https://coverage.readthedocs.io/en/7.13.3/ and https://docs.pytest.org/.

## Pattern composition (Table I)

`rq2/results.csv` contains one row per scenario and configuration. `p1`, `p2`, `p3` indicate enabled responsibilities; `git`, `artifact`, `declared` and `used_artifact` record component verdicts; `expected` and `accepted` record binary decisions. `reports.json` contains the 16 component reviews. Unsupported acceptance means accepted=true with expected=false; missed acceptance is the reverse.

## Bounded reuse (Table II)

- `rq3/selective-inspection/results.json`: 21 conditions × 31 question sets; `calls` records selective analysis calls, with one eager call per row.
- `rq3/snapshot-reuse/results.json`: 12 cases × eight requests; case totals record analysis calls and logical source bytes.
- `rq3/observation-reuse/results.json`: the same request sequence, with per-implementation hash byte totals and verdicts.
- `rq3/cross-format-reuse/results.json`: eight fixtures, 48 questions per fixture, seven timing repetitions per implementation, and three controls per fixture. Timing statistics sum the per-fixture medians.

Historical JSON field names and captured paths remain unchanged so recorded bytes can be checked against their original digests. The root verifier interprets these fields. Byte volumes are logical processing volumes; MB uses 1,000,000 bytes. The first three reuse studies are record-based recalculations; their external CI payloads are not distributed here.

## Integrity

`MANIFEST.sha256` lists package files. `provenance/source_files.json` lists retained original evidence and its content digest. The manifest is a consistency check, not a signature.
