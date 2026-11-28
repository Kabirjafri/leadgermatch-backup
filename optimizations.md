# Optimizations

## Implemented
- **$O(1)$ Event Deduplication Lookup (`workflows.py`):** Used a Python `set` (`seen_ids`) inside `net()` so checking whether an `event_id` has already been processed runs in $O(1)$ average time ($O(N)$ overall per event list) rather than scanning previously seen items in $O(N^2)$ time.
- **Deterministic Priority Triage (`product.py`):** Sorted open exceptions using `key=lambda r: (-abs(r[3]), r[0])` so the finance reviewer immediately sees the highest-value discrepancies at the top of the exceptions table with deterministic alphabetical tie-breaking.
- **Verification on Supplied Dataset:** Executed `python3 demo.py` across all 6,000 synthetic records (`2,000` `net`, `2,000` `state`, `2,000` `match`) and verified all 309 unit tests (`300` supplied + `9` new regression/feature tests) pass cleanly.
- **Trade-off:** Maintaining `seen_ids` requires $O(U)$ auxiliary memory (where $U$ is the number of unique event IDs per call) in exchange for linear $O(N)$ runtime and zero mutation of the caller's input sequence.

## Considered but not implemented
- **Pre-indexing settlement rows into a dictionary in `product.py`:** Grouping settlement rows by normalized reference in a `defaultdict(list)` would reduce repeated filtering across many payment references from $O(R \times S)$ to $O(R + S)$. Deferred because the browser form caps inputs at 200 rows (`app.py`)[span_66](start_span)[span_66](end_span) and keeping `match(ref, expected, rows)` self-contained preserves exact compatibility with the unit test contract.

## Future improvements
- **CSV / JSON Export Endpoint:** Add a `/export.csv` download route in `app.py` so reviewers can download the Shift Handover Summary directly as a spreadsheet.
- **Persistent Audit Log:** Store reviewer follow-up notes with timestamps in a local SQLite database (`sqlite3` from Python's standard library) so notes persist across server restarts.
