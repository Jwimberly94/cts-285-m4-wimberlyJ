from dataman.store import MemoryStore
from flask_app.app import create_app


def test_flask_practice_retries_reveals_and_refuses_a_third_answer():
    store = MemoryStore()
    client = create_app(store).test_client()

    page = client.get("/")
    assert page.status_code == 200
    assert b"7 x 8" in page.data

    with client.session_transaction() as browser_session:
        session_id = browser_session["practice_session_id"]

    first_try = client.post("/answer", data={"answer": "55"})
    assert first_try.status_code == 200
    assert b"EEE ---" in first_try.data
    assert b"Try 2" in first_try.data

    second_try = client.post("/answer", data={"answer": "54"})
    assert second_try.status_code == 200
    assert b"The answer is 56." in second_try.data
    assert b'name="answer"' not in second_try.data
    assert b"Try 3" not in second_try.data

    third_try = client.post("/answer", data={"answer": "56"})
    assert third_try.status_code == 409
    assert b"This session is finished." in third_try.data
    assert b"Try 3" not in third_try.data
    assert len(store.attempts_for(session_id, "P1")) == 2
