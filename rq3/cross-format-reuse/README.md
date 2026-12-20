# Cross-format reuse

Copy this directory to a temporary location. Run `python3 evaluate.py` followed by `python3 audit.py` with SQLite deserialize support and GNU sha256sum. The scripts generate fixtures and replace the result files. Compare verdict counts with the archived results; timing varies by environment. The workload uses closed SQLite databases and ZIP archives.
