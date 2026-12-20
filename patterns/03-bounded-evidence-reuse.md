# Bounded Evidence Reuse (P3)

## When to use it
A reviewer has already computed an archive digest. A second reviewer asks whether the same archive matches a different expected digest. The existing observation can answer the new question if it still applies.

## Design
Record observations with the inspected subject and state, observed properties, capture conditions, and relevant trust information. For each new claim, check state identity, property coverage, freshness, and trust requirements. Reuse applicable observations and compare them with the current expectation. Acquire missing observations when necessary; return UNKNOWN if the required evidence cannot be obtained.

## Example
In RQ2, `missing_copy` returns UNKNOWN for the current comparison, whereas the initial successful verdict would lead to acceptance. In the snapshot experiment, a source archive changes while size and modification time stay constant; the retained copy still matches its original reference. The observation experiment reuses a digest computation across different comparisons. See `../rq3/snapshot-reuse/results.json` and `../rq3/observation-reuse/results.json`.

## Design checks
- Does the observation refer to a retained snapshot or the current source?
- Are all requested properties available under the required trust and freshness conditions?
- Has the current expectation been applied to those observations?

A trusted immutable reference can make reuse inexpensive. For mutable sources, confirming identity can cost as much as another inspection. Choose fresh inspection when it is simpler or cheaper.
