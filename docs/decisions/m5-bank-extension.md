# Flask Memory Bank extension

## Evidence before implementation

- **Product need:** A Memory Bank set holds at most 10 problems. This rule is
  already represented by `MAX_SET_SIZE`, `MemoryBank.add_problem`, and
  `tests/test_logic.py::test_eleventh_problem_is_refused`.
- **Acceptance criterion:** Through Flask, add ten problem IDs to a set; adding
  an eleventh must be refused and the set must remain at ten.
- **Reusable logic:** `MemoryBank` and `SetFull` in `dataman/logic.py`.
- **Interface change:** Add a `/bank` page and form submission route; keep
  request parsing, messages, and HTTP status handling in Flask.
- **State/data:** Reuse the app's `JsonFileStore`, which already stores set
  membership. Namespace the set by the browser's practice-session ID.
- **Question to test:** Does the current data layer persist membership across
  requests without moving the capacity rule into Flask? Also, there is no
  problem catalog, so whether arbitrary IDs should be rejected remains open.

## Implementation result

`flask_app/app.py` adds `GET /bank` and `POST /bank`; the new
`flask_app/templates/bank.html` displays membership and accepts an ID. The
route validates non-empty input and translates `SetFull` to HTTP 409, while
`MemoryBank.add_problem` remains the only owner of the 10-item rule. Each
browser's bank uses a set ID derived from its practice-session cookie. The
existing `JsonFileStore` persists members without changing the store or
business-logic layers.

## Test result and evaluation

`tests/test_web.py::test_flask_memory_bank_refuses_eleventh_id_and_persists_members`
adds ten IDs through Flask, verifies the eleventh receives 409, and reloads the
JSON store to confirm exactly ten remain. The test also submits a practice
answer before adding IDs and confirms both the attempt and set survive store
reload. `pytest -q` passes all 11 tests, including the earlier practice-flow test
`test_flask_practice_retries_reveals_and_refuses_a_third_answer`.

The acceptance behavior passed: this is not a defect or a reason to move the
rule into Flask. The persistence question is answered for the supported
single-process JSON store; concurrent writes remain outside this stage. No
problem catalog exists, so arbitrary non-empty IDs are currently accepted.
Keep that boundary for this feature and ask whether IDs must be checked against
a catalog before implementing catalog validation.
