"""Flask interface for the two-try practice flow."""
import os
from uuid import uuid4

from flask import Flask, render_template, request, session

from dataman.logic import (
    MAX_SET_SIZE,
    MemoryBank,
    PracticeSession,
    Problem,
    SetFull,
)
from dataman.store import JsonFileStore

PROBLEM = Problem("P1", "7 x 8", 56)


def create_app(store=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "FLASK_SECRET_KEY", "local-development-key"
    )
    practice_store = store if store is not None else JsonFileStore()

    def current_session_id():
        return session.setdefault("practice_session_id", uuid4().hex)

    def current_practice():
        return PracticeSession(practice_store, current_session_id(), PROBLEM)

    def current_bank():
        return MemoryBank(practice_store, f"{current_session_id()}-bank")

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

    def bank_page(memory_bank, message=None, error=None, status=200):
        return render_template(
            "bank.html",
            members=memory_bank.members(),
            max_set_size=MAX_SET_SIZE,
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

    @app.get("/bank")
    def show_bank():
        return bank_page(current_bank())

    @app.post("/bank")
    def add_to_bank():
        memory_bank = current_bank()
        problem_id = request.form.get("problem_id", "").strip()
        if not problem_id:
            return bank_page(memory_bank, error="Enter a problem ID.", status=400)

        already_added = problem_id in memory_bank.members()
        try:
            memory_bank.add_problem(problem_id)
        except SetFull:
            return bank_page(
                memory_bank,
                error=f"This set already holds {MAX_SET_SIZE} problems.",
                status=409,
            )
        message = (
            f"{problem_id} is already in this set."
            if already_added
            else f"Added {problem_id}."
        )
        return bank_page(memory_bank, message=message)

    return app
