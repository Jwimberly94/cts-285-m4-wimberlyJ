# Module 5 implementation finding

## Finding

Moving the Module 4 two-try practice slice to Flask did not require moving its
business rule into the web layer. `flask_app/app.py` parses a submitted answer and
translates `PracticeSession` outcomes into HTTP responses; the rules for
retrying, revealing the answer, and finishing remain in
`dataman/logic.py`. The store remains replaceable through `create_app(store)`.

## Acceptance criterion and evidence

Acceptance criterion carried forward: after a first miss, allow one retry; on a
second miss, reveal the correct answer; refuse to record a third answer.
`tests/test_web.py::test_flask_practice_retries_reveals_and_refuses_a_third_answer`
posts answers `55`, `54`, and `56` through Flask's test client. It verifies the
retry message and second-try prompt, answer reveal, finished response (`409`),
and exactly two stored attempts. The original rule is also covered by
`tests/test_logic.py::test_first_miss_hides_answer`,
`test_second_miss_reveals`, and `test_third_answer_is_refused`.

## State boundary and next step

The Flask session cookie contains a generated practice-session ID; attempt data
is written through the existing `JsonFileStore` to the ignored local file
`dataman_store.json`. This preserves state between requests and app restarts
without coupling the rule to Flask. This is a suitable single-process
classroom demonstration, not a concurrent multi-user database. If the slice
needs concurrent users, the next step is replacing the JSON store with a
database-backed implementation and testing the same criterion against it.

The first integration-test run also exposed that the page did not identify the
retry as "Try 2," unlike the original CLI. Passing `PracticeSession.next_try()`
to the template resolved that interface gap without moving try-count logic out
of the reusable session object.
