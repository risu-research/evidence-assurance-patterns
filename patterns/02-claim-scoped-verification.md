# Claim-Scoped Verification (P2)

## When to use it
A test archive matches its expected digest, but the accompanying CI record names another commit. A reviewer needs both findings to decide what to do next.

## Design
For each claim, record the subject, property, applicable expectation, evidence references, and comparison conditions. Extract observations relevant to that property and return MATCH for agreement, DIFFER for disagreement, or UNKNOWN when the required information is unavailable. Retain these findings when a downstream policy combines them. A declared commit association and authenticated origin are different claims.

## Example
In RQ2, `other_commit` has the expected tree contents and archive digest but a different declared commit. Requiring that association changes the acceptance decision. RQ1 also shows why a coverage database digest cannot answer a question about command exit status. See `../rq2/results.csv` and `../rq1/execution-outcomes/`.

## Design checks
- Does each verdict name the property it evaluates?
- Can a consumer distinguish missing evidence from contradictory evidence?
- Does the action policy specify which findings it requires?

Fine-grained findings help repair a submission; a gate that only needs a binary decision can stop after a required condition fails. Authorization belongs to the downstream action policy.
