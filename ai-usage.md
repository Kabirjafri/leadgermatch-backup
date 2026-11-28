# AI Tool Use

- **Tool used:** Gemini (AI coding assistant).
- **What I asked for:**
  1. Explanation of the assignment requirements, workflow contracts (`net`, `state`, `match`), and rubric[span_67](start_span)[span_67](end_span)[span_68](start_span)[span_68](end_span).
  2. Code suggestions for fixing the three assigned bugs in `workflows.py`, implementing the Reviewer Follow-Up Notes & Exception Triage feature in `product.py`/`app.py`/`index.html`/`style.css`, and writing boundary/regression tests in `test_feature_triage.py`.
  3. Structuring drafts for the four root Markdown documentation files[span_69](start_span)[span_69](end_span).
- **What I accepted or changed:**
  - Accepted the `set()`-based deduplication in `net()`, explicit boundary checks in `state()`, and `_normalize_ref()` + multi-row summation in `match()`.
  - Integrated the optional `notes` textarea, diagnostic hints, priority exception sorting, and `Shift Handover Summary` table into the existing HTML/CSS layout without adding external dependencies[span_70](start_span)[span_70](end_span).
  - Reviewed and customized all documentation to reflect my exact terminal test runs and browser checks.
- **How I verified the result:**
  - Ran `python3 -m unittest discover -v` and confirmed all 309 tests pass (`300` supplied tests + `9` custom regression/feature tests).
  - Ran `python3 demo.py` to confirm all 6,000 synthetic records process without errors[span_71](start_span)[span_71](end_span).
  - Started `python3 app.py` (`http://127.0.0.1:8765`) and manually verified the default scenario, zero-exception scenario (`B = 1000`), excess payout scenario (`B = 1100`), malformed input validation, and the `Reset example` button[span_72](start_span)[span_72](end_span)[span_73](start_span)[span_73](end_span)[span_74](start_span)[span_74](end_span).
