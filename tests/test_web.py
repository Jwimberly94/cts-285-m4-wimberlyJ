from dataman.store import JsonFileStore, MemoryStore
from flask_app.app import create_app


def test_flask_practice_retries_reveals_and_refuses_a_third_answer():
    store = MemoryStore()
    client = create_app(store).test_client()

    page = client.get("/")
    assert page.status_code == 200
    assert b"7 x 8" in page.data
    assert b"/static/style.css" in page.data
    stylesheet = client.get("/static/style.css")
    assert stylesheet.status_code == 200
    assert b".panel" in stylesheet.data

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


def test_flask_memory_bank_refuses_eleventh_id_and_persists_members(tmp_path):
    store_path = tmp_path / "store.json"
    store = JsonFileStore(store_path)
    client = create_app(store).test_client()

    page = client.get("/bank")
    assert page.status_code == 200
    assert b"Problems in set: 0 / 10" in page.data

    with client.session_transaction() as browser_session:
        session_id = browser_session["practice_session_id"]
        set_id = f"{session_id}-bank"

    practice_response = client.post("/answer", data={"answer": "55"})
    assert practice_response.status_code == 200
    assert b"EEE ---" in practice_response.data

    for number in range(1, 11):
        response = client.post("/bank", data={"problem_id": f"P{number}"})
        assert response.status_code == 200

    assert b"Problems in set: 10 / 10" in response.data
    rejected = client.post("/bank", data={"problem_id": "P11"})
    assert rejected.status_code == 409
    assert b"This set already holds 10 problems." in rejected.data

    reloaded_store = JsonFileStore(store_path)
    assert reloaded_store.members(set_id) == [f"P{number}" for number in range(1, 11)]
    assert reloaded_store.attempts_for(session_id, "P1")[0]["answer"] == 55
