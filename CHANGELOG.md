# 0.1.0
Initial private prototype and executed synthetic benchmarks. Not a release candidate.

## 0.2.0
Progressive metadata reporting, conservative coverage and state gates, batch stdin/stdout. Private checkpoint.

## 0.4.0
Case-isolated sequential modes and compact default CLI output; regression and equivalent benchmark.

## 0.5.0
Technical evaluation freeze: conservative CLI limits, strict field validation, corrected traceability wording, evaluation fixture and protocol.


License: MIT (see LICENSE). Applies to the distributed IRRA source and documentation only.

Release verification fix (IRRA-BENCH-001) — benchmarks/run.py omitted coverage attestation for its complete synthetic pairs. Ten events produced zero of five expected candidates. The benchmark now attests its generated fixture and a regression checks all ten classifications. Library and CLI defaults are unchanged.
