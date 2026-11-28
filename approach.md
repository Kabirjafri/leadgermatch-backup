# Approach

## Problem understood
A campus shop finance reviewer (Isha) needs to reconcile payment events, refund states, and settlement payouts at closing time[span_13](start_span)[span_13](end_span). In the starter code, duplicate webhook notifications inflated expected sales, partial and invalid refunds were misclassified, and settlement reconciliation failed when references had formatting differences (case, hyphens, outer whitespace) or arrived as multiple split transfers[span_14](start_span)[span_14](end_span)[span_15](start_span)[span_15](end_span)[span_16](start_span)[span_16](end_span). Beyond fixing these three workflows, the reviewer needed a way to prioritize large discrepancies, see why a payout failed, and attach investigation notes for shift handover[span_17](start_span)[span_17](end_span)[span_18](start_span)[span_18](end_span).

## Codebase map
- `workflows.py`: Core pure-Python business logic (`net`, `state`, `match`)[span_19](start_span)[span_19](end_span)[span_20](start_span)[span_20](end_span).
- `inputs.py`: Input parsing and integer/non-negative validation helpers (`parse`, `whole`)[span_21](start_span)[span_21](end_span).
- `product.py`: Bridges parsed CSV inputs to `workflows.py`, builds reconciliation tables, and adds exception triage, diagnostic hints, and reviewer notes[span_22](start_span)[span_22](end_span)[span_23](start_span)[span_23](end_span).
- `app.py`, `index.html`, `style.css`: Python `http.server` web frontend receiving form POST data, escaping HTML, and rendering tables[span_24](start_span)[span_24](end_span)[span_25](start_span)[span_25](end_span)[span_26](start_span)[span_26](end_span)[span_27](start_span)[span_27](end_span).
- `demo.py` & `data.jsonl`: Offline runner executing 6,000 synthetic records (2,000 per workflow)[span_28](start_span)[span_28](end_span)[span_29](start_span)[span_29](end_span)[span_30](start_span)[span_30](end_span).
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`, `test_feature_triage.py`: Automated `unittest` suites[span_31](start_span)[span_31](end_span)[span_32](start_span)[span_32](end_span).

## Plan
1. Fix `net()` using a `set` of seen event IDs to deduplicate retries while keeping distinct IDs with identical amounts[span_33](start_span)[span_33](end_span)[span_34](start_span)[span_34](end_span).
2. Fix `state()` by validating invalid boundaries (`capture <= 0`, `refund < 0`, `refund > capture`) before classifying `captured`, `partial`, and `refunded`[span_35](start_span)[span_35](end_span).
3. Fix `match()` by normalizing references (`strip()`, removing `-`, `.lower()`), summing all matching settlement rows without amount deduplication, and classifying `missing`, `matched`, `short`, and `excess`[span_36](start_span)[span_36](end_span)[span_37](start_span)[span_37](end_span)[span_38](start_span)[span_38](end_span).
4. Extend `product.py`, `app.py`, `index.html`, and `style.css` to add **Smart Exception Triage, Root-Cause Diagnostics & Reviewer Follow-Up Notes** (including a Shift Handover Summary and Reset button)[span_39](start_span)[span_39](end_span).
5. Add `test_feature_triage.py` covering boundary regressions and feature edge cases[span_40](start_span)[span_40](end_span).

## Implementation summary
- **Issue 1 (`net` in `workflows.py`):** Added `seen_ids = set()` so each `event_id` is summed on first occurrence only[span_41](start_span)[span_41](end_span)[span_42](start_span)[span_42](end_span).
- **Issue 2 (`state` in `workflows.py`):** Added explicit boundary guards returning `invalid`, `captured`, `partial`, or `refunded`[span_43](start_span)[span_43](end_span).
- **Issue 3 (`match` in `workflows.py`):** Added `_normalize_ref()` and summed all matching settlement rows, distinguishing `missing` (no rows) from `matched` (sum equals expected, including `0 == 0`), `short`, and `excess`[span_44](start_span)[span_44](end_span)[span_45](start_span)[span_45](end_span)[span_46](start_span)[span_46](end_span).
- **Original Feature (`product.py`, `app.py`, `index.html`, `style.css`):** Added `diagnose_discrepancy()`, `parse_notes()`, priority sorting by `(-abs(diff), ref)`, a `Shift Handover Summary` table, an optional `notes` field, and a `Reset example` link[span_47](start_span)[span_47](end_span).

## Verification
- Baseline before edits: `python3 -m unittest discover -v` -> `Ran 300 tests` (`56 pass / 244 fail`)[span_48](start_span)[span_48](end_span)[span_49](start_span)[span_49](end_span).
- After fixes and feature tests: `python3 -m unittest discover -v` -> `Ran 309 tests` (`OK`, 0 failures).
- Offline dataset check: `python3 demo.py` -> `Processed: {'net': 2000, 'state': 2000, 'match': 2000}`[span_50](start_span)[span_50](end_span).
- Browser verification (`python3 app.py` at `http://127.0.0.1:8765`): Verified default example (Payment A matched at 1,000 paise; Payment B short by 100 paise with attached note), B=1,000 (0 exceptions), and B=1,100 (excess payout by 100 paise)[span_51](start_span)[span_51](end_span)[span_52](start_span)[span_52](end_span).
