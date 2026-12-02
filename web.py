"""Flask interface for the two-try practice flow.

Run with: python web.py
"""
import os
from uuid import uuid4

from flask import Flask, render_template, request, session

from dataman.logic import PracticeSession, Problem
from dataman.store import JsonFileStore

PROBLEM = Problem("P1", "7 x 8", 56)


def create_app(store=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "FLASK_SECRET_KEY", "local-development-key"
    )
    practice_store = store if store is not None else JsonFileStore()

    def current_practice():
        session_id = session.setdefault("practice_session_id", uuid4().hex)
        return PracticeSession(practice_store, session_id, PROBLEM)

    def practice_page(practice, message=None, error=None, status=200):
        return render_template(
            "practice.html",
            problem=PROBLEM,
            attempts=practice.attempts(),
            finished=practice.is_finished(),
            next_try=practice.next_try(),
            message=message,
            error=error,
        ), status

    @app.get("/")
    def index():
        return practice_page(current_practice())

    @app.post("/answer")
    def submit_answer():
        practice = current_practice()
        raw_answer = request.form.get("answer", "")
        if not raw_answer.strip().lstrip("-").isdigit():
            return practice_page(practice, error="Enter a whole number.", status=400)
        if practice.is_finished():
            return practice_page(practice, error="This session is finished.", status=409)

        outcome = practice.submit(int(raw_answer))
        if outcome.status == "correct":
            message = "Correct."
        elif outcome.status == "retry":
            message = "EEE ---"
        else:
            message = f"The answer is {outcome.revealed_answer}."
        return practice_page(practice, message=message)

    return app


if __name__ == "__main__":
    create_app().run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
