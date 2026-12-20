# Pattern selection and composition

These design cards accompany *Composing Evidence Assurance Patterns for Tool-Using AI Agents*. They describe responsibilities that can be assigned to existing components.

| Pattern | Design decision | Example mechanism |
|---|---|---|
| [P1](01-independent-expectation.md) | Who controls the requirement? | Protected test specification or versioned plan |
| [P2](02-claim-scoped-verification.md) | What does each finding answer? | Typed claim and evidence references |
| [P3](03-bounded-evidence-reuse.md) | When can an observation be reused? | State-bound observation store |

For a code handoff, obtain the applicable expectation from its owner, acquire or retrieve observations for the requested state, evaluate each required claim, then apply the consumer's acceptance policy. Record the expectation revision and observation references with the findings. A deployment policy can require additional approval and permission checks.

The RQ2 harness evaluates eight combinations of these responsibilities using 16 Probe reports and 64 dependent acceptance decisions. P3 in that experiment compares current results with reuse of an initial verdict; the reuse experiments evaluate inspection and observation reuse separately. The cards describe the broader design, with examples from those experiments.
