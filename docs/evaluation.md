# Evaluation protocol
1. Run the synthetic quickstart and regression suite in an isolated local environment. Record runtime, peak RSS, OS and Python version.
2. Select a small representative completed investigation with known handoffs, required independent checks and repeated queries. Map existing export fields to the input contract; record mapping effort and omissions. No changes to operational systems are required.
3. Run without coverage attestation first. Inspect gaps and restricted capabilities. Only attest coverage and evidence validity when independently established. Keep cross-case or incomplete histories restricted.
4. Have an analyst independently label necessary repeats, potential avoidable repeats and uncertain cases before inspecting IRRA output. Use direct JSON for traceability. Compare precision, missed candidates, uncertainty, and review time. Investigate every false redundancy candidate; never automatically remove checks.
5. Record preparation, maintenance, report review and additional verification minutes. Compare with independently established recoverable labor; do not treat elapsed automation time as analyst labor. Net benefit = recoverable labor minus these costs. IRRA does not calculate confirmed savings.
6. Stop if the envelope is exceeded, evidence is insufficient, review burden outweighs benefit, or any safety concern appears. Keep evaluation separate from production. No telemetry or external service is required.

Suggested use cases: shift handoff reconciliation, repeated collection, failed automation follow-up, missing evidence and recurring activity patterns. No vendor compatibility certification or measured operational savings.
