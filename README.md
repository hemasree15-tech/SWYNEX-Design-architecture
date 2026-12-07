# SWYNEX Task 1 - Design architecture (Demo web deployment, simulated)

All data is **synthetic practice data**. No real accounts, credentials, customer or student records are used.

## Deliverable
- `diagram/architecture.svg` and `diagram/architecture.png`: test architecture with **identity**, **network** and **storage** boundaries.

## Workflow (original -> output)
1. `input/practice-data.csv` (original, unmodified, 24 records, 5 fields) plus `input/data-dictionary.csv`, `input/mock-input.json` (same 24 records as JSON).
2. `src/validate_and_summarize.py` validates every row, then groups records per component and environment.
3. `output/normal-summary.csv`: working output mapping each group to an architecture boundary.
4. `diagram/architecture.*`: diagram whose figures (record counts, requests, GB) come from step 3.
5. `output/validation-results.csv` and `tests/*.log`: validation evidence.

## Run it
```
python3 -I src/validate_and_summarize.py input/practice-data.csv output/normal
python3 -I src/validate_and_summarize.py tests/empty.csv output/empty        # expect REJECTED
python3 -I src/validate_and_summarize.py tests/violation.csv output/violation # expect REJECTED
python3 -I src/validate_and_summarize.py tests/missing.csv output/missing     # expect REJECTED
```
Requires only Python 3 (standard library). Tool for diagram: hand-written SVG, rendered to PNG with rsvg-convert.

## Field meanings and units
| Field | Meaning | Unit |
|---|---|---|
| component | storage, network or compute | category |
| environment | local or preview | category |
| requests | request count | requests |
| storage_gb | storage size | GB |
| unit_cost | cost per unit | fictional currency units (dictionary gives no unit) |

## Mapping to the architecture
- `storage` -> Storage boundary (data stores, one per environment)
- `network` -> Network boundary (public subnet: load balancer, firewall)
- `compute` -> Compute in the private subnet, inside the network boundary
- Identity boundary: test user -> identity provider -> least-privilege roles; only the app-runtime role reaches storage through a private endpoint.

## Assumptions (documented constraints)
- Header must be exactly: component, environment, requests, storage_gb, unit_cost.
- component in {storage, network, compute}; environment in {local, preview}.
- requests 0..1,000,000; storage_gb 1..10 (observed range in the data); unit_cost 1..100 (observed 20..34). These ranges are my own assumptions, not given by the data dictionary.
- Missing or non-integer values are rejected, never replaced.
- Group totals use the sum of requests and storage_gb and the mean of unit_cost. Summing storage_gb across rows treats each row as a separate allocation, which is an assumption.

## Validation (see `output/validation-results.csv`)
| ID | Case | Result |
|---|---|---|
| T01 | Normal input | PASS |
| T02 | Empty input | PASS |
| T03 | Constraint violation (storage_gb = -5) | PASS |
| T04 | Missing value | PASS |

## Limitations
- The architecture is a design diagram only; nothing was deployed.
- Counts in the diagram come from 24 synthetic rows and do not represent real load.
- The diagram's resource types (load balancer, private endpoint, roles) are generic, not tied to one cloud provider.
- Ranges and the cost aggregation are assumptions listed above.
