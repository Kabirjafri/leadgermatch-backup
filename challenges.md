# Challenges

## Challenge 1: Distinguishing a present zero-paise settlement from a missing settlement
- **What happened?** When expected net payment is `0` paise, a payment with no settlement rows at all must return `missing`, whereas a payment with an explicit `0`-paise settlement row (`[("TX3", 0)]`) must return `matched`[span_53](start_span)[span_53](end_span).
- **What did you try first, and what did you observe?** Checking `if sum(matching_amounts) == 0` treated both cases identically and misclassified missing rows as matched when `expected == 0`.
- **How did you find the cause?** Reviewing the boundary examples showed that presence of a settlement record (`len(matching_amounts) > 0`) must be evaluated before summing amounts[span_54](start_span)[span_54](end_span).
- **What change resolved it?** Checked `if not matching_amounts: return "missing"` first in `match()`, before computing `settled = sum(matching_amounts)`.
- **What would you do differently next time?** Write boundary unit tests for zero-value inputs before implementing comparison logic[span_55](start_span)[span_55](end_span).

## Challenge 2: Preserving distinct settlement rows of identical amounts while deduplicating payment events
- **What happened?** Payment A has two `1,000`-paise events with the same ID (`A-01`) and two `500`-paise settlement rows (`S-01`, `S-02`)[span_56](start_span)[span_56](end_span). Deduplicating settlement rows by amount dropped half the payout (`500` instead of `1,000`)[span_57](start_span)[span_57](end_span).
- **What did you try first, and what did you observe?** Applying set deduplication uniformly to both workflows broke multi-transfer settlements[span_58](start_span)[span_58](end_span)[span_59](start_span)[span_59](end_span).
- **How did you find the cause?** Event notifications carry retryable `event_id`s, whereas settlement line IDs (`S-01`, `S-02`) are already unique upstream[span_60](start_span)[span_60](end_span)[span_61](start_span)[span_61](end_span).
- **What change resolved it?** Deduplicated strictly by `event_id` in `net()`, while summing all matching settlement rows in `match()`[span_62](start_span)[span_62](end_span).
- **What would you do differently next time?** Keep domain invariants explicit in function docstrings.

## Challenge 3: Allowing optional reviewer follow-up notes in the web form without breaking strict CSV validation
- **What happened?** `app.py` enforced `required` and non-empty row checks on every field in `FIELDS`[span_63](start_span)[span_63](end_span). Making the new `notes` field required prevented reviewers from running reconciliation without typing a note.
- **What did you try first, and what did you observe?** Submitting an empty `notes` box raised `ValueError: Reviewer follow-up notes: enter 1 to 200 complete rows`[span_64](start_span)[span_64](end_span).
- **How did you find the cause?** Traced `render()` in `app.py` where `csv.reader` ran unconditionally on all fields[span_65](start_span)[span_65](end_span).
- **What change resolved it?** Exempted `key == 'notes'` from the HTML `required` attribute and allowed empty text to evaluate to `[]`, while still validating malformed non-empty note rows.
- **What would you do differently next time?** Define optional vs. required field metadata directly in `product.py`.
