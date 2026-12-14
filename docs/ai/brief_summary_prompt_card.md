# Prompt card: Meeting Brief AI summary

| Field | Content |
|---|---|
| Name | Meeting Brief AI summary (`backend/app/ai/brief_summary.py`, endpoint `POST /api/meetings/{id}/brief/ai-summary`) |
| Purpose | Before a meeting, turn the records the Brief already shows into a 1-3 sentence summary and up to 6 discussion points, each citing its records. It supports the evaluation goal of shorter meeting preparation; it does not replace the Brief, and the professor still makes every decision. |
| Model | `claude-haiku-5-5` by default; set `LABPULSE_AI_MODEL` to change it. Off (status `disabled`) when `ANTHROPIC_API_KEY` is not set. |
| Input | Exactly the Brief's records, so the same permission rules apply: published updates (P), open blockers (B, as blockers), blockers resolved in the window (B, as progress), previous commitments and carried-over actions with their state, using the same labels as the UI such as 待處理 (A), decisions of the previous meeting (D). The most recent 40, each cut to 400 characters. Only the author's role is sent, never names or emails. Record text is untrusted data. |
| Output | One JSON object: `status` (`ok` or `insufficient_data`), `summary`, `points` (`kind`, `text`, `record_ids`). The endpoint adds `records`, a label for every cited ID. |
| Checks in code | `validate()`: bare JSON, allowed values, at most 6 points, length limits, and every cited ID must be one of the input records. One retry with the problems listed; after that the page says the summary is unavailable and the Brief stays as it is. A Brief with no records never reaches the model. |
| Known limits | The validator can prove that a cited record exists, not that the sentence says what the record says. The meeting agenda is not sent yet. Only the newest 40 records by date are sent, so an open blocker older than all of them never reaches the model and cannot appear in the summary (case L2); the Brief itself still lists it. Untested so far: records in mixed languages within one meeting, and models other than the default. The rule that an action's state is reported as the recorded status, not as a fact about the work (2026-12-14), is checked only with the fake model: the prompt test suite has no case for it and has not been rerun since 2026-11-28. |
| Tests | Layer 1: `backend/tests/test_brief_summary.py` and `backend/tests/test_ai_summary_api.py` (fake model, run in CI). Layer 2: `promptfoo/brief_summary/` (11 cases, real model, run by hand with `--repeat 3`; latest results in `promptfoo/brief_summary/RESULTS.md`). |
| Owner | 陳宥丞 (GitHub: pomelotef) |
| Last updated | 2026-12-14 |
