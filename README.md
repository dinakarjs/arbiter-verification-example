# Arbiter verification example

A small, reproducible finite-state verification portfolio example for **Srinivasa Dinakar Jainti**, created in December 2026 with AI assistance. The professional context is the applicant's experience with formal verification of a complex PCIe arbiter, an in-memory compute engine for LLM inference, and a NoC arbiter.

**Provenance:** This implementation, checker, tests and documentation were newly generated with ChatGPT/Codex assistance for a portfolio demonstration. They are not historical research code personally written by the applicant, not employer RTL, and not a published research result. Human technical review by the applicant is pending. Local automated checks were executed; their output is reproducible below. This example models arbitration only; it does not implement a PCIe controller, a NoC, or an in-memory compute engine.

## Contract

- `N` requesters, with a bit-mask of requests and a cyclic priority pointer `p`.
- An input `ready` indicates a service opportunity. A grant means **completed service**, not a held AXI-valid signal.
- Synchronous reset suppresses all grants and resets `p` to zero, regardless of requests or ready.
- When not ready, grants are zero and the pointer is unchanged.
- With ready and no requests, grants are zero and the pointer is unchanged.
- Otherwise choose the requester minimizing `(i - p) mod N`, issue its one-hot grant, then set `p = (i + 1) mod N`.
- Requests can change freely between steps. No packet ownership, transaction locking, weights, QoS, CDC, credits, or protocol-specific timing is modeled.

## Properties

1. **Safety:** pointer range, one-hot-or-zero grants, grants only to requesters, reset behavior, backpressure behavior, idle behavior and work conservation.
2. **Cyclic priority:** independently calculate the winner using modular distance and check pointer updates. The implementation scans from the pointer; the oracle ranks active indices.
3. **Bounded service:** for any requester that keeps requesting without reset, at most `N-1` ready opportunities may be missed before service. The monitor fails on the `N`th miss. Request withdrawal or reset cancels the obligation; stalled cycles do not increase the counter. No finite wall-clock latency or unconditional progress is claimed when ready can remain false forever.

The verifier performs breadth-first exploration from reset. Safety and priority use the reachable pointer states. The bounded-service check explores pointer plus per-requester monitor counters and produces a shortest counterexample in that explored transition system. Exhaustion is finite because failing counter values terminate the search. This is executable finite-state model checking for the specified small instances, not a symbolic proof for arbitrary N or commercial RTL formal sign-off.

## Run

Python 3.10 or later; standard library only. From this directory:

```sh
python3 -m unittest -v
python3 verify.py --max-n 4 --output results.json
```

The demonstration CLI permits N up to 5 to limit state-space growth. The committed results cover N=1..4.

## Observed validation

- 9 unit tests passed, including directed traces, exhaustive checks and counterexample replay.
- 12/12 reference property checks passed (three property groups for each N=1..4).
- 60 total configuration/property results are recorded in `results.json`.
- All four deliberately faulty implementations were detected at N=3.

| N | Safety states / edges | Priority states / edges | Service-monitor states / edges |
|---|---:|---:|---:|
| 1 | 1 / 8 | 1 / 8 | 1 / 8 |
| 2 | 2 / 32 | 2 / 32 | 4 / 64 |
| 3 | 3 / 96 | 3 / 96 | 18 / 576 |
| 4 | 4 / 256 | 4 / 256 | 96 / 6144 |

| Deliberate fault | Expected detector |
|---|---|
| Grant every requesting input | Grant exclusivity |
| Ignore ready/backpressure | Backpressure contract |
| Freeze priority pointer | Pointer update; bounded service |
| Fixed lowest-index priority | Cyclic priority; bounded service |

Passing one property group does not imply overall correctness. A multi-grant mutant can pass a service-only monitor while violating exclusivity. The three groups must be considered together. Some faults are observationally equivalent to the reference for N=1.

## Possible AI evaluation task

See `TASK.md` for a proposed coding task. All checks and examples here are public: this is a transparent portfolio, not a held-out benchmark. Any future benchmark evaluation would need independently reviewed requirements, additional unseen tests and a contamination policy.

## Limitations

This work demonstrates discrete-state reasoning and validation. It does not establish experience in numerical analysis, scientific computing or original computational mathematics research. No employer code, private research project, proprietary topology or measured commercial-project results are included. It should be represented to recruiters with the AI-assistance and new-artifact disclosures above.
