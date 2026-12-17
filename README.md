# IRRA — Technical Evaluation Release 0.5.0
**EINHERJAR Labs | Investigation Reconciliation and Redundancy Analyzer**

IRRA is a local, read-only diagnostic utility for reviewing recorded incident-response activities. It identifies potentially repeated investigations, evidence gaps and recorded state changes without connecting to security infrastructure. It is not a SIEM, SOAR, remediation engine or security assurance product. No finding authorizes skipping a security check.

## Five-minute evaluation
Extract the source archive, open a terminal in its root, and use Python 3.10 or later (3.13 tested on Linux). No pip installation or runtime dependencies are needed.

```sh
python -m unittest discover -s tests -v
python -m irra examples/evaluation.jsonl evaluation.json --coverage-complete
python -m irra examples/evaluation.jsonl evaluation.html --coverage-complete --html
python -m irra examples/evaluation.jsonl details.json --coverage-complete --mode direct
```

Use `python3` instead if required. Output filenames must not already exist. The synthetic fixture explicitly attests coverage and evidence validity; **do not use `--coverage-complete` on real exports unless coverage has been established independently.** Without it, redundancy conclusions are withheld. Open the HTML locally. Compare results with `examples/expected.json`. The compact default provides counts and sample references; direct JSON provides individual findings. `--mode ordered` requires strictly increasing tenant/case/id, not timestamps. Default disk mode accepts unordered records.

## Use cases
- Review repeated evidence collection and queries after shift handoffs.
- Identify recorded completion without evidence or unresolved dependencies.
- Distinguish mandatory or independent verification from potential repetition.
- Inspect recurring patterns by tenant, activity type and reason code.
- Evaluate whether review effort is justified before changing any workflow.

## Operating envelope
CLI: at most 100,000 records, 64 MiB input, 64 KiB per line, 2,000 records and 4 MiB per tenant/case. Limits are conservative input bounds, not guaranteed RSS limits. Run in a low-privilege isolated process with external memory/time/disk quotas. Default mode uses temporary SQLite files; use a trusted encrypted local temporary directory. Direct mode can use substantially more RAM. Output directory must support hard links; otherwise the command fails without publishing a report. Exit 0 means completed; exit 2 means restricted/failed. Do not use partial stdout from a failed process. Library APIs are development interfaces and do not enforce the CLI envelope.

See [input contract](docs/input.md), [evaluation protocol](docs/evaluation.md), [security](SECURITY.md) and [release notes](docs/release.md). No native vendor integration or production workload reduction is claimed.


License: MIT (see LICENSE). Applies to the distributed IRRA source and documentation only.
