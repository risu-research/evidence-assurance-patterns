# Independent Expectation (P1)

## When to use it
A coding agent can change both a calculation and the test used to assess it. The task owner needs a stable basis for deciding whether the requested behavior was delivered.

## Design
Assign an expectation owner with authority over the requirement. Record the subject, required properties or behavior, revision, and owner. Obtain this record through a channel whose authority is independent of the submitted result. For a narrow task, record the exact expected change; for an exploratory task, use behavioral tests or invariants. When requirements change, record the authorized revision before evaluating against it.

## Example
The RQ2 task requires addition. The submitted multiplication satisfies a plan generated from its own contents, but fails the independently supplied addition plan. See `../rq2/protocol.md` and the `wrong_change` rows in `../rq2/results.csv`.

## Design checks
- Can the producer replace the applicable expectation without authorization?
- Can a reviewer recover the requirement revision used for a finding?
- Can alternative implementations satisfy the same behavioral requirement?

Exact change sets simplify comparison; behavioral criteria accommodate more implementations but require suitable tests. A hash of a plan establishes its byte identity, while the owner's authority comes from the surrounding system.
