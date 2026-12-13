# Proposed task: bounded service in cyclic arbitration

Implement the abstract arbiter contract in README.md. Return a one-hot completed-service mask and next priority pointer for each input. Write a checker that accepts N=1..4, explores every reachable state under all request masks, ready values and synchronous resets, and reports:

1. Whether each safety and cyclic-priority obligation holds.
2. Whether a continuously asserted request can miss N consecutive ready opportunities without a reset.
3. A reproducible counterexample trace when a property fails.

Represent input assumptions explicitly. Explain why arbitrary backpressure invalidates a bound measured in wall-clock cycles, while the ready-opportunity bound remains meaningful. Handle N=1, sparse requests, wraparound, idle, reset during contention and reset during a stall.

Reference implementation: arbiter.py. Independent contract predicates and BFS monitor: verify.py. Directed tests and mutation checks: test_arbiter.py. Committed observations: results.json.

Review dimensions: contract accuracy; complete reachable-state exploration; validity and replayability of counterexamples; explicit fairness assumptions; boundary-case handling; and clear limitation statements. This public sample includes its full criteria and is not a secret production assessment. The proposed task was newly authored with AI assistance based on the applicant's stated formal-verification experience, not extracted from proprietary project work.
